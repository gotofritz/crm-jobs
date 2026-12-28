# Design

Why the application is built the way it is, and which decisions to keep. What it does is in
`openspec/specs/`, and the rules for changing it are in `AGENTS.md`.

## One small Django app

Pages are rendered by the server, and HTMX swaps parts of them. There is no Node, no build of
JavaScript and no second service. It replaced a Google Sheet with a script, and keeps that
script's rules for the order of things.

- The code is in `src/` and the tests in `tests/`, so that the wheel carries no tests and the
  coverage measures the application only.
- `pydantic` is not used for models: the ORM already does that work.
- `django-types` is there because `ty` cannot see what Django's metaclass adds. Reverse accessors
  that it still misses are declared under `if TYPE_CHECKING:`.
- Migrations are outside ruff, ty and the coverage. `test_seed.py` checks what they produce.

## Data model

- **`Company`, `Contact`, `Source`, `Sector`** recur across opportunities. All of a company but
  its name is optional, because it is usually created while adding an opportunity.
- **`Employment`** is one row for each period, so a contact can move without old opportunities
  losing them. An empty bound means open.
- **`Lead`** is a line of the sources page. It is not `Source`, which says where an opportunity
  came from.
- **`Opportunity`** is live while `archived_at` is empty. Callers ask for `.live()` or
  `.archived()`: no manager leaves rows out silently.
- **`Note`** is a row and not a line of text, so each has a date and can be deleted alone.
  `created_at` is a `default` and not `auto_now_add`, because the import and the demo data set it.
- **`State`** is data: `slug` is the key for the code and the stylesheet, which leaves `name` free
  to be what a card prints. `unremarkable` has an empty name.
- **`Group`** is an enum, because code branches on the three of them. Their rank is a rule about
  order, so it is in `ordering.py`.

Deleting is refused (`PROTECT`) for a company with opportunities and a state with steps, clears the
field (`SET_NULL`) for a source or contact, and goes along (`CASCADE`) for steps, notes and periods
of employment.

## Ordering

The rules are pure functions over steps, so they are tested without a database.

- **The date rule turns around in COMPLETE.** While something is pending, the oldest is the most
  urgent. When nothing is, only the latest is worth a look.
- **`in_board_order()` returns a list**, because that turn depends on the group, and one `ORDER BY`
  cannot say it. It fetches everything the board prints, so the number of queries is fixed.
- **`ordering.py` imports nothing from the models** at run time. A test checks that every group has
  a rank.

## The board

A row is two blocks, the summary and the steps, and a third for the job description.

- **The track scrolls, not the row.** Otherwise the scrollbar runs under the summary too.
  `min-width: 0` on the track is needed: without it the track grows and pushes the row wide.
- **A row has a background of its own**, or an open job description could belong to the row above or
  below. `--row-spacing` stays larger than `--board-gap`, or the background groups nothing. The page
  is the darker of the two, because a tinted row would look like one of the pale states.
- **The row's edge is solid and dark.** Dashed means GHOSTED, and dotted at one pixel reads as a
  faint line.
- **Everything stretches**: row, steps block, track, cards. Centring at any level makes the steps
  shrink to their text.
- **The arrows read the scroll position**, not a count of clicks, which would be wrong after using
  the trackpad. On a laptop an arrow with nowhere to go is hidden. On a phone it turns grey, because
  hiding it would change the width of the card.
- **The job description uses `columns` with a width**, not a number, so the viewport decides how
  many there are.
- **Its control moves.** The block is a native `<details>`. With the script, a laptop hides it while
  it is closed and shows a button in the summary card. A phone keeps its bar, since the summary
  there is collapsed.
- **Notes are cut by number and by height**, since one long note can be four lines. The cut is
  lifted while an empty note is open, or its buttons would be hidden.

## Changing things

Nothing opens beside the card: it edits itself. A new row, step or note is an empty card in the
place where it will be.

- **The field is in the address**, so `forms.EDITABLE` lists the ones allowed.
- **`FieldScoped` cuts a form down to the field that was sent.** The whole form would refuse the
  request for the others, and an edit that never sent the contacts would empty them.
- **What comes back is measured, not guessed.** The view reads the board's order before and after.
  If it differs, the whole board is sent, otherwise the row or the value.
- **The first step is made by `Opportunity.add_first_step()`**, not by the view, so another way of
  creating an opportunity cannot forget it.
- **Escape restores the old text before it asks for the value again**, because removing the box
  causes a blur, and a blur saves.
- **The title is not a button**, because it holds a link. A phone has a chevron next to it.

## Names

There are no pages to manage companies, contacts, sources or sectors: typing a name is enough.

- **Names are resolved in `save`, never in `clean`**, so a refused form leaves nothing behind.
- **`forms.suggesting` puts `list` on the box, and the view reads it back** to decide which lists the
  page needs. A box with no list, or a list with no box, would fail silently.
- **`autocomplete="off"`** stops the browser's own history from covering the suggestions.
- **States are chosen, not typed**, because a new one needs a group and a place in the order.
- **On SQLite, ignoring case works for ASCII only.**

## Colour

The model knows that a step has a state in a group, and nothing about its look. Templates write
`data-state` and `data-group`, and `assets/states.css` alone decides what they mean. Tests fail on a
hex value in Python or a template, measure the contrast of each pair, and compare the source with
the compiled file.

## The script

`static/js/board.js` only adds to what the server sends. The rules that depend on it are under
`.has-js`, a class that it sets itself, so without it a phone gets the laptop's board.

- One `click` listener on the document serves rows that are swapped in later.
- What measures has to run again after a swap: arrows, notes and job description.
- There is no JavaScript test runner. `test_progressive_enhancement.py` reads the script for the
  `data-` attributes it looks for, and fails when the board lacks one.

## Static files

- **The compiled stylesheet is committed**, so neither CI nor a deployment needs Tailwind.
- **Paths in `assets/app.css` are relative to it.** A root-relative `@import` fails the build. A
  root-relative `@source` is worse: it builds, and finds no classes.
- **WhiteNoise serves the files, with `CompressedStaticFilesStorage`.** File names with a hash would
  need `collectstatic` before any page could be rendered, tests included.

## Databases

There are two aliases, `default` and `demo`, made by one function. A command's `--demo` picks an
alias, instead of changing a path after Django has started. `make demo` deletes `demo.sqlite3` by
name, so it sets the path itself and ignores the environment. Tests use a database in memory; the
`demo_board` fixture has the demo's rows.

## Import and export

- `tsv.py` reads and writes one file, `transfer.py` knows the tables, their keys and the
  transaction, and the two commands touch the files and print the report.
- **Rows name each other by what identifies them**: a company by name, an opportunity by company,
  title and date, a step by its opportunity, state, date, time and title.
- **The import goes through the board's own forms**, so it accepts what a card would.
- **A dry run is a real import that is rolled back**, so the two cannot differ.
- **Two contacts with one name become one** on import, since contacts are found by name.
- **Leads are written oldest first**, so that "newest first" is the same after an import.
- It copies the data. It is not the backup of the database.

## Security

- `security.W008` is silenced. The proxy redirects to HTTPS, and if Django did it too it would loop,
  or have to trust a header.
- Secure cookies and HSTS follow `DJANGO_DEBUG`, so that production is one switch.
- `make check-deploy`, part of `make qa`, runs Django's own checklist with production settings.
