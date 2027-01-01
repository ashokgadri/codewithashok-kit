# Code With Ashok: Kit

Everything from my videos, free to use. Skills, code, templates, cheat sheets: whatever a video shows, the working version lands here.

I make short videos on backend, AI and security: YouTube and Instagram **@ashokgadridev**.

## What's inside

| Name | Type | What it does | Video |
| --- | --- | --- | --- |
| [unpurple](skills/unpurple) | AI skill | Stops your AI from building the same purple website as everyone else. Asks for your brand first, bans the default AI look. | Why does every AI website look the same? |
| [laravel-port](skills/laravel-port) | AI skill | Moves one feature of your Laravel PHP app to Laravel Rust or Laravel Go, and checks it still behaves the same. | Laravel is now Rust and Go |
| [animate-with-code](skills/animate-with-code) | AI skill + code | Describe a scene, get a 1080x1920 MP4. HTML + Playwright + ffmpeg, the setup behind my own animations. | This animation was made with code |
| [astar-on-your-city](code/astar-on-your-city) | Code | Dijkstra vs A* on the real roads of any city. Prints how many junctions each one checks. | Same route home, six times fewer junctions |
| [the-last-spark](code/the-last-spark) | Blender + Python | [Get the prompt](code/the-last-spark/PROMPT.txt) and animate two matchsticks passing a flame in a 12.6-second loop. | 2026 Gives Its Last Spark to 2027 |
| [hashmap-one-step](code/hashmap-one-step) | Code | A tiny hash map you can read (boxes, collisions, growing) and a list vs set race over 1,000,000 numbers. | What happens inside users["riya"] |
| [ai-backend-starter](code/ai-backend-starter) | AI skills + code | A working FastAPI and PostgreSQL orders API with tests, plus the four skills, two agents and prompts to build it yourself with Claude Code. | AI Backend Roadmap 2027: Build a Backend With AI in 5 Steps |

Each folder has its own README with what you need and how to use it.

## Install an AI skill

### Claude Code

Copy the skill's folder into your skills folder:

- For all projects: `~/.claude/skills/<skill-name>/`
- For one project: `.claude/skills/<skill-name>/`

Restart Claude Code. Skills load on their own when your request matches.

### Cursor, Codex, other agents

Open the skill's `SKILL.md` and copy it into your rules file (`AGENTS.md`, `.cursor/rules`, or similar).

## Found a problem?

Open an issue with what you asked, what happened, and your agent and OS. I fix these.

## License

MIT. Use them, change them, share them.
