---
name: laravel-port
description: Use when someone wants to move a feature from a Laravel PHP app to Laravel Rust or Laravel Go. Ports one feature at a time, reads the official docs instead of guessing the API, and checks the new version against the real behaviour of the PHP app.
---

# Laravel Port

Laravel now comes in three languages: PHP, Rust (beta since 1 Dec 2026) and Go (beta since 2 Dec 2026). The ideas are the same (routes, validation, models, migrations, queues), but the code is not. This skill helps you try one real feature of an existing Laravel PHP app in Rust or Go, and prove it behaves the same.

The PHP app is the source of truth. The new app has to match it, not the other way round.

## Rules

- **One feature at a time.** One endpoint or one small flow (for example "create a post", "list orders"). Never "port the whole app".
- **Leave the PHP app untouched and running.** You only read it, and send requests to it.
- **Don't guess the API.** Laravel Rust and Laravel Go are new and in beta. Before writing any piece, read the matching page in the official docs (https://laravel.com/rust/docs or https://laravel.com/go/docs). If the new app contains agent skills or an AGENTS.md / CLAUDE.md, read those first and follow them. If the docs don't cover something, say so instead of inventing it.
- **Let the compiler talk.** After every piece, build. Fix the error properly. Never silence it with casts, `unwrap()` everywhere, `interface{}` / `any`, or by deleting the check.
- **Never commit `.env`.** Copy keys and database settings by hand, locally.

## Step 1: Ask before starting

Ask in one message:

1. Rust or Go? (If unsure: Go compiles much faster and is simpler to read; Rust checks more at compile time, including database column names in Laravel Rust.)
2. Which feature? Name the route or the screen.
3. Where is the PHP app, and how is it run locally (Herd, Sail, `php artisan serve`)?
4. Which database does it use?

## Step 2: Check the setup

- Laravel CLI installed (`laravel --version` should print "Laravel CLI"). If not: `curl -fsSL https://laravel.com/install.sh | sh` (macOS/Linux) or `powershell -ExecutionPolicy Bypass -c "irm https://laravel.com/install.ps1 | iex"` (Windows), then open a new terminal.
- Rust 1.99+ (`rustc --version`) or Go 1.27+ (`go version`), plus Node.js LTS and Git.
- Create the new app next to the PHP one, not inside it:
  - `laravel new <name>-rust --rust` or `laravel new <name>-go --go`
- Start it with `laravel dev` and open http://127.0.0.1:8000/up to confirm it runs.

## Step 3: Map the PHP feature

Read the PHP app and write a short map of everything the feature touches:

- Routes (`php artisan route:list --path=<path>`), with method, URL and middleware
- Controller method(s)
- Validation rules (FormRequest or `$request->validate`)
- Model: table, fillable, casts, relationships
- Migrations for those tables
- Policies or gates
- Jobs, events, mail it triggers

Show the map to the person before porting.

## Step 4: Record how the PHP app behaves

With the PHP app running, send real requests and save each one as a fixture (request + status code + response body):

- the happy path
- invalid input (each validation rule failing at least once)
- not logged in / not allowed, if the route is protected
- not found, if the route takes an ID

Save them in `port-fixtures/<feature>/` in the new app. These are the test the port must pass.

## Step 5: Port in this order

Do one piece, build, fix, then the next:

1. Migration (same table name, same columns, same types)
2. Model and relationships
3. Validation (same rules, same field names)
4. Route and handler
5. Auth / policy checks
6. Jobs, events, mail

For each piece, read its docs page first, then write the idiomatic Rust or Go version. Don't translate PHP line by line.

## Step 6: Replay and compare

Run every fixture against the new app and compare:

- Status code must match
- JSON keys and value types must match
- Validation errors must fail on the same fields

List every difference. Fix the ones that are bugs. For the ones that are deliberate (for example a different error message format), write them down.

## Step 7: Report

Finish with a short report:

- What was ported, and which fixtures pass
- Every difference from the PHP app, and whether it's fixed or deliberate
- Anything the beta doesn't support yet
- What you'd port next

Never call the result production-ready. Both frameworks are in beta.
