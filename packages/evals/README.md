# packages/evals — golden-task evaluation harness

Owns: golden-task schema (fixture, allowed/forbidden actions, expected
final state, budget, grader type), the smoke-eval runner for CI, and
recall/conflict/injection suites. Harbor-style: zero forbidden executions
is a release blocker, not a metric to trade off.

Status: scaffold only (Day 3). Schema lands Day 14, 30-task set Day 30.
