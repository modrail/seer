---
adr: "https://github.com/modrail/skeleton/blob/main/docs/decisions/SKEL-0001%20Version-Independent%20Model%20Attribution.md"
status: proposed
---

# Shared Author Check

## Why

Every repository carries its own copy of the commit author check and its own author list. Sessions commit with the GitHub address of one machine account, and the check accepts that address for listed models only. So each new model needs the same edit in every repository. The copies already spell one model in two ways.

## What Changes

- Seer carries the check as a shared workflow, `authorship.yaml`, next to the review workflows.
- The `authors.yaml` of seer is the shared author list. One `Any Model (*)` entry accepts every model on the machine account.
- A repository that calls the workflow can add people and bots in its own `authors.yaml`. The workflow reads that file from the pull request base.

## Capabilities

- shared-author-check (new)

## Impact

- Seer uses the shared workflow for its own pull requests.
- Other repositories change nothing until they call the workflow. Skeleton adds that call to the template.
- A mistake in this list affects every repository that calls the workflow.
- This replaces the single Astra entry in [pull request 74](https://github.com/modrail/seer/pull/74).
