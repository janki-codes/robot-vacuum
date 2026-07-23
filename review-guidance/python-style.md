# Python style guide

This document serves as a high-level style guide. 

Ruff enforces the mechanical rules (PEP 8 layout, naming, imports, docstrings).
Type hints are a reviewed convention, not tool-enforced — ruff checks their
syntax, not whether they are present. Where in doubt, follow the
[Google style guide](https://google.github.io/styleguide/pyguide.html).

## The standard

- **PEP 8** — the base style guide (layout, naming, whitespace).
- **PEP 257** — docstring conventions.
- **PEP 484 / type hints** — annotate public functions and non-obvious types.

## Generic

- Use modern syntax.
- Prefer `try/except` over pre-checking.
- Prefer context managers (`with`) for anything with cleanup — files, locks,
  connections.
- Prefer `pathlib.Path` over `os.path` 
- Prefer comprehensions for simple transforms, use a loop for more complicated checks.
- Prefer `dataclasses` over  `__init__` boilerplate.

## Naming (PEP 8)

- `snake_case` for functions, methods, variables, modules.
- `PascalCase` for classes.
- `UPPER_SNAKE_CASE` for constants.
- `_leading_underscore` for internal/non-public.

## Docstrings

- Aligned with the Google style guide, a docstring is mandatory for every function that has one or more of the following properties:
  - being part of the public API
  - nontrivial size
  - non-obvious logic
- Do not use docstrings for clear internal functions

## Structure

- Standard layout: a `src/` package, `pyproject.toml` for build + tool config,
  dependencies pinned.
