# AGENTS.md

Read these first. They apply here, and frip manages them: don't edit them in this
repository.

@.agents/rules/common.md
@.agents/rules/tdd.md
@.agents/rules/openspec.md
@.agents/rules/python.md
@.agents/rules/django.md

## Architecture

A job tracker for one user: Django and HTMX, over SQLite.

```
src/config/   settings (read from the environment), urls, wsgi
src/jobs/     the app: models, ordering, forms, views, templates, commands
assets/       the CSS sources; static/ holds the compiled CSS, htmx and board.js
infra/        Terraform for the repository's settings on GitHub
openspec/     what the app does, and the changes to come
```

In production, once `openspec/changes/deploy-to-vps` is built:

```
browser -> Caddy (TLS + basic_auth) -> gunicorn 127.0.0.1:8000 -> Django -> SQLite
```

Before merging a change to the architecture, boundaries or core patterns, update this file. Behaviour
goes in the specs.

## Boundaries

| Concern | Lives in | Never in |
|---------|----------|----------|
| Fields, relationships | `models.py` | views, templates |
| Sort and ordering rules | `ordering.py`, pure functions | views, templates |
| Validation, coercion | `forms.py` | views, `save()` |
| Fetch and render | `views.py` | business rules |
| Markup, data attributes | templates | business rules |
| Colour, size, spacing | CSS | models, views, templates |

A hex value in `models.py` means the design is wrong.

Easy to break, and not obvious from any one file:

- **Callers ask for `.live()` or `.archived()`.** No manager leaves rows out silently.
- **`State.slug` is the key** for the code and the stylesheet; `name` is only what a card prints.
- **`in_board_order()` returns a list**: the date rule turns around in COMPLETE, which one `ORDER BY`
  cannot say.
- **The field to edit is in the address**, so only those in `forms.EDITABLE` are allowed.
  `FieldScoped` cuts a form down to the field that was sent, or the others would be emptied.
- **Typed names are resolved in `save`, never in `clean`**, so that a refused form leaves nothing.
- **An opportunity's first step is made by `Opportunity.add_first_step()`**, not by a view.
- **The import goes through the board's own forms**, and a dry run is a real import rolled back.
- **`--demo` picks a database alias.** Never change a path after Django has started.
- **On SQLite, ignoring case works for ASCII only.**
- **`security.W008` is silenced on purpose**: the proxy redirects to HTTPS, and Django would loop.

## Django

- `pydantic` is only for what is outside the ORM, such as parsing configuration.
- Never edit the production database by hand: write a data migration or a command.
- Views return whole rows for HTMX to swap. The board renders again only when the order
  changes.
- Templates are in `src/jobs/templates/jobs/`.

## Frontend

- `static/css/app.css` is compiled and committed: run `make css` after changing `assets/`.
  Every task that writes it passes `--minify`.
- Paths in `assets/app.css` are relative to that file. A root-relative `@import` fails the
  build; a root-relative `@source` builds, and silently scans nothing.
- Identity is in `data-state` and `data-group`. The colours of the states live in one
  stylesheet, with a `data-group` fallback.
- `static/js/board.js` is the one script written by hand. Without it every summary is
  open and the steps scroll. `.has-js` scopes the rules that depend on it.
- A row's layout is easy to break. The track scrolls and not the row, and needs `min-width: 0`.
  `--row-spacing` stays larger than `--board-gap`. The tray's edge is never dashed, because dashed
  means GHOSTED. Everything stretches: centring at any level shrinks the steps to their text.
- The arrows read the scroll position, not a count of clicks.
- What measures runs again after a swap: arrows, notes and job description.
- Escape restores the old text before it asks for the value again: removing the box causes a blur, and
  a blur saves.

## Data & Secrets

- The database is outside the repository in production (`/var/lib/crm-jobs/db.sqlite3`), and
  `./db.sqlite3`, which git ignores, locally. Never commit one.
- Secrets come from the environment, never from the repository. A committed Caddyfile holds a
  placeholder hash.
- Check that a backup restores before a change that could lose data.

## Specs

What the app does is in `openspec/specs/<area>/spec.md`: read only the areas you change. A test
names the scenario it covers in a comment above it:

```python
# @openspec steps#same-state
def test_choosing_the_same_state_changes_nothing(...) -> None:
```

- The reference is `<area>#<scenario>`, in lower case, every run of other characters one hyphen.
  Use `<area>#<requirement>#<scenario>` when two requirements of an area share a scenario name.
- `make scenarios` (part of `make qa`) fails on a scenario with no test, and on a reference to no
  scenario. It needs `npm install -g @fission-ai/openspec@2.4.1`.
- It does not check `openspec/changes/`: add the references in the PR that archives the change.

## Only here

- Coverage must be at least 95% (`make test-cov`, part of `make qa`). `make qa` also runs
  Django's `check --deploy`, which must be clean.
- PR titles are at most 50 characters.
- frip manages `mk/`, `infra/` except `main.tf` and `imports.tf`, and the workflows
  `audit-python.yml`, `pr-title.yml` and `terraform.yml`: don't edit them here. This
  repository's own make targets go in `Makefile`.
- The repository's settings are in `infra/main.tf` (Terraform): change them there, not on
  GitHub. A PR that touches it gets a plan, and the merge to `main` applies it.
