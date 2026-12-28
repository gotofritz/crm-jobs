# names Specification

## Purpose

Lets companies, contacts, sources and sectors be typed instead of managed.

## Requirements

### Requirement: Typing a name
A company, contact, source or sector SHALL be typed as text. The system SHALL use the one it knows by that name, ignoring case and extra spaces, and SHALL make a new one otherwise.

#### Scenario: New name
- **WHEN** the user types a company that is not known
- **THEN** it is created, with no more than its name

#### Scenario: Known name
- **WHEN** the user types "ACME" and "Acme" is known
- **THEN** "Acme" is used, and keeps its spelling

#### Scenario: Extra spaces
- **WHEN** the name is typed with spaces around or inside it
- **THEN** it is the same name

#### Scenario: Same sector twice
- **WHEN** two companies are given "FinTech" and "fintech"
- **THEN** there is one sector

#### Scenario: Left empty
- **WHEN** the source is left empty
- **THEN** the opportunity has none

#### Scenario: Form refused
- **WHEN** a form with a new company is not valid
- **THEN** the company is not created

### Requirement: Suggestions
A box for a name SHALL suggest the names that are known, in alphabetical order, and SHALL accept any other.

#### Scenario: Suggested
- **WHEN** the user opens a new opportunity
- **THEN** the box for the company suggests the known ones

#### Scenario: In a single value
- **WHEN** the user clicks a sector on a card
- **THEN** its box suggests the sectors, and the page carries no other list

#### Scenario: Contacts of a step
- **WHEN** the user opens a new step
- **THEN** the box suggests the known contacts

#### Scenario: Not on the list
- **WHEN** the user types a name that is not suggested
- **THEN** it is accepted

#### Scenario: Order
- **WHEN** the suggestions are shown
- **THEN** they are in alphabetical order

### Requirement: Names to start with
A new installation SHALL know some sources and sectors.

#### Scenario: New installation
- **WHEN** the database is made
- **THEN** the starting sources and sectors are suggested

### Requirement: Details of a company
A new opportunity at a known company SHALL NOT clear the details of the company that were left empty.

#### Scenario: Known company
- **WHEN** an opportunity is added at a company with a head office, and that box is left empty
- **THEN** the company keeps its head office

### Requirement: What a deletion takes along
The system SHALL refuse to delete a company that has opportunities. Deleting a source or contact SHALL leave the opportunity, without it.

#### Scenario: Company in use
- **WHEN** a company with an opportunity is deleted
- **THEN** the deletion is refused

#### Scenario: Source in use
- **WHEN** the source of an opportunity is deleted
- **THEN** the opportunity stays, with no source

#### Scenario: Contact in use
- **WHEN** the contact of an opportunity is deleted
- **THEN** the opportunity stays, with no contact
