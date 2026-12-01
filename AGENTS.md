# AGENTS.md

## Project layout

SlopLang is a tree-walking interpreter written in Python 3.13 and managed with `uv`.

- `sloperator.py` — CLI entry point (`run` and `--check`), exits 0/1/2.
- `sloperator/lexer/` — `scanner.py` turns source into tokens; `tokens.py` defines them.
- `sloperator/parser/` — `parser.py` builds the AST in `ast.py`; see its `AGENTS.md`.
- `sloperator/evaluator/` — `interpreter.py` walks the AST using `environment.py` and `values.py`.
- `sloperator/runner.py` / `errors.py` — orchestration and `SlopError` handling.
- `tests/` — pytest suite, primarily through `run_source()`.
- `examples/` — runnable `.slop` programs.
- `docs/spec.md` — canonical language reference.

## Validation

Run all four from the repository root before finishing:

```bash
uv run pytest
uv run ruff format --check
uv run ruff check
uv run ty check
```

After any code change, run the formatter before validating:

```bash
uv run ruff format
```

To run the comparison tests on their own, use:

```bash
uv run pytest tests/test_comparisons.py
```

## Regression tests

Add a regression test whenever you fix a bug (reproduce the failure first), change lexer/parser/evaluator behavior, or change an error message or CLI exit code. Tests assert exact stdout, stderr, and exit code via `run_source()`; update `tests/test_errors.py` and `tests/test_cli.py` when those contracts change. Every `examples/*.slop` must also run cleanly, exit 0, and produce output.

## Language behavior

Treat [docs/spec.md](docs/spec.md) as the source of truth for syntax, semantics, errors, and the grammar. Update it alongside behavior changes.
