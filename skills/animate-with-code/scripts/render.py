"""Render a clip from stage.html to a 1080x1920 MP4.

Usage:
    python render.py stage.html example          # one clip
    python render.py stage.html all              # every clip in the file
    python render.py stage.html example --fps 60 --hold 0.5 --out renders

Needs: pip install playwright  ->  python -m playwright install chromium
       ffmpeg on your PATH
"""
import argparse
import asyncio
import pathlib
import shutil
import subprocess
import sys
import tempfile

from playwright.async_api import async_playwright

W, H = 1080, 1920


async def render_clip(page, stage_url, name, fps, hold, out_dir):
    await page.goto(stage_url)
    dur = await page.evaluate("(n) => window.setup(n)", name)
    n = int(round(dur * fps))
    extra = int(round(hold * fps))
    with tempfile.TemporaryDirectory() as tmp:
        frames = pathlib.Path(tmp)
        for i in range(n):
            await page.evaluate("([n, t]) => window.frame(n, t)", [name, i / fps])
            await page.screenshot(path=str(frames / f"f{i:05d}.png"))
        last = frames / f"f{n - 1:05d}.png"
        for j in range(extra):  # hold the final frame for a clean cut
            shutil.copy(last, frames / f"f{n + j:05d}.png")
        out = out_dir / f"{name}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(fps), "-i", str(frames / "f%05d.png"),
            "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out),
        ], check=True)
    print(f"{out}  {n + extra} frames  {(n + extra) / fps:.1f}s")


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage")
    ap.add_argument("clip", help="clip name, or 'all'")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--hold", type=float, default=0.5, help="seconds to hold the last frame")
    ap.add_argument("--out", default="renders")
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Install it and make sure it's on your PATH.")
    stage = pathlib.Path(a.stage).resolve()
    if not stage.exists():
        sys.exit(f"{stage} not found")
    out_dir = pathlib.Path(a.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--force-device-scale-factor=1"])
        page = await browser.new_page(viewport={"width": W, "height": H})
        await page.goto(stage.as_uri())
        names = await page.evaluate("window.CLIP_NAMES")
        todo = names if a.clip == "all" else [a.clip]
        for name in todo:
            if name not in names:
                sys.exit(f"No clip called '{name}'. Clips in this file: {', '.join(names)}")
            await render_clip(page, stage.as_uri(), name, a.fps, a.hold, out_dir)
        await browser.close()


asyncio.run(main())
