---
name: create-and-validate
description: Create a SlopLang feature example with an exact-output test, then run full project validation
---

# Create and Validate

Use this workflow when adding a SlopLang feature example and confirming the project is healthy.

1. Invoke the `skill` tool for `create-test-program` and follow that skill's instructions in full.
   Do not restate or re-derive its steps here.
2. Invoke the `skill` tool for `validate` and run every check it specifies.
3. Report the example path, the feature it demonstrates, the exact expected output, and the
   validation results. Report failures before proposing fixes.
