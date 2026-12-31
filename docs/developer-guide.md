# Developer guide

[CONTRIBUTING.md](../CONTRIBUTING.md) says how to report a problem, and what a pull request needs.
[AGENTS.md](../AGENTS.md) has the architecture, the working rules, and what is easy to break.

## Set up

You need [uv](https://docs.astral.sh/uv/), which brings Python 3.14.

```bash
# The git hooks, and make release, run these two
uv tool install pre-commit
uv tool install commitizen

git clone https://github.com/gotofritz/crm-jobs.git
cd crm-jobs
make setup   # the dependencies from uv.lock, and the git hooks
make dev     # migrate, then serve on http://localhost:8007, with Tailwind watching
make demo    # the same with made-up rows, in demo.sqlite3, which it makes again each time
```

`PORT=9000` changes the port. `make superuser` makes a login for the Django admin, at `/admin/`.

`make scenarios`, a part of `make qa`, needs [OpenSpec](https://github.com/Fission-AI/OpenSpec):

```bash
pnpm install -g @fission-ai/openspec@2.4.1
```

The compiled stylesheet is committed, so nothing needs building to run the app. Editing anything in
`assets/` does need `make css`, or `make dev`, which watches. Either fetches the pinned Tailwind
binary into `.tailwind/` the first time, with no Node and no npm.

## Layout

Django and HTMX over SQLite, with pages rendered on the server.

```
src/config/      settings, urls, wsgi
src/jobs/        the app: models, ordering, forms, views, templates, commands
assets/          the CSS sources
static/          the compiled CSS, htmx and board.js
tests/
openspec/specs/  what the app does
openspec/changes/  what is planned
infra/           the repository's settings on GitHub
```

[AGENTS.md](../AGENTS.md#boundaries) says what belongs where.

## Checks

```bash
make qa            # all that must pass: lint, types, tests with 95% coverage, scenarios,
                   # and Django's deployment checklist
make test          # the tests; narrow with ARGS="tests/jobs -k name"
make css           # compile static/css/app.css again
```

`make help` lists every target. The ones every Python repository shares are in `mk/`, kept in step
by [frip](https://github.com/gotofritz/fripouille).

## Release

There is no release yet. `make release` works out the next version from the titles of the merged
pull requests, and writes it and `CHANGELOG.md` on a branch. When its pull request merges, CI tags
the version and publishes it on GitHub.

## Repository settings

The GitHub settings are Terraform in `infra/`: squash merges only, branches
deleted once merged, secret scanning and push protection, a `main` that changes
only through a pull request whose `Python checks` and `Conventional Commit title`
checks pass, and no `claude/…` branches. Change a setting there, not on GitHub.

The `Terraform` workflow plans every pull request that touches `infra/`, with the
plan in the run summary, and applies on the merge to `main`. The state is in HCP
Terraform. [infra/README.md](../infra/README.md) has what the workflow needs.

`infra/main.tf` and `infra/imports.tf` are this repository's own. The other files
in `infra/` are shared with other repositories and managed by
[frip](https://github.com/gotofritz/fripouille). The workflow's tokens expire:
`frip setup github --renew` replaces them.

To plan from your machine against the same state, run `terraform login` once, set
`GITHUB_TOKEN`, `TF_CLOUD_ORGANIZATION` and `TF_WORKSPACE`, then `make infra`. It
applies only if you answer `yes`.

The checks of the shared workflows are required by themselves. A check job of this
repository's own goes in `required_checks` in `infra/main.tf`, by its name.
