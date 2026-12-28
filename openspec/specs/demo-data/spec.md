# demo-data Specification

## Purpose

Gives a full board to look at, apart from the user's own.

## Requirements

### Requirement: A board to look at
`seed_demo` SHALL fill a database with made-up opportunities of every kind that the board can show. Running it again SHALL change nothing.

#### Scenario: Seeded
- **WHEN** the command runs on an empty database
- **THEN** the board has rows in several states, one archived, some with ads and notes

#### Scenario: Again
- **WHEN** it runs a second time
- **THEN** nothing is added

### Requirement: Never among real data
The demo data SHALL have a database of its own, and the command SHALL refuse to run in production.

#### Scenario: Production
- **WHEN** the command runs in production
- **THEN** it refuses, and writes nothing

#### Scenario: Demo database
- **WHEN** an import or export has `--demo`
- **THEN** it uses the demo database, and the user's own stays as it is
