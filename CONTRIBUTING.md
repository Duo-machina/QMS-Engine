# Contributing to QMS Engine

Thank you for contributing to QMS Engine!

## Development Workflow

1. Fork and create a feature branch from `main`.
2. Ensure all dependencies are managed through `uv` (`pyproject.toml` / `uv.lock`).
3. Keep business logic and state transitions inside `services/` modules — never in views, serializers, or Django signals.
4. Use UUID primary keys and `on_delete=models.PROTECT` for audit-relevant foreign keys.
5. Record material state changes via `core.services.audit_events.record_event(...)`.
6. Never commit copyrighted ISO standard text into `framework_packs/`. Only original guidance, metadata, and audit prompt templates are permitted.

## Checks Before Opening a Pull Request

```bash
uv run ruff check backend tests
uv run ruff format --check backend tests
uv run mypy backend
uv run python backend/manage.py makemigrations --check --dry-run
uv run pytest
```

## License

By contributing, you agree that your contributions will be licensed under the Apache License 2.0.
