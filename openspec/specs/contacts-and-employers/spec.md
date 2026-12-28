# contacts-and-employers Specification

## Purpose

Remembers where a contact worked and when, across every opportunity they were part of.

## Requirements

### Requirement: Where a contact worked
A contact SHALL have any number of periods of employment, which may overlap. A period with no start or no end SHALL be open on that side. The same period SHALL NOT be stored twice.

#### Scenario: Both dates
- **WHEN** a period has a start and an end
- **THEN** it covers the days from one to the other

#### Scenario: No end
- **WHEN** a period has no end
- **THEN** it covers every day from its start

#### Scenario: No start
- **WHEN** a period has no start
- **THEN** it covers every day up to its end

#### Scenario: Two jobs at once
- **WHEN** two periods of a contact overlap
- **THEN** both are stored

#### Scenario: Same period again
- **WHEN** a period is stored a second time
- **THEN** it is refused

### Requirement: Changing company
When a contact moves to another company, the opportunities they were named on SHALL keep them.

#### Scenario: Contact moves
- **WHEN** a contact gets a period at a new company
- **THEN** their earlier opportunities still name them

### Requirement: Everything in the admin
The Django admin SHALL list every kind of record, so that duplicates can be cleaned up there.

#### Scenario: Opening the admin
- **WHEN** an administrator opens the admin
- **THEN** every kind of record is there
