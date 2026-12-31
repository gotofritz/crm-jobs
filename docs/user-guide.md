# User guide

How to install CRM Jobs, and how to follow your applications with it.

## Contents

- [Install](#install)
- [First steps](#first-steps)
- [Everyday tasks](#everyday-tasks)
  - [Read the board](#read-the-board)
  - [Add what happened](#add-what-happened)
  - [Change something](#change-something)
  - [Keep notes and the job description](#keep-notes-and-the-job-description)
  - [Put away what is finished](#put-away-what-is-finished)
  - [Keep a list of places to look](#keep-a-list-of-places-to-look)
  - [Copy the board in and out](#copy-the-board-in-and-out)
- [Configuration](#configuration)

## Install

You need [uv](https://docs.astral.sh/uv/), which brings the right Python (3.14), and `make`.

```bash
git clone https://github.com/gotofritz/crm-jobs.git
cd crm-jobs
uv sync
make migrate                        # makes the database, db.sqlite3
uv run python manage.py runserver   # starts the app
```

Open <http://localhost:8000>. The app has no login, so do not put it on a network as it is.

To look around first, `make demo` starts it with made-up applications, on
<http://localhost:8007>, in a database of its own.

## First steps

1. Press **New opportunity**. It needs a title, a company and a date, which is today unless you
   change it. Companies, contacts, sources and sectors are typed: the app suggests the ones it knows
   and remembers new ones.
2. The row gets a first step by itself. When something happens, press **+** in the row and add the
   next one.

## Everyday tasks

### Read the board

Each row is one opportunity. The card on the left has the job; the coloured cards beside it are the
steps. The colour and the name of a card are its state, in one of three groups:

| Group | What it means | States |
|---|---|---|
| ATTENTION | it needs something from you now | Error, Overdue |
| DUE | something is planned | Due, Tentative |
| COMPLETE | nothing is pending | Accepted, Success, Bad Feeling, Going Well, Ghosted, Fail, Blacklist, or a grey card with no name when there is nothing to say |

Rows with a step in ATTENTION come first, then DUE, then COMPLETE. In the first two the earliest
date leads, and in COMPLETE the latest. A row with no steps is at the very top.

If a row has more steps than fit, the arrows at its ends move them.

### Add what happened

Press **+** in the row. A step needs a state and a date, which is today unless you change it. A
title, a time, contacts (names with commas between them) and comments are optional.

The same card has **Previous step**, which settles the state of the step before it in one go: say
that the interview went well while you add the next one.

### Change something

Click a value to edit it. Enter, or leaving the box, saves it, and Escape puts the old one back.
**Edit** opens the whole card, with the empty fields too, and **Done** saves them together.

**Delete** on a step removes that step. On an opportunity it asks first, and then its steps and
notes go too.

### Keep notes and the job description

**Add note** puts a remark on the card, the newest first. Lines that start with a dash become a
list. The card shows the first two notes, and **All notes** the rest.

Paste the text of the ad in the job description, with **Edit**. It stays closed until you press
**Job description**, so you still have it when the ad has gone.

### Put away what is finished

**Archive** takes an opportunity off the board. To archive several, tick them, choose **Archive** at
the top and press **Go**. The link with the count of archived ones, next to the title, opens the
archive, where you can bring them back.

### Keep a list of places to look

**Sources**, next to the title, is a list of places to look for the next job, each with a link and
notes.

### Copy the board in and out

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

## Configuration

On your own computer it needs no configuration. Anything host-specific comes from the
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
