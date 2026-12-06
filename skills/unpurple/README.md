# Unpurple

**Stop your AI from building the same purple website as everyone else.**

Ask any AI to build a website and it comes back the same: purple gradient, glowing button, rounded cards, three boxes with icons. AI learned from millions of sites that copied the same defaults (Tailwind UI's indigo buttons are one big reason), so it gives you the most common answer, not the best one.

Unpurple is a skill that changes that. Before your AI designs anything, it:

1. Asks for your colours, your font, one website you love, and who the page is for
2. Offers you 3 different design directions to pick from
3. Bans the default AI look (purple gradients, glow, glass cards, the three-card grid)
4. Builds from your brand's design tokens and checks its own work before it finishes

From the video: *AI doesn't pick a style. It picks the average.*

## Install

### Claude Code

Put the `SKILL.md` file in a folder called `unpurple` inside your skills folder:

- For all your projects: `~/.claude/skills/unpurple/SKILL.md`
- For one project only: `.claude/skills/unpurple/SKILL.md` inside that project

Restart Claude Code. The skill loads on its own when you ask for a page, a landing page or any UI.

### Claude app (claude.ai)

Download this folder as a zip and upload it in Settings under Skills (if your plan allows custom skills).

### Cursor, Codex, other agents

Copy the contents of `SKILL.md` into your project's rules file (`AGENTS.md`, `.cursor/rules`, or similar).

## Try it

Same prompt, with and without the skill:

```
Build a landing page for a small coffee subscription called "Third Pour".
```

Without it, you'll probably get purple. With it, you'll get questions first, then three directions, then a page that looks like a coffee brand.

## Made by

Ashok Gadri · Backend and AI, explained simply.
YouTube and Instagram: @ashokgadridev
