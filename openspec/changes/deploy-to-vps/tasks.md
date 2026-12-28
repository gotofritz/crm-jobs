## 1. The files

- [ ] 1.1 Add `gunicorn` to the dependencies
- [ ] 1.2 `deploy/crm-jobs.service`: two workers on `127.0.0.1:8000`, user `crm`, `EnvironmentFile`, `Restart=on-failure`
- [ ] 1.3 `deploy/Caddyfile` with a placeholder hash
- [ ] 1.4 `deploy/crm-jobs-backup.service` and its daily timer, with the deletion after 14 days and the copy to another machine
- [ ] 1.5 Check them in CI with `systemd-analyze verify` and `caddy validate`, and test that the hash is a placeholder

## 2. The server, by hand

- [ ] 2.1 Users `crm` and `deploy`, folders and their owners, `/etc/crm-jobs/env`
- [ ] 2.2 Python 3.14 through `uv`, the firewall, Caddy and the real hash
- [ ] 2.3 The DNS record, then the first start of Caddy
- [ ] 2.4 Write each step down in `docs/server.md` as it is done

## 3. Deployment

- [ ] 3.1 Decide which user runs the migrations (see the open questions in `design.md`)
- [ ] 3.2 `.github/workflows/deploy.yml`, after `CI` succeeds on `main`, and its secrets
- [ ] 3.3 Merge a small change and see it on the server, with the data unchanged

## 4. Backups

- [ ] 4.1 Turn the timer on, and see a copy arrive on the other machine
- [ ] 4.2 Restore one by hand, open the board on it, and note the date in `docs/server.md`

## 5. Documents

- [ ] 5.1 Update `AGENTS.md`, `README.md` and `docs/design.md`
