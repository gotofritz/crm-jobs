# AGENTS.md

Read these first. They apply here, and frip manages them: don't edit them in this
repository.

@.agents/rules/common.md
@.agents/rules/tdd.md
@.agents/rules/openspec.md
@.agents/rules/python.md

## Architecture

A job tracker for one user: Django and HTMX, rendered on the server, over SQLite. No SPA, no
Node, no JavaScript build.

```
src/config/   settings (read from the environment), urls, wsgi
src/jobs/     the app: models, ordering, forms, views, templates, commands
assets/       the CSS sources; static/ holds the compiled CSS, htmx and board.js
infra/        Terraform for the repository's settings on GitHub
docs/         initial-context, plans, archive
```

In production, once `docs/plans/002-deploy-to-vps.md` is built:

```
browser -> Caddy (TLS + basic_auth) -> gunicorn 127.0.0.1:8000 -> Django -> SQLite
```

`docs/initial-context.md` has the design of each part, and is long. Find the section with
`grep -n '^#' docs/initial-context.md`, and read only what your change touches. Update it, and
the sections here, before merging a change to the architecture, boundaries or core patterns.

## Boundaries

| Concern | Lives in | Never in |
|---------|----------|----------|
| Fields, relationships | `models.py` | views, templates |
| Sort and ordering rules | `ordering.py`, pure functions | views, templates |
| Validation, coercion | `forms.py` | views, `save()` |
| Fetch and render | `views.py` | business rules |
| Markup, data attributes | templates | business rules |
| Colour, size, spacing | CSS | models, views, templates |

The models know nothing about how anything looks. A hex value in `models.py` means the design
is wrong.

## Django

- Use what Django has before adding a package: the ORM, `ModelForm`, management commands.
  `pydantic` is only for what is outside the ORM, such as parsing configuration.
- Migrations are committed. Never edit one that has been applied in production; add one.
- Never edit the production database by hand: write a data migration or a command.
- Views return whole rows for HTMX to swap. The board renders again only when the order
  changes. `request.htmx` chooses between partial and full.
- Templates are in `src/jobs/templates/jobs/`, partials prefixed `_`.
- Tests are functions, never `django.test.TestCase`, and ask for the `db` fixture when they
  use the database.

## Frontend

- HTMX is vendored in `static/`, never loaded from a CDN. No dependency may pull in Node or a
  JavaScript build.
- `static/css/app.css` is compiled and committed: run `make css` after changing `assets/`.
  Every task that writes it passes `--minify`.
- Paths in `assets/app.css` are relative to that file. A root-relative `@import` fails the
  build; a root-relative `@source` builds, and silently scans nothing.
- Python and templates carry identity (`data-state`, `data-group`), and CSS decides the look.
  The colours of the states live in one stylesheet, with a `data-group` fallback.
- `static/js/board.js` is the one script written by hand, and only an enhancement: without it
  every summary is open and the steps scroll. `.has-js` scopes the rules that depend on it.
- Before changing a row's layout, read "The board" in `docs/initial-context.md`. Easy to break:
  the track scrolls and not the row, `--row-spacing` stays larger than `--board-gap`, and the
  tray's edge is never dashed, because dashed means GHOSTED.

## Data & Secrets

- The database is outside the repository in production (`/var/lib/crm-jobs/db.sqlite3`), and
  `./db.sqlite3`, which git ignores, locally. Never commit one.
- SQLite runs with WAL, `synchronous=NORMAL` and `transaction_mode=IMMEDIATE`.
- Secrets come from the environment, never from the repository. A committed Caddyfile holds a
  placeholder hash.
- Check that a backup restores before a change that could lose data.

## Plans

- `docs/plans/` holds the plans from before OpenSpec that are not built yet. A new change goes
  through OpenSpec.
- A finished plan moves to `docs/archive/` in the same PR, with `git mv` and the same name,
  `NNN-name-of-plan.md`. Update the links to it. `tests/test_plans.py` checks the names and
  that no number is used twice.

## Only here

- Coverage must be at least 95% (`make test-cov`, part of `make qa`). `make qa` also runs
  Django's `check --deploy`, which must be clean.
- PR titles are at most 50 characters.
- frip manages `mk/`, `infra/` except `main.tf` and `imports.tf`, and the workflows
  `audit-python.yml`, `pr-title.yml` and `terraform.yml`: don't edit them here. This
  repository's own make targets go in `Makefile`.
- The repository's settings are in `infra/main.tf` (Terraform): change them there, not on
  GitHub. A PR that touches it gets a plan, and the merge to `main` applies it.
