# opportunities Specification

## Purpose

Records an application for a job, from the day it is made.

## Requirements

### Requirement: Creating an opportunity
The user SHALL be able to add an opportunity in an empty row at the top of the board. It needs a title, a company and a date, which is today unless the user changes it.

#### Scenario: Empty row
- **WHEN** the user asks for a new opportunity
- **THEN** a row at the top of the board offers every field, with one button to save and one to cancel

#### Scenario: Saved
- **WHEN** the user fills in the title and the company, and saves
- **THEN** the opportunity is on the board

#### Scenario: Today's date
- **WHEN** the empty row opens
- **THEN** its date is today

#### Scenario: Title missing
- **WHEN** the user saves without a title
- **THEN** nothing is stored, and the row says what is missing

#### Scenario: Company missing
- **WHEN** the user saves without a company
- **THEN** nothing is stored, and the row says what is missing

#### Scenario: Cancelled
- **WHEN** the user cancels the empty row
- **THEN** it goes, and nothing is stored

### Requirement: The first step
A new opportunity SHALL get a first step, in the state "unremarkable", with the opportunity's date and contact.

#### Scenario: First step
- **WHEN** an opportunity is created
- **THEN** it has one step, in "unremarkable", with the same date

#### Scenario: With a contact
- **WHEN** the opportunity has a contact
- **THEN** its first step has the same one

#### Scenario: In the admin
- **WHEN** an opportunity is created in the Django admin with a step
- **THEN** both are stored together

### Requirement: Where the new row went
The board SHALL put a new opportunity in its place in the order, highlight it and scroll to it. The highlight SHALL go once it was seen.

#### Scenario: Highlighted
- **WHEN** an opportunity is created
- **THEN** the board marks its row

#### Scenario: Less motion
- **WHEN** the system asks for reduced motion
- **THEN** the row is highlighted without movement

### Requirement: Deleting an opportunity
The user SHALL be able to delete an opportunity, after confirming it. Its steps and notes SHALL go with it.

#### Scenario: Deleted
- **WHEN** the user deletes an opportunity and confirms
- **THEN** its row goes from the board

#### Scenario: Steps and notes
- **WHEN** an opportunity with steps and notes is deleted
- **THEN** they are deleted too

### Requirement: Nothing changes on a visit
The system SHALL change data only when a form is sent, never when an address is opened.

#### Scenario: Opened address
- **WHEN** the address that deletes or archives is opened as a page
- **THEN** it is refused, and nothing changes

#### Scenario: Unknown opportunity
- **WHEN** an address names an opportunity that is gone
- **THEN** the answer is "not found"
