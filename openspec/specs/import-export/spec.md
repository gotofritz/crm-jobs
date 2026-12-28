# import-export Specification

## Purpose

Moves the whole board out as text files, and back in.

## Requirements

### Requirement: Exporting
`export_tsv <folder>` SHALL write six files of tab-separated values, for opportunities, steps, notes, companies, contacts and the sources page, archived opportunities included. Rows SHALL name each other by what the user sees, never by number.

#### Scenario: Export
- **WHEN** the user exports into an empty folder
- **THEN** it has one file for each kind, with a header

#### Scenario: Rows that belong together
- **WHEN** a step is exported
- **THEN** its row has the company, title and date of its opportunity

#### Scenario: Archived opportunity
- **WHEN** an archived opportunity is exported
- **THEN** its row has the time it was archived

#### Scenario: Earlier export
- **WHEN** the folder holds an export
- **THEN** it is not overwritten, and the command says so

### Requirement: Importing only adds
`import_tsv <folder>` SHALL add the rows that are not there yet, with the rules of the board. It SHALL skip a row that is there, and SHALL NOT change it.

#### Scenario: Empty database
- **WHEN** an export is imported into an empty database
- **THEN** exporting that one gives the same files

#### Scenario: Again
- **WHEN** the same files are imported a second time
- **THEN** every row is skipped

#### Scenario: Changed since
- **WHEN** a row was edited on the board after the export
- **THEN** the import leaves the edit

#### Scenario: Some files only
- **WHEN** the folder has only some of the files
- **THEN** those are imported

### Requirement: All or nothing
If any row has a problem, the import SHALL write nothing, and SHALL list every problem with its file, line and column.

#### Scenario: Bad rows
- **WHEN** two rows have problems
- **THEN** both are listed, and nothing is written

#### Scenario: Unknown state
- **WHEN** a step names a state that is not known
- **THEN** it is a problem, and no state is made

#### Scenario: Step on its own
- **WHEN** a step names an opportunity that is nowhere
- **THEN** it is a problem

#### Scenario: Wrong header
- **WHEN** a file has a column that is missing or not known
- **THEN** it is a problem, and no file is imported

#### Scenario: Wrong folder
- **WHEN** the folder does not exist, or has none of the files
- **THEN** the command says so

### Requirement: Trying it first
`--dry-run` SHALL report what the import would do, and SHALL write nothing.

#### Scenario: Dry run
- **WHEN** the user imports with `--dry-run`
- **THEN** the report is that of a real import, and the database stays as it was

### Requirement: Files from other programs
The import SHALL read files that a spreadsheet wrote: with a byte order mark, with the columns in another order, or in the Windows encoding, which it says.

#### Scenario: Tabs and line breaks
- **WHEN** a note has tabs, quotes and line breaks
- **THEN** they are the same after export and import

#### Scenario: Windows encoding
- **WHEN** a file is not UTF-8
- **THEN** it is read as Windows-1252, and the report says so

#### Scenario: Other order
- **WHEN** the columns are in another order
- **THEN** the file is read

#### Scenario: Byte order mark
- **WHEN** the file starts with one
- **THEN** it is ignored
