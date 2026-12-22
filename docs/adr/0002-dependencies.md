# ADR 0002 — uv and Python 3.13
Status: Accepted in approved roadmap.

Retain the user's Python 3.13.5 and .venv. Declare runtime and development dependencies separately in pyproject.toml; resolve actual versions using uv.lock, and synchronize with uv sync --locked. The project targets the Python 3.13 series and uses .python-version to select 3.13.5. Alternative: pip plus manual requirements and venv management; that adds separate tools and tracking. Do not commit virtual environments. The build backend is setuptools; build requirements are bounded separately from runtime dependencies. Lock reproducibility is not equivalent to a fully hermetic build or a vulnerability audit.
