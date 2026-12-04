---
description: Review the diff, commit project changes, then rebase onto origin/main
---

Review the current project changes before committing.

1. Run `git status` and `git diff` (including staged changes) to review the diff. Call out anything unexpected, such as secrets, build artifacts, or unrelated edits, before proceeding.
2. Stage the project changes and commit them with this exact message:

   $ARGUMENTS

3. Run `git pull --rebase origin main`.

Report the commit hash, the diff summary, and the result of the rebase. If the rebase reports conflicts, stop and report them instead of resolving them automatically.
