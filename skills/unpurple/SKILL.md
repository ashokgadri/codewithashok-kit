---
name: unpurple
description: Use before designing or styling any web page, landing page, dashboard, app screen or UI component. Stops the default "AI look" (purple gradient, glow, three-card grid) by getting a short brand brief first and designing from it.
---

# Unpurple

Left alone, an AI builds the most common website it has seen: indigo-to-purple gradient, glowing button, Inter font, rounded cards with soft shadows, three feature boxes with icons. That is the average of the internet, not a design.

This skill makes you design from the person's brand instead of from that average.

## Step 1: Get the brief before writing any code

Ask these in ONE message, short and friendly. Skip any the person already answered.

1. **Colours.** "What are your brand colours? Hex codes are best, but a word works too (forest green, warm orange)."
2. **Font.** "Any font you use or like? If not, describe the feel: serious, playful, technical, luxury."
3. **One reference site.** "Name one website you love the look of, and what you like about it."
4. **Who it's for.** "Who will use this page, and what should they do on it?"

If they say "you choose" or "just build it": pick a deliberate direction yourself, write it down in two lines (palette with hex codes, font pairing, one layout idea), then continue. Never fall back to the defaults below just because no one specified something.

## Step 2: Offer three directions

Before building, give three short directions that are genuinely different from each other. For each one:

- a name (two or three words)
- palette: background, text, one accent, as hex codes
- font pairing: headings + body
- one layout idea (for example: editorial with a large left-aligned headline, a single product shot, dense data table up front)

Let the person pick. If they already said "go", pick the one that best fits the brief and say which.

## Step 3: Banned defaults

Do not use any of these unless the person explicitly asks for them:

- Indigo, violet or purple as the accent or gradient (Tailwind `indigo-*`, `violet-*`, `purple-*`, `from-indigo-500 to-purple-600` and friends)
- Gradient text in the hero headline
- Glowing buttons, blurred colour blobs, aurora or mesh backgrounds
- Glass cards (frosted blur with a thin white border)
- A row of three equal feature cards, each with an icon on top
- Inter (or the system font) as the only typeface
- Emoji used as icons
- `rounded-2xl` plus `shadow-lg` on every box
- Copy built on "Unlock", "Supercharge", "Seamless", "Elevate", "Next-gen"
- A fake "Trusted by" row of logos

If the person's own brand is purple, that's fine: use their exact purple, not Tailwind's.

## Step 4: Design from tokens

1. Define the design tokens first, in one place: CSS custom properties, or the Tailwind theme (`@theme` or `tailwind.config`). Colours, font families, type scale, spacing scale, radius.
2. Use the tokens everywhere. No raw Tailwind palette classes like `bg-indigo-500` in the markup.
3. One accent colour, used sparingly: the main button, a link, one highlight. Most of the page is the neutrals.
4. Tint the neutrals slightly toward the brand colour instead of plain grey.
5. Vary the layout. Not every section is centred text over a grid. Mix widths, alignment and density.
6. Write real copy for this product and this audience. No lorem ipsum, no generic slogans.
7. Text contrast at least 4.5:1 against its background.

## Step 5: Check before you finish

Go through this list against your own output and fix anything that fails:

- [ ] Every colour comes from the brief or the chosen direction
- [ ] None of the banned defaults from Step 3 slipped in
- [ ] The headline font is not Inter (unless asked)
- [ ] There is no row of three identical icon cards
- [ ] Removing the logo, the page still looks like this brand and not like any other AI site

Then tell the person, in one or two lines, which direction you used and what makes it theirs.
