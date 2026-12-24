## ADDED Requirements

### Requirement: Fetch from a Private Repository

The review step MUST give the review action a login for the branches that the action fetches itself. The login MUST come from the reviewer's app token. The workflow MUST NOT write the login to disk.

#### Scenario: Round starts in a private repository

- **WHEN** a round starts on a pull request in a private repository
- **THEN** the review action fetches the pull request branch and the base branch
- **AND** the round reaches the model call

#### Scenario: Git asks for a login to another host

- **WHEN** Git asks for a login to a host other than GitHub
- **THEN** the review step offers none
