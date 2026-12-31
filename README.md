# CRM Jobs

![Coverage](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fgotofritz%2Fcrm-jobs%2Fmain%2FMakefile&search=COVERAGE_MIN%20%3A%3D%20(%5Cd%2B)&replace=%E2%89%A5%20%241%25&label=coverage&color=brightgreen)

Self-hosted job application tracker. Django + HTMX, SQLite, no SPA.

## Table of Contents

- [Overview](#overview)
- [User Guide](#user-guide)
- [Installation](#installation)
- [Repository settings](#repository-settings)
- [Development](#development)
- [License](#license)

## Overview

Track job opportunities from first application through final outcome. Organize by status (attention, due, complete), add notes and next steps, archive when done.

## User Guide

### Starting Out

Visit `/` to see your live opportunities. Each row shows one job:
- **Left card**: company, position, notes
- **Right cards**: steps (newest first), each with date, status, and details

Create a new opportunity with the form. Add steps to track progress. New opportunities and steps are dated today by default. Mark status to sort on the board. A new step also has a "Previous step" pulldown, to settle the state of the step before it in the same save.

Archive opportunities when done — they move out of sight but stay searchable later.

### Statuses

**ATTENTION**: something needs action now
**DUE**: something is scheduled
**COMPLETE**: nothing pending (includes applied, rejected, ghosted, etc.)

## Installation

### Prerequisites

- Python 3.14+
- [pre-commit](https://pre-commit.com/#install) — git hook manager

### Setup

```bash
git clone https://github.com/gotofritz/crm-jobs.git
cd crm-jobs

# Create virtual environment, install dependencies and set up git hooks
make setup

# Run migrations
uv run python manage.py migrate

# Start development server
uv run python manage.py runserver
```

The compiled stylesheet is committed, so nothing needs building to run the app.
Editing anything in `assets/` does need a rebuild: `make css`, or
`make dev`, which watches. Either fetches the pinned Tailwind standalone
binary into `.tailwind/` the first time — no Node, no npm.

Visit `http://localhost:8000`

### Running Tests & Checks

```bash
make dev           # sync, migrate, then runserver with Tailwind watching
make migrate       # apply migrations, seeding states, sources and sectors
make superuser     # create a login for the Django admin at /admin/
make css           # recompile static/css/app.css from assets/
make export-tsv ARGS="<dir>"  # write the board as TSV files (see below)
make import-tsv ARGS="<dir>"  # add what TSV files hold, --dry-run to preview
make demo          # rebuild demo.sqlite3 with demo rows and serve it
make test          # pytest; narrow it with ARGS="tests/jobs -k name"
make qa            # all checks (lint, type, test with coverage, deployment checklist)
make check-deploy  # Django's deployment checklist on production settings
```

`make help` lists every target. The ones every Python repository shares are in
`mk/`, kept in step by [frip](https://github.com/gotofritz/fripouille).

### Export and import

The board moves in and out as TSV: one file per kind of row
(`opportunities`, `steps`, `notes`, `companies`, `contacts`, `leads`) in a directory.

```bash
make export-tsv ARGS="backups/2026-10-19"
make import-tsv ARGS="backups/2026-10-19 --dry-run"
make import-tsv ARGS="backups/2026-10-19"
```

Import only creates: rows already on the board are skipped, never updated, and
one bad row anywhere writes nothing. `--demo` reads or writes `demo.sqlite3`
instead. It is a portable copy of the data, not a replacement for the SQLite
backup.

### Configuration

Development needs no configuration. Anything host-specific comes from the
environment:

| Variable | Default | Notes |
|----------|---------|-------|
| `DJANGO_DEBUG` | `true` | `1/true/yes/on` or `0/false/no/off`, and nothing else |
| `DJANGO_SECRET_KEY` | a development key | required once `DJANGO_DEBUG` is off |
| `DJANGO_ALLOWED_HOSTS` | empty | comma separated |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | empty | comma separated, with scheme |
| `DJANGO_HSTS_SECONDS` | `31536000` (one year) | ignored while `DJANGO_DEBUG` is on |
| `DJANGO_DB_PATH` | `./db.sqlite3` | `make demo` sets it to `./demo.sqlite3` |
| `DJANGO_DEMO_DB_PATH` | `./demo.sqlite3` | what `--demo` reads or writes |

`DJANGO_SECRET_KEY` is required as soon as `DJANGO_DEBUG=false`: the process
refuses to start without it, so the marked-insecure development key in this
repository cannot reach production.

## Repository settings

The GitHub settings are Terraform in `infra/`: squash merges only, branches
deleted once merged, secret scanning and push protection, a `main` that changes
only through a pull request whose `qa (3.14)` and `Conventional Commit title`
checks pass, and no `claude/…` branches. Change a setting there, not on GitHub.

The `Terraform` workflow plans every pull request that touches `infra/`, with the
plan in the run summary, and applies on the merge to `main`. The state is in HCP
Terraform. [infra/README.md](./infra/README.md) has what the workflow needs.

`infra/main.tf` and `infra/imports.tf` are this repository's own. The other files
in `infra/` are shared with other repositories and managed by
[frip](https://github.com/gotofritz/fripouille). The workflow's tokens expire:
`frip setup github --renew` replaces them.

To plan from your machine against the same state, run `terraform login` once, set
`GITHUB_TOKEN`, `TF_CLOUD_ORGANIZATION` and `TF_WORKSPACE`, then `make infra`. It
applies only if you answer `yes`.

After any change that renames a check job in `ci.yml` or `pr-title.yml`, update
`required_checks` in `infra/main.tf` to match, or pull requests wait for a check
that never reports.

## Development

See [AGENTS.md](./AGENTS.md) for project workflow, code standards, and branching.

What the app does is in [openspec/specs/](./openspec/specs/), and what is planned in
[openspec/changes/](./openspec/changes/).

## License

[MIT](./LICENSE)
