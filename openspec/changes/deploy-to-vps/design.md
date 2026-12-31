## Context

One user, one small server. There is no build: Python is not compiled, and the stylesheet and HTMX
are committed.

```
browser ─ HTTPS ─► Caddy (TLS + basic_auth) ─► gunicorn 127.0.0.1:8000 ─► Django
                                                                            │
                                                  /var/lib/crm-jobs/db.sqlite3
```

| Path | Holds | A deployment touches it |
|------|-------|-------------------------|
| `/srv/crm-jobs` | the checkout | every time |
| `/var/lib/crm-jobs/db.sqlite3` | the data | only through migrations |
| `/etc/crm-jobs/env` | the secrets, mode 0600 | never |

## Goals / Non-Goals

**Goals:** HTTPS behind a password, deployments without steps by hand, a backup that was restored.

**Non-Goals:** containers, no pause at all, staging (the demo database is for trying things),
PostgreSQL, login in Django.

## Decisions

- **Caddy with `basic_auth`.** One shared password over TLS, no logout and no log of who did what:
  enough for one user, and no code. Another gate later changes the `Caddyfile` only.
- **`git pull`, not an image.** A checkout is already a complete deployment.
- **A second workflow, not a job in `ci-python.yml`.** A failed deployment then says nothing about the
  tests. A `needs:` does not reach across workflows, so it starts on `workflow_run`, when `CI` has
  succeeded on `main`.
- **The steps**: `git pull --ff-only`, `uv sync --frozen`, `migrate`, `collectstatic`, restart. With
  `--ff-only`, a server that someone committed on fails instead of merging. With `--frozen`, it
  installs what CI tested.
- **Two users.** `deploy` owns the checkout, and may restart this one service with sudo and nothing
  else. `crm` runs the service, reads the checkout and writes only to `/var/lib/crm-jobs`.
- **Two workers.** A slow request does not block the board, and SQLite has one writer anyway.
- **`.backup`, not `cp`.** `cp` is not safe while the database is written.
- **Port 8000 is not open.** The firewall lets in 80, 443 and SSH.

## Risks / Trade-offs

- [The database file is the only copy] → the backup, and the sheet stays until a restore was done.
- [A deployment damages the database] → it is outside the checkout, and there is a backup.
- [A bad migration] → CI runs the tests on the migrations, and the daily backup is the way back.
- [Let's Encrypt limits attempts] → DNS first, and its staging server while trying.

## Open Questions

- `deploy` runs `migrate`, but the plan gives it no write access to the database. Run it as `crm`
  through a second sudo rule, or from the service before it starts?
- Where do the copies go: restic or rsync, and to which machine?
