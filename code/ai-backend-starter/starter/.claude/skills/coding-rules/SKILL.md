---
name: coding-rules
description: Team rules for every code change in this project. Use before planning, writing or reviewing code.
---

- Plan first. Build only what the approved plan says.
- Change one feature at a time and keep the diff small.
- Test against the real PostgreSQL database, not SQLite or mocks.
- Never weaken or skip a test to make it pass.
- No secrets in code. Do not commit; a person does that.
