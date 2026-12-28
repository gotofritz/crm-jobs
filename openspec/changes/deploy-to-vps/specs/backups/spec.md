## Purpose

Makes sure that losing the server, or a bad change, does not lose the user's record of applications.

## ADDED Requirements

### Requirement: A copy every day
The server SHALL copy the database every day, safely while it is in use, SHALL keep 14 days of copies, and SHALL send them to another machine.

#### Scenario: Copy during a write
- **WHEN** the board is written to while the copy is made
- **THEN** the copy is a database that opens

#### Scenario: Old copies
- **WHEN** a copy is older than 14 days
- **THEN** it is deleted from the server

#### Scenario: Server lost
- **WHEN** the server is gone
- **THEN** the copies are still on the other machine

### Requirement: A restore that was done
A copy SHALL be restored by hand once before the old sheet is retired, and the way to do it SHALL be written down with the date.

#### Scenario: Restoring
- **WHEN** the user follows the instructions with a copy
- **THEN** the board opens with the data of that day
