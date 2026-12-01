---
name: create-test-program
description: Create a SlopLang feature example in examples/ and add an exact-output test in tests/test_example_outputs.py
---

# Create Test Program

Given a language feature, add a runnable example and pin its exact output.

1. Read `docs/spec.md` and identify the feature's syntax, semantics, and output rules. Do not guess.

2. Create `examples/<feature_name>.slop`:
   - Use a short kebab-case name that describes the feature. Convert hyphens to underscores when
     naming the test, for example `examples/string-concat.slop` → `test_string_concat_output`.
   - Keep the program minimal and deterministic: no input, randomness, or timing.
   - Demonstrate the feature and end with `hallucinate(...)` output.
   - Use SlopLang's required characters: curly strings `“ ”`, em-dash comments `—`, and
     sparkle terminators `✨`.

3. Run `uv run sloperator.py examples/<feature_name>.slop` and confirm the output matches the
   specification. Capture the exact stdout, including trailing newlines.

4. Add an exact-output test to `tests/test_example_outputs.py`:
   - If the file does not exist, create it with this shape:

     ```python
     from pathlib import Path

     from sloperator.runner import run_source

     EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


     def test_<feature_name>_output():
         result = run_source((EXAMPLES / "<feature_name>.slop").read_text(encoding="utf-8"))
         assert (result.stdout, result.stderr, result.exit_code) == (
             "<exact stdout>",
             "",
             0,
         )
     ```

   - Name each test `test_<feature_name>_output` and append a new function; keep existing tests.

5. Run the focused tests:

   ```bash
   uv run pytest tests/test_example_outputs.py tests/test_examples.py
   ```

6. Run the full validation from the `validate` skill.

Report the example path, the feature it demonstrates, and the exact expected output. Do not change
interpreter behavior unless the requested feature is missing or broken.
