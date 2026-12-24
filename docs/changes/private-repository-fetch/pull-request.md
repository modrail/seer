Lets the paid review run in a private repository. Until now every round there failed before the model call.

## Plan

Change `private-repository-fetch`: proposal and tasks under `docs/changes/private-repository-fetch/`. The review action fetches the pull request and base branches itself. The checkout keeps no login on purpose, so Git could not read a private repository.

## Changes

- Gives Git a credential helper in the environment of the review step in `.github/workflows/review-correctness.yaml`. It uses the app token that the action already holds, for GitHub only. The checkout still leaves no login on disk.
- Rewrites five `printf | grep -q` lines in the same file as here-strings. The current ShellCheck refuses the pipe under `pipefail` and blocks every push that touches this workflow.
- Adds the constraint to `INSTALL.md`.
- Adds tests in `.github/scripts/test_review_controller.py` that ask Git itself for the login.

## Testing

- `python3 -m unittest discover -s .github/scripts -p 'test_*.py'`: 327 tests pass. The new login test fails against the workflow on `main`.
- Not tested yet: a real round in a private repository. That needs this change on `main`.

## Release Notes

- Paid review rounds now work in private repositories.
