# Django

Shared, and managed by frip: don't edit this file here.

- Use what Django has before adding a package: the ORM, forms, constraints, management commands.
- Views stay thin: parse, call, choose a template. Rules go in modules that know nothing about HTTP or templates.
- Models know nothing about how anything looks.
- Never edit a migration that was applied in production; add one.

### HTMX

- `request.htmx` chooses between partial and page.
- Handwritten JavaScript is one file.

### APIs

- A few JSON endpoints are plain Django views.
- Suggest Django REST Framework, and ask before adding it, when another client, such as a mobile app, needs most of the data, or when endpoints start to repeat serialising, validation, permissions or paging.

### Data

- Start on SQLite, and write for a move to PostgreSQL: the database comes from the environment, and queries go through the ORM.
- Keep what works on one database only, such as raw SQL, a pragma or a backup command, in one place that says so.
- When a write depends on what was read, do both in one `atomic()`, with `select_for_update()` on the rows. SQLite ignores the lock; PostgreSQL needs it.
- On SQLite: WAL, `synchronous=NORMAL` and `transaction_mode=IMMEDIATE`.
- Any other store, such as MongoDB or Neo4j, sits behind a module of its own. Views, forms and templates don't know which store answers.

### Tests

- `pytest-django`; functions, never `django.test.TestCase`.
