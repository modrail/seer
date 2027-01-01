## ADDED Requirements

### Requirement: Shared Check

The workflow MUST take the checker and the shared author list from its own revision. It MUST add the `authors.yaml` of the pull request base when that file exists. It MUST fetch the head only as commit metadata. An identity MUST pass when either list accepts it.

#### Scenario: Repository adds an author

- **WHEN** the base `authors.yaml` lists an author whom the shared list does not name
- **THEN** commits by that author pass in that repository

#### Scenario: Lists disagree about an author

- **WHEN** one list accepts an author and the other names that identity only under `trailers:`
- **THEN** commits by that author pass

#### Scenario: Head adds its own author

- **WHEN** a pull request adds an author to `authors.yaml` and commits as that author
- **THEN** the check fails

#### Scenario: Revision is unknown

- **WHEN** the workflow cannot resolve its own revision
- **THEN** the check fails before it reads a commit

### Requirement: Machine Account Identities

The policy MUST accept every valid model ID on a GitHub machine account that an `Any Model (*)` author entry names. The entry MUST use a numbered GitHub noreply address and MUST appear only under `authors:`. The display name MUST end with the model ID in parentheses. The check MUST compare two identities on that account by model ID, not by display name.

#### Scenario: New model on the machine account

- **WHEN** a commit names an unlisted model with the address of the machine account
- **THEN** the check accepts it without a policy edit

#### Scenario: Machine account without a model

- **WHEN** a commit uses the address of the machine account and its name has no valid model ID
- **THEN** the check fails

#### Scenario: Another GitHub address

- **WHEN** a commit names a model with a GitHub address that the policy does not name
- **THEN** the check fails
