# The Last Spark • @ashokgadridev

[PROMPT.txt](PROMPT.txt) is a consolidated creative brief from multiple iterations. The included Blender scene scripts are the actual V3 source. The assembly script also supports silent output. Start with match.py for animation and kit.py for rendering. Blender builds the scene in memory and resets the scene when it runs, so use a separate background process.

## Quick test on Windows

Open PowerShell in the folder containing `match.py`. Use Blender 5.3 with NVIDIA OptiX.

    $blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
    & $blender -b --python-exit-code 1 -P match.py -- still test 50 8 3.65

Open test/003.65.png to inspect the handoff before the timeline offset and year labels.

## Render the loop

Install Python and a recent FFmpeg with drawtext and libx264. Put a bold TrueType font you can use in this folder as label.ttf. For example, copy a local font for your own render.

    Copy-Item C:\Windows\Fonts\arialbd.ttf .\label.ttf
    & $blender -b --python-exit-code 1 -P match.py -- video frames 100 10 0 378
    python finish.py frames

The MP4 is match-v3-preview.mp4. With no v3.wav the movie is silent. Use a fresh frame directory when you change the scene because Blender skips existing images. The final edit moves the first 24 frames to the end. Subtract 0.8 seconds from the event sheet times and wrap at 12.6 seconds to get playback times.

## Optional sound

Supply your own 12.6-second v3.wav in final playback order. Alternatively, see [SOUNDS.txt](SOUNDS.txt) for the Mixkit sources. Obtain the matching clips under the applicable license and save them in recordings using numeric filenames such as 1330.mp3. The mix uses time offsets within those specific recordings. Check the cuts if using different versions.

    python -m pip install numpy scipy
    python match_natural.py
    python finish.py frames

No stock recordings, fonts, or other creators' videos are bundled. Font choice, denoising and render settings may change the final appearance.
