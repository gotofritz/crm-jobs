# notes Specification

## Purpose

Keeps short remarks about an application, the latest first.

## Requirements

### Requirement: Writing a note
The user SHALL be able to add a note to an opportunity. A note SHALL NOT be empty.

#### Scenario: New note
- **WHEN** the user asks for a new note, writes it and saves
- **THEN** it is on the summary card

#### Scenario: Empty note
- **WHEN** the user saves an empty note
- **THEN** nothing is stored, and the form stays

#### Scenario: Buttons in sight
- **WHEN** the empty note is open
- **THEN** its Save and Cancel are shown, however short the list is cut

### Requirement: Newest first
The notes of an opportunity SHALL be in the order they were written, the newest at the top.

#### Scenario: Three notes
- **WHEN** an opportunity has notes from three days
- **THEN** the latest is at the top

#### Scenario: No notes
- **WHEN** an opportunity has no notes
- **THEN** its card has no list

### Requirement: A short list
The card SHALL show the first two notes, or four lines, and a control that shows the rest.

#### Scenario: Many notes
- **WHEN** an opportunity has more than two notes
- **THEN** the card shows two and a control for the rest

#### Scenario: Script not running
- **WHEN** the browser runs no JavaScript
- **THEN** every note is shown

### Requirement: Changing and deleting a note
The user SHALL be able to edit a note by clicking it, and to delete it with a control in front of it.

#### Scenario: Edited
- **WHEN** the user clicks a note, changes it and leaves the box
- **THEN** the new text is saved

#### Scenario: Deleted
- **WHEN** the user deletes a note
- **THEN** the row is shown without it

#### Scenario: While the card is edited
- **WHEN** the summary card is open for editing
- **THEN** the notes are still on it
