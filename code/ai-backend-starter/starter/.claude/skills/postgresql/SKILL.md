---
name: postgresql
description: PostgreSQL conventions for this project. Use when changing the schema or writing any query.
---

- Use `psycopg` 3 with plain SQL. Read the connection string from `DATABASE_URL`.
- Keep the schema in `db/schema.sql`. It must be safe to run twice.
- Pass values as query parameters. Never build SQL with string formatting.
- Enforce rules in the database too: `NOT NULL`, `CHECK` and foreign keys.
- Store money as `NUMERIC(10, 2)` and time as `TIMESTAMPTZ`.
- Write related rows in one transaction.
