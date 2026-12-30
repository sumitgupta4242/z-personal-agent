"""Day-10 contract tests: typed config, fail-fast, secret redaction.

Acceptance from the plan: a missing required variable produces a clear
startup error naming the variable, and a test proves secrets are never
printed — in repr, str, JSON serialisation, error messages, or the
log-safe summary.
"""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load_config() -> ModuleType:
    # apps/api is not an installable package yet (no entrypoint until
    # Day 17); load the module by path, as the worker will by import
    # once packaging lands.
    spec = importlib.util.spec_from_file_location("api_config", ROOT / "apps" / "api" / "config.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["api_config"] = module
    spec.loader.exec_module(module)
    return module


config = _load_config()

DB_URL = "postgresql+asyncpg://zagent:db-password-marker@db:5432/zagent"
REDIS_URL = "redis://:redis-password-marker@redis:6379/0"
SECRET_MARKERS = ("db-password-marker", "redis-password-marker", "jwt-marker-value")


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "APP_ENV",
        "LOG_LEVEL",
        "DATABASE_URL",
        "REDIS_URL",
        "GOOGLE_CLIENT_ID",
        "GOOGLE_CLIENT_SECRET",
        "JWT_SECRET",
        "MODEL_PROVIDER",
        "MODEL_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    # No .env file may leak into tests from the working directory.
    monkeypatch.chdir(ROOT / "tests")


def _set_required(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", DB_URL)
    monkeypatch.setenv("REDIS_URL", REDIS_URL)


def test_missing_required_vars_fail_fast_naming_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(config.ConfigError) as excinfo:
        config.load_settings()
    message = str(excinfo.value)
    assert "DATABASE_URL" in message
    assert "REDIS_URL" in message


def test_minimal_valid_config_loads_with_safe_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_required(monkeypatch)
    settings = config.load_settings()
    assert settings.app_env == "local"
    assert settings.log_level == "INFO"
    assert settings.model_provider == "fake"
    assert settings.jwt_secret is None
    assert settings.database_url.get_secret_value() == DB_URL


def test_log_level_is_case_insensitive(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("LOG_LEVEL", "debug")
    assert config.load_settings().log_level == "DEBUG"


def test_invalid_log_level_and_urls_are_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("LOG_LEVEL", "chatty")
    with pytest.raises(config.ConfigError, match="LOG_LEVEL"):
        config.load_settings()

    monkeypatch.setenv("LOG_LEVEL", "INFO")
    monkeypatch.setenv("DATABASE_URL", "mysql://u:p@host/db")
    with pytest.raises(config.ConfigError, match="DATABASE_URL"):
        config.load_settings()

    monkeypatch.setenv("DATABASE_URL", DB_URL)
    monkeypatch.setenv("REDIS_URL", "http://redis:6379")
    with pytest.raises(config.ConfigError, match="REDIS_URL"):
        config.load_settings()


def test_secrets_never_printed(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("JWT_SECRET", "jwt-marker-value")
    monkeypatch.setenv("MODEL_PROVIDER", "hosted")
    monkeypatch.setenv("MODEL_API_KEY", "model-key-marker")
    settings = config.load_settings()

    surfaces = (
        repr(settings),
        str(settings),
        settings.model_dump_json(),
        str(settings.redacted_summary()),
    )
    for surface in surfaces:
        for marker in (*SECRET_MARKERS, "model-key-marker"):
            assert marker not in surface, surface

    summary = settings.redacted_summary()
    assert summary["database_url_set"] is True
    assert summary["jwt_secret_set"] is True
    assert summary["google_oauth_configured"] is False


def test_error_messages_do_not_echo_secret_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("DATABASE_URL", "mysql://u:db-password-marker@host/db")
    with pytest.raises(config.ConfigError) as excinfo:
        config.load_settings()
    assert "db-password-marker" not in str(excinfo.value)


def test_blank_optional_secrets_mean_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "")
    monkeypatch.setenv("JWT_SECRET", "")
    settings = config.load_settings()
    assert settings.google_client_id is None
    assert settings.google_client_secret is None
    assert settings.jwt_secret is None


def test_hosted_model_requires_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("MODEL_PROVIDER", "hosted")
    with pytest.raises(config.ConfigError, match="MODEL_API_KEY"):
        config.load_settings()


def test_deployed_env_requires_strong_jwt_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_required(monkeypatch)
    monkeypatch.setenv("APP_ENV", "production")
    with pytest.raises(config.ConfigError, match="JWT_SECRET"):
        config.load_settings()

    monkeypatch.setenv("JWT_SECRET", "too-short")
    with pytest.raises(config.ConfigError, match="JWT_SECRET"):
        config.load_settings()

    monkeypatch.setenv("JWT_SECRET", "x" * 32)
    assert config.load_settings().app_env == "production"


def test_env_example_documents_every_variable() -> None:
    example = (ROOT / ".env.example").read_text()
    for name in (
        "APP_ENV",
        "LOG_LEVEL",
        "DATABASE_URL",
        "REDIS_URL",
        "GOOGLE_CLIENT_ID",
        "GOOGLE_CLIENT_SECRET",
        "JWT_SECRET",
        "MODEL_PROVIDER",
        "MODEL_API_KEY",
    ):
        assert f"{name}=" in example, name
    # No real-looking secret may ship in the example file.
    for marker in ("sk-", "ghp_", "AKIA", "BEGIN PRIVATE KEY"):
        assert marker not in example, marker
