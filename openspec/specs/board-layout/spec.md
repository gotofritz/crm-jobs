# board-layout Specification

## Purpose

Keeps a row readable on a laptop and on a phone, however much it holds.

## Requirements

### Requirement: A row on a laptop
On a wide screen the summary card SHALL stay in its place while the steps beside it scroll sideways, without moving the page or other rows. The cards of a row SHALL have one height.

#### Scenario: Many steps
- **WHEN** a row has more steps than fit
- **THEN** only the steps of that row scroll

#### Scenario: Cards of different length
- **WHEN** one card has much more text than the others
- **THEN** all of them are as high

### Requirement: A row on a phone
On a narrow screen a row SHALL be stacked: the summary, then one step at a time, then the job description.

#### Scenario: Narrow screen
- **WHEN** the board is opened on a phone
- **THEN** the summary is above the steps, and one step is shown

### Requirement: Arrows
The steps SHALL have an arrow at each end that moves them by one card. The arrows SHALL be hidden until the script runs.

#### Scenario: Script not running
- **WHEN** the browser runs no JavaScript
- **THEN** there are no arrows, and the steps scroll

### Requirement: What belongs together
A row SHALL sit on a background of its own with an edge around it, and rows SHALL be further apart than the parts of one row. The edge SHALL NOT be dashed, because a dashed edge means GHOSTED.

#### Scenario: Open job description
- **WHEN** a job description is open between two rows
- **THEN** it is on the background of its own row

#### Scenario: Edge of a row
- **WHEN** any row is shown
- **THEN** its edge is a solid line, darker than that of a card
