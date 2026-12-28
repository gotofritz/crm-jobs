# job-descriptions Specification

## Purpose

Keeps the text of the job ad with the opportunity, out of the way until it is wanted.

## Requirements

### Requirement: Closed until asked for
The board SHALL show a job description below the row's other cards, closed until the user opens it.

#### Scenario: Long ad
- **WHEN** an opportunity has an ad of 2000 characters
- **THEN** the row has a control that opens it below the steps

#### Scenario: Not in the summary
- **WHEN** an opportunity has an ad
- **THEN** the summary card does not repeat it

#### Scenario: No ad
- **WHEN** an opportunity has no ad
- **THEN** there is nothing to open

### Requirement: Where the control is
On a laptop the summary card SHALL have the control that opens the job description, and on a phone the description's own bar SHALL be the control.

#### Scenario: On a laptop
- **WHEN** the ad is closed on a wide screen
- **THEN** the row shows nothing of it but a button in the summary card

#### Scenario: On a phone
- **WHEN** the ad is closed on a narrow screen
- **THEN** its bar is there to open it

### Requirement: Readable text
An open job description SHALL be laid out in columns on a wide screen and in one column on a phone, and SHALL keep the line breaks that it was pasted with.

#### Scenario: Wide screen
- **WHEN** an ad is open on a laptop
- **THEN** its text is in columns

#### Scenario: Narrow screen
- **WHEN** an ad is open on a phone
- **THEN** its text is in one column

#### Scenario: Line breaks
- **WHEN** the ad was pasted with line breaks
- **THEN** they are kept

### Requirement: Editing the ad
The user SHALL be able to edit the job description where it is shown, and to empty it.

#### Scenario: Edited in place
- **WHEN** the user clicks the open ad, changes it and leaves the box
- **THEN** the new text is saved

#### Scenario: Emptied
- **WHEN** the user empties the ad
- **THEN** the opportunity has no ad
