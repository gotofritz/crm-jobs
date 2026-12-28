# sources-page Specification

## Purpose

Keeps a list of places to look for the next job, apart from the applications themselves.

## Requirements

### Requirement: The list
`/sources/` SHALL list the places with their name, link and notes, the newest first. The board SHALL link to it.

#### Scenario: Opening the page
- **WHEN** the user opens the page
- **THEN** each place is there with its link, and an empty form to add one

#### Scenario: Order
- **WHEN** two places were added
- **THEN** the later one is above

#### Scenario: Nothing yet
- **WHEN** the list is empty
- **THEN** the page still has the form

#### Scenario: From the board
- **WHEN** the user is on the board
- **THEN** its header links to the page, and the page links back

### Requirement: Adding and changing a place
A place SHALL need a name and a valid link. Notes are optional.

#### Scenario: Added
- **WHEN** the user fills in the name and link and saves
- **THEN** the place is on the list

#### Scenario: Not valid
- **WHEN** the name is missing, or the link is not one
- **THEN** nothing is stored, and the form says why and keeps what was typed

#### Scenario: Edited
- **WHEN** the user presses Edit on a place, changes it and saves
- **THEN** the place is changed, and no other was open

#### Scenario: Edited with a bad link
- **WHEN** the new link is not one
- **THEN** the stored place stays, and the form says why

#### Scenario: Deleted
- **WHEN** the user deletes a place
- **THEN** it is gone from the list
