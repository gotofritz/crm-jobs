# editing Specification

## Purpose

Changes what is on the board in the place where it is shown, one value or one card at a time.

## Requirements

### Requirement: One value
The user SHALL be able to click a value to edit it alone. Leaving the box or Enter SHALL save it, and Escape SHALL put it back.

#### Scenario: Opened
- **WHEN** the user clicks a value
- **THEN** it becomes a box with the stored value, and nothing else changes

#### Scenario: Saved
- **WHEN** the user changes it and leaves the box, or presses Enter
- **THEN** the new value is stored and shown, and the others stay

#### Scenario: Escape
- **WHEN** the user presses Escape
- **THEN** the old value is back, and nothing is stored

#### Scenario: Not valid
- **WHEN** the user empties a title and leaves the box
- **THEN** nothing is stored, and the box says why

#### Scenario: Detail of the company
- **WHEN** the user edits the head office on a card
- **THEN** the company has the new one

### Requirement: A whole card
Edit SHALL open a card with all its fields, the empty ones too, and Done SHALL save them together. This applies to the summary and to a step.

#### Scenario: Opened
- **WHEN** the user presses Edit
- **THEN** every field is there with its value, and the button says Done

#### Scenario: Done
- **WHEN** the user changes several fields and presses Done
- **THEN** all are stored, and the empty ones are hidden again

#### Scenario: Not valid
- **WHEN** the user empties the title and presses Done
- **THEN** nothing is stored, and the card says what is missing

#### Scenario: A step
- **WHEN** the user presses Edit on a step
- **THEN** that step opens, and the others stay as they are

#### Scenario: The rest of the row
- **WHEN** the summary is open for editing
- **THEN** the steps are still on the screen

#### Scenario: Emptied detail of the company
- **WHEN** the user empties the head office, which the card showed, and saves
- **THEN** the company has none

### Requirement: Fields that cannot be edited
The system SHALL refuse to edit a field that is not one of the card's, such as the time of archiving.

#### Scenario: Field not on the list
- **WHEN** an address names the time of archiving as the field
- **THEN** the answer is "not found"

### Requirement: Boxes that say what they are
Each box SHALL carry a name for screen readers and a hint of its own. Dates and times SHALL open on the stored value.

#### Scenario: Empty card
- **WHEN** an empty card is open
- **THEN** each box has a hint, and no two are the same

#### Scenario: Screen reader
- **WHEN** a card is read aloud
- **THEN** each box has a name

#### Scenario: Stored date
- **WHEN** a stored date is opened for editing
- **THEN** the box shows it
