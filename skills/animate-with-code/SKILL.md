---
name: animate-with-code
description: Use when someone wants an animated clip, explainer animation, motion graphic or B-roll made with code. Writes the scene as HTML driven by a time value, then renders it frame by frame to a 1080x1920 MP4 with Playwright and ffmpeg.
---

# Animate with code

A video is just pictures, 30 of them a second. A web page can draw a picture. So: draw the page at time t, take a screenshot, move t forward, repeat, and stitch the screenshots into an MP4.

This skill does exactly that. You describe the scene; you write it as a clip in `stage.html`; `render.py` turns it into a vertical 1080x1920 MP4 ready for Shorts, Reels or as B-roll under a talking head.

## Files

- `assets/stage.html`: the stage. Design tokens at the top, timing helpers, one example clip, and the contract the renderer calls. Copy it into the user's project and add clips to it.
- `scripts/render.py`: the renderer. `python render.py stage.html <clip>` or `all`.

## Step 1: Check the setup (first time only)

- Python 3.9+
- `pip install playwright` then `python -m playwright install chromium`
- ffmpeg on the PATH (`ffmpeg -version`)

If something is missing, give the exact install command for their OS and stop until it works. Render the built-in `example` clip once to prove the setup.

## Step 2: Turn the description into beats

Before writing code, write the clip as a short beat list with times, and show it:

```
0.0-0.5  phone box fades in
0.4-0.9  server box fades in
1.2-2.6  request "GET /orders" travels down
2.9-4.2  "200 OK" travels back up, turns green
4.2-5.0  hold
```

Rules for good clips:

- **One change per beat.** Never animate two new things at the same moment.
- **Colour means something.** Pick 2 or 3 meanings (for example: amber = in progress, green = ok, red = wrong) and never use a colour without its meaning.
- **Big and few.** Text at least 34px on a 1080-wide frame, at most a handful of elements on screen.
- **No captions or titles inside the clip** if it will sit under someone speaking. The editor adds text.
- Leave the last state on screen; the renderer holds the final frame for 0.5s by default.

## Step 3: Write the clip

Add a clip object to `stage.html` above the `CLIPS` line, then list it in `CLIPS`:

```js
const myclip={
  dur: 5.0,                 // seconds
  build(){ F.innerHTML=`...`; },   // create every element once
  render(t){ ... }          // set styles from t, every frame
};
const CLIPS={example, myclip};
```

The one rule that matters: **everything on screen must be a function of `t`.**

- Use the helpers: `seg(t,a,b)` gives 0 before a, 0..1 between, 1 after b. Wrap it in `ease()` or `easeOut()`. Move things with `lerp(from,to,p)`.
- Never use CSS transitions, CSS animations, `setTimeout`, `requestAnimationFrame`, `Date.now()` or `Math.random()`. The renderer jumps straight to each `t`, so anything that runs on its own clock will come out wrong or flicker.
- Need randomness? Use a fixed seeded list written in the code.
- Take colours and fonts from the `:root` tokens. To restyle every clip, change the tokens, not the clips.
- Images and fonts must be local files next to `stage.html` so the render works offline.

## Step 4: Render and check

```
python scripts/render.py stage.html myclip --out renders
```

Then check it before calling it done:

1. Pull 3 frames (start, middle, end), for example `ffmpeg -ss 2 -i renders/myclip.mp4 -frames:v 1 check.png`, and look at them.
2. Nothing cut off at the edges, text readable at phone size, final frame is the end state.
3. Report the file path, length and frame count.

Options: `--fps 60` for smoother motion, `--hold 0` for no end hold, `all` to render every clip in the file.
