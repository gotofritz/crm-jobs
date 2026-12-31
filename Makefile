PY_PATHS := .
COVERAGE_MIN := 95

# The development server's port, e.g. make dev PORT=9000
PORT ?= 8007

# Pinned, so a later release cannot quietly change what static/css/app.css is.
TAILWIND_VERSION := 4.3.3
TAILWIND := .tailwind/tailwindcss
# Every target that writes static/css/app.css uses these flags: the file is
# committed, so a watch that left it unminified would rewrite it on every run.
TAILWIND_BUILD := $(TAILWIND) -i assets/app.css -o static/css/app.css --minify

include mk/common.mk
include mk/python.mk

.PHONY: check-deploy css demo dev export-tsv import-tsv infra makemigrations migrate scenarios serve superuser tailwind-install

qa: check-deploy scenarios

check-deploy: ## Run Django's deployment checklist against production-shaped settings
	@DJANGO_DEBUG=false \
	DJANGO_ALLOWED_HOSTS=crm.example.com \
	DJANGO_CSRF_TRUSTED_ORIGINS=https://crm.example.com \
	DJANGO_SECRET_KEY=$$(uv run python -c "import secrets; print(secrets.token_urlsafe(64))") \
	uv run python manage.py check --deploy --fail-level WARNING

css: tailwind-install ## Compile assets/app.css into static/css/app.css
	$(TAILWIND_BUILD)

# Its database is a plain value, not a setting: the target deletes demo.sqlite3
# by name, so that must be the file it then writes to. `make dev` keeps
# db.sqlite3.
demo: export DJANGO_DB_PATH = demo.sqlite3
demo: tailwind-install ## Rebuild demo.sqlite3 from scratch and serve it, leaving db.sqlite3 alone
	rm -f demo.sqlite3 demo.sqlite3-wal demo.sqlite3-shm
	uv run python manage.py migrate
	uv run python manage.py seed_demo
	@$(MAKE) --no-print-directory serve

dev: ## Sync, migrate, then run the development server with Tailwind watching
	uv sync
	@$(MAKE) --no-print-directory migrate serve

export-tsv: ## Write the board as TSV files: make export-tsv ARGS="<dir> [--demo]"
	uv run python manage.py export_tsv $(ARGS)

import-tsv: ## Add what TSV files hold: make import-tsv ARGS="<dir> [--demo] [--dry-run]"
	uv run python manage.py import_tsv $(ARGS)

infra: ## Show the plan for the GitHub repo settings in infra/ and apply it on yes (CI applies them on merge)
	@for v in GITHUB_TOKEN TF_CLOUD_ORGANIZATION TF_WORKSPACE; do \
		if [ -z "$$(printenv $$v)" ]; then echo "$$v not set: see 'Repository settings' in docs/developer-guide.md" >&2; exit 1; fi; \
	done
	terraform -chdir=infra init -input=false
	terraform -chdir=infra apply

makemigrations: ## Generate migrations for model changes
	uv run python manage.py makemigrations $(ARGS)

migrate: ## Apply database migrations
	uv run python manage.py migrate $(ARGS)

scenarios: ## Check that every scenario in openspec/specs has a test, and that every @openspec reference resolves
	uv run pytest --tb=short --no-header -q -m "openspec or not openspec" tests/test_scenarios.py

# The shell starts the watch in the background, where ctrl-c does not reach it,
# so the trap stops it when the server ends.
serve: tailwind-install ## Run the development server on PORT, with Tailwind rebuilding on change
	@$(TAILWIND_BUILD) --watch=always & watch=$$!; \
	trap 'kill $$watch' EXIT; trap 'exit 130' INT TERM; \
	uv run python manage.py runserver $(PORT)

superuser: ## Create a Django admin superuser
	uv run python manage.py createsuperuser

tailwind-install: ## Fetch the pinned Tailwind standalone CLI into .tailwind/ (no Node, no npm)
	@if [ -x $(TAILWIND) ]; then exit 0; fi; \
	case "$$(uname -s)-$$(uname -m)" in \
	  Linux-x86_64)  asset=tailwindcss-linux-x64 ;; \
	  Linux-aarch64) asset=tailwindcss-linux-arm64 ;; \
	  Darwin-x86_64) asset=tailwindcss-macos-x64 ;; \
	  Darwin-arm64)  asset=tailwindcss-macos-arm64 ;; \
	  *) echo "no Tailwind standalone build for $$(uname -s)-$$(uname -m)" >&2; exit 1 ;; \
	esac; \
	mkdir -p .tailwind && \
	curl -fsSL -o $(TAILWIND) \
	  "https://github.com/tailwindlabs/tailwindcss/releases/download/v$(TAILWIND_VERSION)/$$asset" && \
	chmod +x $(TAILWIND)
