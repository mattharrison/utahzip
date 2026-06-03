# Tooling Notes

- `uv run pytest -q`: passes.
- `uv run pytest --doctest-modules src/utahzip -q`: passes.
- `uv run ruff check .`: passes.
- `uv run ruff format .`: applied formatting successfully.
- `uv run ty check`: passes.
- `uv run prek run --all-files`: configured with local hooks and passes.
- `uv run wily -p . build -a git src/utahzip`: configured with `wily.cfg` and builds the Wily cache. The latest tooling-only commit may report "No data collected" for source metrics because no source files changed in that commit.
- `uv run wily report src/utahzip/lookup.py raw.loc maintainability.mi cyclomatic.complexity halstead.h1 --console-format simple`: reports source metrics successfully.
- `uv build`: passes and writes source and wheel distributions to `dist/`.
