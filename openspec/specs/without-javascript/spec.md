# without-javascript Specification

## Purpose

Keeps everything usable in a browser that runs no JavaScript.

## Requirements

### Requirement: Everything is a link or a form
Each control SHALL work as a plain link or form. Without JavaScript a form SHALL open as a page, and saving SHALL return to the board.

#### Scenario: Controls
- **WHEN** the board is shown
- **THEN** each control is a link or a form

#### Scenario: Opening a form
- **WHEN** the user follows the link for a new opportunity
- **THEN** a whole page has the form

#### Scenario: Saving
- **WHEN** the user sends it
- **THEN** the board is shown, with the new row marked

#### Scenario: Editing a value
- **WHEN** the user follows a value
- **THEN** a page has the box, and saving returns to the board

#### Scenario: Several at once
- **WHEN** the user ticks rows and sends the form
- **THEN** the rows are archived, and the same page is shown

### Requirement: Nothing is hidden
Without JavaScript every summary, note and job description SHALL be open, or open with a control of the browser's own.

#### Scenario: Summaries
- **WHEN** the board is opened on a phone
- **THEN** every summary is open

#### Scenario: Job descriptions
- **WHEN** an opportunity has an ad
- **THEN** the browser's own control opens it

### Requirement: Nothing from elsewhere
The pages SHALL load their scripts and icon from the application itself.

#### Scenario: Scripts
- **WHEN** the board is loaded
- **THEN** no script comes from another host

#### Scenario: Icon
- **WHEN** the board is loaded
- **THEN** its icon comes from the application
