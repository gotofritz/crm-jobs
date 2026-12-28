# configuration Specification

## Purpose

Runs the same code on a laptop and on a server, with what differs in the environment.

## Requirements

### Requirement: Settings from the environment
The application SHALL read what depends on the machine from `DJANGO_…` variables, and SHALL run on a laptop without any. It SHALL refuse to start when a value is not clear.

#### Scenario: Yes or no
- **WHEN** a switch is set to `true`, `yes`, `on` or `1`
- **THEN** it is on

#### Scenario: Not clear
- **WHEN** a switch is set to `maybe`
- **THEN** the application does not start, and the error names the variable

#### Scenario: Not set
- **WHEN** a switch is not set
- **THEN** it has its default

#### Scenario: List
- **WHEN** the allowed hosts are given with commas
- **THEN** each is read, without spaces

### Requirement: The secret key
The repository SHALL hold no key that works in production, and the application SHALL NOT start in production without one.

#### Scenario: Missing key
- **WHEN** debugging is off and there is no key
- **THEN** the application does not start

#### Scenario: Key on a laptop
- **WHEN** the application runs without settings
- **THEN** it uses a key that is marked as insecure

### Requirement: The database file
The database SHALL be outside the code, and SHALL let the board be read while something is written.

#### Scenario: Where it is
- **WHEN** no path is set
- **THEN** the file is at the top of the repository, not in `src/`

#### Scenario: Read during a write
- **WHEN** the database is opened
- **THEN** it uses a write-ahead log, and a write takes its lock at once

### Requirement: Behind a proxy
The application SHALL leave the redirect to HTTPS to the proxy, and SHALL answer `/healthz` when it runs.

#### Scenario: HTTPS
- **WHEN** a request comes over HTTP
- **THEN** the application itself does not redirect it

#### Scenario: Health check
- **WHEN** `/healthz` is asked
- **THEN** the answer is OK
