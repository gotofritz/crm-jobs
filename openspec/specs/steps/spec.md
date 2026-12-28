# steps Specification

## Purpose

Records what happened in an application, and what comes next.

## Requirements

### Requirement: Adding a step
The user SHALL be able to add a step to an opportunity, with a state and a date, which is today unless changed. A title, a time, contacts and comments are optional.

#### Scenario: Empty card
- **WHEN** the user asks for a new step
- **THEN** an empty card appears with the steps, with one button to save

#### Scenario: Saved
- **WHEN** the user fills in the card and saves
- **THEN** the step is with its opportunity

#### Scenario: No state
- **WHEN** the user saves without a state
- **THEN** nothing is stored, and the card says what is missing

#### Scenario: No time
- **WHEN** the user leaves the time empty
- **THEN** the step is stored

#### Scenario: The control
- **WHEN** a row is shown
- **THEN** the control that adds a step is between the summary and the steps

### Requirement: Settling the previous step
The empty card of a new step SHALL offer the state of the step that leads now, and SHALL change that step when the user picks another one.

#### Scenario: Another state
- **WHEN** the user picks "unremarkable" for the previous step and saves
- **THEN** the new step is added, and the previous one is "unremarkable"

#### Scenario: Same state
- **WHEN** the user leaves the state as it was
- **THEN** the previous step does not change

#### Scenario: First step
- **WHEN** the opportunity has no steps
- **THEN** the card does not ask

#### Scenario: Editing
- **WHEN** the user edits a step that exists
- **THEN** the card does not ask

### Requirement: Order of the steps
The steps of an opportunity SHALL be ordered ATTENTION, DUE, COMPLETE, then by date and time: the earliest first in ATTENTION and DUE, the latest first in COMPLETE. A step with no time SHALL count as midnight.

#### Scenario: Pending before settled
- **WHEN** an opportunity has a step in DUE and a later one in COMPLETE
- **THEN** the one in DUE leads

#### Scenario: Several pending
- **WHEN** two steps are in DUE
- **THEN** the earlier one leads

#### Scenario: Several settled
- **WHEN** all steps are in COMPLETE
- **THEN** the latest one leads

#### Scenario: Same day
- **WHEN** two steps in DUE have the same date, and one has no time
- **THEN** the one without a time leads

### Requirement: Changing a step moves it
When the state or date of a step changes, the row SHALL show its new colour and order at once, and the board its new order.

#### Scenario: New state
- **WHEN** the leading step is changed to "ghosted"
- **THEN** its card has the new state, and the steps are in their new order

#### Scenario: New date
- **WHEN** the date of a step changes
- **THEN** the steps are in their new order

#### Scenario: Row moves
- **WHEN** the change puts the opportunity in another place
- **THEN** the whole board is shown again

### Requirement: Contacts of a step
A step SHALL take several contacts, typed as names with commas between them. Its card SHALL show them.

#### Scenario: Two contacts
- **WHEN** the user types "Ada Lovelace, Grace Hopper"
- **THEN** the step has both, and the card shows them

#### Scenario: Nobody
- **WHEN** a step has no contacts
- **THEN** its card has no line for them

#### Scenario: Changed in place
- **WHEN** the user edits the names on the card
- **THEN** the step has the new ones

### Requirement: Deleting a step
The user SHALL be able to delete a step. The opportunity SHALL stay.

#### Scenario: Deleted
- **WHEN** the user deletes a step
- **THEN** the row is shown without it
