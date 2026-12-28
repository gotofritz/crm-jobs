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
docs/         design.md, the reasons
```

In production, once `openspec/changes/deploy-to-vps` is built:

```
browser -> Caddy (TLS + basic_auth) -> gunicorn 127.0.0.1:8000 -> Django -> SQLite
```

`docs/design.md` has the reasons, and the decisions to keep. Read the section your change touches,
and update it, and the sections here, before merging a change to the architecture, boundaries or
core patterns. Behaviour goes in the specs, not there.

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
- Before changing a row's layout, read "The board" in `docs/design.md`. Easy to break:
  the track scrolls and not the row, `--row-spacing` stays larger than `--board-gap`, and the
  tray's edge is never dashed, because dashed means GHOSTED.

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
