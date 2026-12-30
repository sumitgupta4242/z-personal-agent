"""Typed environment configuration (Day 10).

One ``Settings`` object is the only place the API reads configuration
from. Rules, in order of importance:

1. Fail fast: a missing or malformed required variable stops startup
   with a clear error naming the variable — never a ``KeyError`` deep
   inside a request handler, and never a silent default for a secret.
2. Secrets are ``SecretStr``: ``repr``, ``str`` and JSON serialisation
   mask them, so logging the settings object cannot leak a credential.
   ``database_url``/``redis_url`` are secrets too — URLs embed passwords.
3. Optional integrations stay optional until used: Google OAuth
   credentials (Day 23) and a hosted-model key (Day 19) are not
   required to boot locally, but selecting a hosted model without a
   key, or running staging/production without a strong JWT secret,
   fails at startup instead of at first use.

Variables are documented in ``.env.example``; keep that list and this
file in sync — one variable list, added to, never forked.
"""

from functools import lru_cache
from typing import Literal, Self

from pydantic import SecretStr, ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

AppEnv = Literal["local", "development", "test", "staging", "production"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
ModelProvider = Literal["fake", "hosted", "local"]

# Environments where a weak/missing JWT secret is a startup error,
# not a warning: tokens signed there are trusted by real users.
_DEPLOYED_ENVS: frozenset[str] = frozenset({"staging", "production"})
_MIN_JWT_SECRET_LENGTH = 32


class ConfigError(RuntimeError):
    """Configuration is missing or invalid; message names variables, never values."""


class Settings(BaseSettings):
    """Environment-backed settings. Construct via :func:`load_settings`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        # The same .env feeds Compose (POSTGRES_*, ports, ...), so
        # unrelated variables are ignored rather than rejected.
        extra="ignore",
    )

    app_env: AppEnv = "local"
    log_level: LogLevel = "INFO"

    # Required: the API cannot do anything useful without its stores,
    # so there is deliberately no default to fall back to.
    database_url: SecretStr
    redis_url: SecretStr

    # Auth (Day 23): optional until OAuth lands, required in deployed
    # environments via the model validator below.
    google_client_id: str | None = None
    google_client_secret: SecretStr | None = None
    jwt_secret: SecretStr | None = None

    # Model routing (Days 18-19): fake provider by default, so local
    # boot never needs a paid key; hosted requires one explicitly.
    model_provider: ModelProvider = "fake"
    model_api_key: SecretStr | None = None

    @field_validator("log_level", mode="before")
    @classmethod
    def _normalise_log_level(cls, value: object) -> object:
        # .env.example writes "info", Compose writes "INFO"; accept both.
        return value.upper() if isinstance(value, str) else value

    @field_validator(
        "google_client_id",
        "google_client_secret",
        "jwt_secret",
        "model_api_key",
        mode="before",
    )
    @classmethod
    def _empty_means_unset(cls, value: object) -> object:
        # .env.example ships optional secrets blank; blank is "not set",
        # not a secret whose value is the empty string.
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("database_url")
    @classmethod
    def _check_database_url(cls, value: SecretStr) -> SecretStr:
        # Scheme only in the message: the URL itself contains a password.
        if not value.get_secret_value().startswith(("postgresql+asyncpg://", "postgresql://")):
            raise ValueError(
                "DATABASE_URL must start with postgresql+asyncpg:// (or postgresql://)"
            )
        return value

    @field_validator("redis_url")
    @classmethod
    def _check_redis_url(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().startswith(("redis://", "rediss://")):
            raise ValueError("REDIS_URL must start with redis:// (or rediss://)")
        return value

    @model_validator(mode="after")
    def _check_combinations(self) -> Self:
        problems: list[str] = []
        if self.model_provider == "hosted" and self.model_api_key is None:
            problems.append("MODEL_API_KEY is required when MODEL_PROVIDER=hosted")
        if self.app_env in _DEPLOYED_ENVS:
            if self.jwt_secret is None:
                problems.append(f"JWT_SECRET is required when APP_ENV={self.app_env}")
            elif len(self.jwt_secret.get_secret_value()) < _MIN_JWT_SECRET_LENGTH:
                problems.append(
                    "JWT_SECRET must be at least "
                    f"{_MIN_JWT_SECRET_LENGTH} characters when "
                    f"APP_ENV={self.app_env}"
                )
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def redacted_summary(self) -> dict[str, str | bool]:
        """Log-safe view: names and presence flags, never secret values."""
        return {
            "app_env": self.app_env,
            "log_level": self.log_level,
            "model_provider": self.model_provider,
            "database_url_set": bool(self.database_url.get_secret_value()),
            "redis_url_set": bool(self.redis_url.get_secret_value()),
            "google_oauth_configured": self.google_client_id is not None
            and self.google_client_secret is not None,
            "jwt_secret_set": self.jwt_secret is not None,
            "model_api_key_set": self.model_api_key is not None,
        }


def load_settings() -> Settings:
    """Load settings, raising :class:`ConfigError` with a clear message.

    Pydantic's own error text includes field names and reasons but, for
    ``SecretStr`` fields, not values; we still rebuild the message from
    the structured errors so only variable names and reasons surface.
    """
    try:
        return Settings()  # pyright: ignore[reportCallIssue]
    except ValidationError as exc:
        lines = [
            f"- {'.'.join(str(part) for part in err['loc']).upper()}: {err['msg']}"
            for err in exc.errors()
        ]
        raise ConfigError(
            "Invalid configuration (fix .env / environment):\n" + "\n".join(lines)
        ) from None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached settings for the running process (one load at startup)."""
    return load_settings()
