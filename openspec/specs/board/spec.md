# board Specification

## Purpose

Shows every live application on one page, the one that needs something first.

## Requirements

### Requirement: One row for each opportunity
The board SHALL show one row for each opportunity that is not archived, with a summary card and a card for each step.

#### Scenario: Opening the board
- **WHEN** the user opens `/`
- **THEN** the page shows the live opportunities

#### Scenario: No steps
- **WHEN** an opportunity has no steps
- **THEN** its row shows the summary card and no step card

#### Scenario: Archived opportunity
- **WHEN** an opportunity is archived
- **THEN** it is not on the board, and the header counts it

### Requirement: Order of the rows
The board SHALL put an opportunity with no steps first. It SHALL order the others by their leading step: ATTENTION before DUE before COMPLETE, then by the state's own place in the list, then by date and time, the earliest first, except in COMPLETE, where the latest is first.

#### Scenario: Attention first
- **WHEN** one row leads with a step in ATTENTION and another with one in COMPLETE that has a later date
- **THEN** the one in ATTENTION is above

#### Scenario: Nothing recorded yet
- **WHEN** an opportunity has no steps
- **THEN** it is above every other

#### Scenario: Same group
- **WHEN** two rows lead with steps of the same group
- **THEN** the state's place in the list decides, and then the date

#### Scenario: Several steps
- **WHEN** an opportunity has several steps
- **THEN** only the leading one decides its place

### Requirement: Only what is filled in
A card SHALL show the title, company and date of an opportunity, and an optional field only when it has a value.

#### Scenario: Empty optional field
- **WHEN** an opportunity has no source
- **THEN** its card has no line for the source

#### Scenario: Filled optional field
- **WHEN** an opportunity has a source
- **THEN** its card shows it

#### Scenario: Empty field of a step
- **WHEN** a step has no time or comments
- **THEN** its card has no line for them

### Requirement: Lists in free text
The board SHALL show lines that start with a dash, a star or a bullet as a list, in notes and in the comments of a step. It SHALL show anything else as it was typed, and never as HTML.

#### Scenario: Dashes
- **WHEN** a note has two lines that start with a dash
- **THEN** the card shows a list of two

#### Scenario: Other bullets
- **WHEN** the lines start with a star or a bullet
- **THEN** they are a list too

#### Scenario: HTML in a note
- **WHEN** a note has `<b>` in it
- **THEN** the card shows the characters

#### Scenario: Star inside a sentence
- **WHEN** a line starts with a star that belongs to a word
- **THEN** it is not a list

#### Scenario: Title of a step
- **WHEN** the title of a step starts with a dash
- **THEN** it stays a title

### Requirement: Constant cost
The board SHALL need the same number of database queries however many rows it has.

#### Scenario: Three rows
- **WHEN** the board has three rows, each with a step
- **THEN** it takes as many queries as for one
