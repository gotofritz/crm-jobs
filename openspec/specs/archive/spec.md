# archive Specification

## Purpose

Puts finished applications out of sight, without losing them.

## Requirements

### Requirement: Archiving one
The user SHALL be able to archive an opportunity, and to bring it back.

#### Scenario: Archived
- **WHEN** the user archives an opportunity
- **THEN** its row goes from the board, and the count goes up

#### Scenario: Brought back
- **WHEN** the user brings it back
- **THEN** it is on the board again

### Requirement: The archive page
`/archive/` SHALL list the archived opportunities, the latest archived first. The board and the archive SHALL link to each other with their counts.

#### Scenario: Archived only
- **WHEN** the user opens the archive
- **THEN** it has the archived opportunities and no live one

#### Scenario: Order
- **WHEN** two were archived on different days
- **THEN** the one archived later is above

#### Scenario: From one to the other
- **WHEN** the user is on either page
- **THEN** its header counts both, and links to the other

#### Scenario: Nothing archived
- **WHEN** the archive is empty
- **THEN** the page says so

#### Scenario: Nothing new here
- **WHEN** the user is on the archive
- **THEN** it offers no new opportunity

### Requirement: Several at once
The user SHALL be able to tick rows and archive them together, or bring them back from the archive. It SHALL touch only the ticked rows that are on the side the action is for.

#### Scenario: Ticked rows
- **WHEN** the user ticks a row and archives
- **THEN** only that row is archived

#### Scenario: From the archive
- **WHEN** the user ticks a row in the archive and brings it back
- **THEN** it is live

#### Scenario: Page out of date
- **WHEN** a row was archived before, and the user archives it again from an old page
- **THEN** it keeps the time it was archived first

#### Scenario: Nothing ticked
- **WHEN** the user ticks nothing
- **THEN** nothing changes

#### Scenario: Unknown action
- **WHEN** the form is sent with another action, such as delete
- **THEN** it is refused, and nothing is deleted
