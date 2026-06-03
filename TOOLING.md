# Tooling Notes

- `uv run pytest -q`: passes.
- `uv run pytest --doctest-modules src/utahzip -q`: passes.
- `uv run ruff check .`: passes.
- `uv run ruff format .`: applied formatting successfully.
- `uv run ty check`: passes.
- `uv run prek run --all-files`: not configured; no `prek.toml` or `.pre-commit-config.yaml` exists.
- `uv run wily`: installed, but no project-specific `wily` configuration or command target exists.
- `uv build`: passes and writes source and wheel distributions to `dist/`.
