## Purpose

Puts the board on a server that only its user can open, and keeps it up to date without work by hand.

## ADDED Requirements

### Requirement: Behind a password
The server SHALL answer only over HTTPS, and SHALL ask for a password before any page. The application itself SHALL NOT be reachable from outside.

#### Scenario: Opening the board
- **WHEN** the user opens the domain and gives the password
- **THEN** the board is shown over HTTPS

#### Scenario: No password
- **WHEN** someone opens a page without the password
- **THEN** they are refused, and no page is shown

#### Scenario: Around the proxy
- **WHEN** someone connects to the application's own port from outside
- **THEN** there is no answer

### Requirement: Deployed by a push
A push to `main` SHALL be deployed when its checks have passed, with no step by hand.

#### Scenario: Checks pass
- **WHEN** a change is merged to `main` and its checks pass
- **THEN** the server runs it, with its migrations applied

#### Scenario: Checks fail
- **WHEN** the checks fail on `main`
- **THEN** nothing is deployed

#### Scenario: Server changed by hand
- **WHEN** the checkout on the server has commits of its own
- **THEN** the deployment fails, and the server goes on with what it had

### Requirement: Data and secrets stay
A deployment SHALL NOT replace the database or the secrets, and the repository SHALL hold no real credential.

#### Scenario: Data after a deployment
- **WHEN** a change is deployed
- **THEN** the opportunities are the same as before

#### Scenario: Files in the repository
- **WHEN** someone reads `deploy/`
- **THEN** the password's hash there is a placeholder

### Requirement: Mistakes found early
The checks of a pull request SHALL include the service's and the proxy's configuration.

#### Scenario: Wrong directive
- **WHEN** a file in `deploy/` has a directive that does not exist
- **THEN** the checks fail
