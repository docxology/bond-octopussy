# API index

Generate the public source index with `uv run python scripts/build_api_docs.py --write`.
Check it with `uv run python scripts/build_api_docs.py --check` on the Python
version selected by this project. Edit the module docstrings to correct descriptions.
The generator reads the version from [project metadata](../../pyproject.toml).
