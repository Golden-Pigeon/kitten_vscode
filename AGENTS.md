# Repository Guidelines

## Project Structure & Module Organization
This repository is intentionally small. [`vssh.py`](/Users/goldenpigeon/git_repos/kitten_vscode/vssh.py) is the main entry point and contains the Kitty kitten logic, SSH command assembly, and remote VS Code launch script. [`pyproject.toml`](/Users/goldenpigeon/git_repos/kitten_vscode/pyproject.toml) defines the Python package metadata, and [`Makefile`](/Users/goldenpigeon/git_repos/kitten_vscode/Makefile) handles installation into Kitty’s config. There is currently no `tests/` or `src/` directory.

## Build, Test, and Development Commands
Use Python 3 for local checks and development.

- `python3 vssh.py`: run the script locally; with no arguments it prints usage.
- `make install`: copy `vssh.py` to `~/.config/kitty/vssh.py` with executable permissions.
- `make uninstall`: remove the installed kitten from Kitty’s config.

## Coding Style & Naming Conventions
Follow the existing Python style in [`vssh.py`](/Users/goldenpigeon/git_repos/kitten_vscode/vssh.py): 4-space indentation, standard-library imports grouped at the top, `snake_case` for functions and variables, and `UPPER_CASE` for module constants such as socket paths. Keep type hints on public helpers and prefer small, direct functions over extra abstraction. This project currently uses only the standard library, so avoid adding dependencies unless they clearly simplify the kitten workflow.

## Testing Guidelines
There is no automated test suite yet. Before opening a PR, run `python3 vssh.py` for a basic smoke check, then verify the real workflow manually after `make install` by launching the kitten from Kitty and confirming SSH forwarding and VS Code remote open behavior. If you add tests, place them under `tests/` and name files `test_*.py`.

## Commit & Pull Request Guidelines
Match the existing commit history: short, imperative summaries such as `Initialize project structure...`. Keep each commit focused on one change. PRs should describe the user-visible behavior change, mention any Kitty or VS Code assumptions, and include terminal output or screenshots when installation or runtime behavior changes.

## Configuration Tips
Machine-specific settings live in [`vssh.py`](/Users/goldenpigeon/git_repos/kitten_vscode/vssh.py), including `DEFAULT_SOCKET_PATH` and local VS Code launcher detection. Prefer overriding the client launcher with `VSSH_VSCODE_BIN` instead of adding more hard-coded paths, and document any platform-specific assumptions in the PR.
