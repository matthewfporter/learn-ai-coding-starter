# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

@AGENTS.md
@sloperator/parser/AGENTS.md

## Commands

Beyond the validation commands in AGENTS.md:

```bash
uv run sloperator.py examples/fib.slop          # run a program
uv run sloperator.py --check prog.slop          # lex + parse only
uv run pytest tests/test_errors.py::test_name   # single test
uv run pytest -k unary                          # tests matching a name
uv run playground/server.py                     # web playground on http://localhost:8080
```

## Architecture

**Pipeline.** `runner.run_program` runs `tokenize` → `parse` → `Interpreter(out).run`, and *returns* the
`SlopError` instead of raising it. `check_program` stops after parsing. `run_source` wraps a run into
`RunResult(stdout, stderr, exit_code)`, which is what most tests assert against. The CLI maps a returned
`SlopError` to exit 1 and usage or file-read problems to exit 2.

**Errors.** Every user-facing diagnostic is a `SlopError` subclass (`LexicalError`, `SlopSyntaxError`,
`SlopRuntimeError`) carrying `line` and `message`. `__str__` produces the
`SlopLang <kind> error at line N: <message>` format. No other Python exception may escape. Python
recursion is converted in two places: `Parser.parse` (`nesting is too deep`) and `Interpreter.run`
(`stack overflow`). `runner` raises the recursion limit to 20,000, and `MAX_CALL_DEPTH` (500) caps
SlopLang calls before that limit is reached.

**Static vs. runtime checks.** The parser rejects only `ship` outside a clanker (tracked with
`function_depth`), duplicate parameters, and `clanker` below the top level. Everything else, including
undefined names, redeclaration, assigning to `loadbearing`, and type errors, is a runtime error raised
during evaluation.

**Values** are plain Python objects: `int`, `str`, `bool`, `None`, plus `SlopFunction` and `Builtin`
(`evaluator/values.py`). Because `bool` subclasses `int`, numeric checks must use `is_number()`, and
equality goes through `values_equal`, which requires identical types. Output formatting goes through
`stringify` (booleans print as ✅/❌).

**Scoping** (`evaluator/environment.py`). Each brace block and each loop iteration gets a new
`Environment`. Clanker calls run in `Environment(self.globals)`, so there are no closures, and the
parameters and the body's locals share one scope. `ship` unwinds as a `ShipSignal` exception caught
in `Interpreter.call`. Clanker declarations and the `hallucinate` builtin are immutable global
bindings.

**Adding syntax** touches every layer: `TokenType`/`KEYWORDS` in `lexer/tokens.py`, `scanner.py`, a frozen
dataclass in `parser/ast.py` (expressions need a `line` property), one parser method per grammar rule,
a `match` case in `Interpreter.execute`/`evaluate` (unhandled nodes fall through to
`NotImplementedError`), and the grammar in `docs/spec.md`. Builtins are registered in
`Interpreter.__init__` as `Builtin(name, fn(arguments, line))`.

**Lexer specifics.** Strings use `“ ”`, comments start with `—`, and `✨`/`✅`/`❌` may carry a trailing
U+FE0F. Common ASCII mistakes (`"`, `;`, `//`, en dash) are mapped to hint messages in
`UNSUPPORTED_CHARS`.

## Tests

`tests/test_examples.py` runs every `examples/*.slop`. `tests/test_example_outputs.py` pins their exact
output. The `.agents/skills/` directory describes repo workflows (`create-test-program`, `validate`,
`create-and-validate`). Follow those steps when adding a feature example.
