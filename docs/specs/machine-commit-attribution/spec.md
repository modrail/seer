# Commit attribution

## Purpose

Record the model and the GitHub machine account without publishing a host name.

## Requirements

### Requirement: Match the complete identity

Seer MUST accept a machine account identity only when the full display name, model ID
and address match one entry in the trusted base's `authors.yaml`.
The entry MUST NOT grant access to other names or addresses.
Existing author and trailer rules still apply.

#### Scenario: An agent submits a change

- **WHEN** the trusted base lists the exact model name, ID and machine address on the commit
- **THEN** the authorship check accepts that author
- **AND** a different unlisted model with the same machine address fails

#### Scenario: A change adds an author

- **WHEN** only the proposed roster lists the new machine identity
- **THEN** the authorship check rejects a commit from that identity
- **AND** an author the base already accepts can submit the roster change for review
