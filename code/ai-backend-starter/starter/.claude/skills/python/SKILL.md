---
name: python
description: Python conventions for this project. Use when writing or changing any Python file.
---

- Target Python 3.12. Put type hints on every function.
- Use the project virtual environment in `.venv`. Dependencies live in `requirements.txt`.
- Use `Decimal` for money, never `float`.
- Keep functions small. Raise specific exceptions, never a bare `except`.
