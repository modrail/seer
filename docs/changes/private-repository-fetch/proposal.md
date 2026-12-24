---
adr: "https://github.com/modrail/deck/blob/main/docs/decisions/DECK-0017%20Sealed%20Review%20Ceremony.md"
status: proposed
---

# Private Repository Fetch

## Why

The first paid round in a private repository failed on 2026-12-24 before the model call. The checkout keeps no login, so that the reviewer cannot read one from disk. The review action then fetches the pull request branch and the base branch itself. A public repository answers without a login. A private one does not, and Git stopped with `could not read Username for 'https://github.com'`. Every round in a private repository fails the same way.

## What Changes

- The review step tells Git to ask the GitHub command line tool for a login. That tool reads the app token that the action already holds.
- The setting lives in the environment of that one step. The checkout still leaves no login on disk.

## Capabilities

- private-repository-fetch (new)

## Impact

- `.github/workflows/review-correctness.yaml`: the review step.
- `.github/scripts/test_review_controller.py`: tests for the login and for the checkout.
- `INSTALL.md`: the operating constraint for the fetch.
- Every consumer that calls the body at `main`. Public repositories behave as before.
