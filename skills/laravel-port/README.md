# Laravel Port

**Try your Laravel app in Rust or Go, one feature at a time, and prove it still works.**

On 1 December 2026 Laravel released Laravel Rust (beta). On 2 December, Laravel Go (beta). Same Laravel ideas, new languages underneath.

This skill lets your AI coding agent move one real feature of your existing Laravel PHP app to Rust or Go, safely:

1. Asks which feature, and Rust or Go
2. Checks your setup and creates the new app next to your PHP one
3. Maps everything the feature touches: routes, validation, model, migrations, policies, jobs
4. Records how your PHP app actually responds (happy path, bad input, not allowed, not found)
5. Ports it piece by piece, reading the official docs and building after every step
6. Replays the same requests against the new app and lists every difference

Your PHP app stays untouched. The compiler checks the AI's work, and the recorded responses check the behaviour.

From the video: *We used to pick what's easy to write. Now we pick what's easy to check.*

## Install

### Claude Code

Put `SKILL.md` in a folder called `laravel-port`:

- For all projects: `~/.claude/skills/laravel-port/SKILL.md`
- For one project: `.claude/skills/laravel-port/SKILL.md`

Restart Claude Code, then ask: *"Port the create-post feature of my Laravel app to Laravel Go."*

### Cursor, Codex, other agents

Copy the contents of `SKILL.md` into your rules file (`AGENTS.md`, `.cursor/rules`, or similar).

## You'll need

- An existing Laravel PHP app that runs locally
- The Laravel CLI, Node.js LTS and Git
- Rust 1.99+ or Go 1.27+

Both Laravel Rust and Laravel Go are in beta. Use this to learn and to test, not to ship straight to production.

## Made by

Ashok Gadri · Backend and AI, explained simply.
YouTube and Instagram: @ashokgadridev
