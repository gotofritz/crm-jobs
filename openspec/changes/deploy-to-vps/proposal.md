> Not accepted yet. This was plan 002, from before OpenSpec.

## Why

The board runs only on a laptop. It should be on a server, at a domain of the user's own, behind a
password, updated by a push to `main`, and backed up somewhere else.

The production settings, which were the first phase of the plan, are built.

## What Changes

- The board answers over HTTPS at a domain, behind one password.
- A push to `main` whose checks pass is deployed with no step by hand.
- The database is copied every day, kept for 14 days and sent off the server. A restore is done
  once, not assumed.
- `deploy/` holds the service, the proxy's configuration and the timer, with no real credential.
- `gunicorn` becomes a dependency.

Not included: containers, deployments without a pause, a staging environment, PostgreSQL, and any
login in Django.

## Capabilities

### New Capabilities

- `deployment`: how the board is served, protected and updated.
- `backups`: how the data is copied and brought back.

### Modified Capabilities

None.

## Impact

- New: `deploy/`, `.github/workflows/deploy.yml`, secrets of the repository for SSH.
- `pyproject.toml`: `gunicorn`.
- Steps by hand, once: the server, DNS and the certificate.
- Retiring the Google Sheet (#11) waits for the restore.
