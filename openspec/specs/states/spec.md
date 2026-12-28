# states Specification

## Purpose

Says how a step went, in words and in colour, so that the board can be read at a glance.

## Requirements

### Requirement: The states
The system SHALL come with twelve states, each in one of the groups ATTENTION, DUE and COMPLETE. The state of a step SHALL be chosen from the list, not typed.

#### Scenario: New installation
- **WHEN** the database is made
- **THEN** it has the twelve states in their order

#### Scenario: Choosing
- **WHEN** the user sets the state of a step
- **THEN** the field is a list to choose from

#### Scenario: State in use
- **WHEN** a state that has steps is deleted
- **THEN** the deletion is refused

### Requirement: Colour and name
A step card SHALL have the colour of its state and SHALL print the state's name, except "unremarkable", which prints none. Text SHALL have a contrast of at least 4.5 to 1 on every colour.

#### Scenario: Name printed
- **WHEN** a step is "ghosted"
- **THEN** its card says "Ghosted"

#### Scenario: Nothing to say
- **WHEN** a step is "unremarkable"
- **THEN** its card prints no state

#### Scenario: Legible
- **WHEN** any state is shown
- **THEN** its text has enough contrast, on its controls too

#### Scenario: Ghosted
- **WHEN** a step is "ghosted"
- **THEN** its card also has a dashed edge

### Requirement: A state of one's own
A state that is added as data SHALL have the colours of its group.

#### Scenario: New state
- **WHEN** a state "on hold" is added to the group DUE
- **THEN** its cards have the colours of DUE
