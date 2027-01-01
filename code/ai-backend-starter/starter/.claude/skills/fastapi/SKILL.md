---
name: fastapi
description: FastAPI conventions for this project. Use when adding or changing endpoints, request models or responses.
---

- Put the app in `app/main.py`. Keep request and response models in `app/schemas.py`.
- Validate every input with Pydantic models. Declare a `response_model` on every endpoint.
- Return 201 for a created resource, 404 when it does not exist, 422 for invalid input.
- Use plain `def` endpoints with the synchronous database driver.
- Get the database connection through a dependency so tests can control it.
