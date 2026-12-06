# Animate with code

**The animations in my videos aren't drawn. They're code, and AI writes the code.** This is the setup I use.

A video is just pictures, 30 a second. A web page can draw a picture. So the scene is written as an HTML page that knows what to show at any moment `t`, and a small Python script screenshots it 30 times a second and stitches the frames into a 1080x1920 MP4.

You describe the scene in a sentence. Your AI agent writes the clip. Your computer renders it.

## What's inside

```
animate-with-code/
  SKILL.md            instructions for your AI agent
  assets/stage.html   the stage: colours, helpers, an example clip
  scripts/render.py   the renderer (Playwright + ffmpeg)
```

## Setup (once)

```
pip install playwright
python -m playwright install chromium
```

And install [ffmpeg](https://ffmpeg.org/download.html) so `ffmpeg -version` works in your terminal.

Test it:

```
python scripts/render.py assets/stage.html example
```

You'll get `renders/example.mp4`: a request going from a phone to a server and coming back OK.

## Use it with Claude Code

Put this folder at `~/.claude/skills/animate-with-code/` (all projects) or `.claude/skills/animate-with-code/` (one project). Restart Claude Code and ask something like:

> Make a 6-second clip: a password goes into a hashing box and comes out as a long scrambled string.

The agent writes the beats, adds the clip to `stage.html`, renders it, and checks the frames.

Using Cursor, Codex or another agent? Point it at `SKILL.md` or copy it into your rules file.

## Make it yours

All colours and fonts are design tokens at the top of `stage.html`. Change them once and every clip follows.

## Want more?

Bigger tools built on the same idea:
- **Remotion**: videos in React
- **HyperFrames** (HeyGen): videos in plain HTML, built for AI agents
- **Manim**: the Python engine behind 3Blue1Brown
- **Motion Canvas**: animations in TypeScript
- **GSAP**: the JavaScript library that moves things

## Made by

Ashok Gadri · Backend and AI, explained simply.
YouTube and Instagram: @ashokgadridev
