"""Assemble V3 from the numbered Cycles frames and retimed Mixkit soundtrack."""
from pathlib import Path
import subprocess as sp
import sys
import os
os.chdir(Path(__file__).resolve().parent)
frames=Path(sys.argv[1] if len(sys.argv)>1 else 'frames')
count=int(sys.argv[2]) if len(sys.argv)>2 else 378
assert all((frames/f'{i:04d}.png').is_file() for i in range(count))
out='match-v3-preview.mp4' if count==378 else 'color-test.mp4'
cut=24
label='fontfile=label.ttf:fontsize=71:y=235'
fx=f"""[0:v]trim=end_frame={count-cut},setpts=PTS-STARTPTS[last];
[1:v]trim=end_frame={cut},setpts=PTS-STARTPTS[first];
[last][first]concat=n=2:v=1:a=0,fps=30,format=gbrp,split=3[original][near][far];
[near]curves=all='0/0 0.81/0 1/1',scale=540:960,gblur=sigma=7,scale=1080:1920,colorchannelmixer=rr=1:gg=.74:bb=.47[halo];
[far]curves=all='0/0 0.84/0 1/1',scale=270:480,gblur=sigma=18,scale=1080:1920,colorchannelmixer=rr=.9:gg=.52:bb=.23[glow];
[original][halo]blend=all_mode=screen:all_opacity=.53[bloom];
[bloom][glow]blend=all_mode=screen:all_opacity=.61,
drawtext={label}:text=2026:fontcolor=white:x=270-text_w/2:alpha='1-0.57*clip((mod(t+0.8,12.6)-6.25)/0.65,0,1)+0.57*clip((mod(t+0.8,12.6)-11.55)/0.5,0,1)',
drawtext={label}:text=2027:fontcolor=0x161e26:x=810-text_w/2:alpha='0.58+0.42*clip((mod(t+0.8,12.6)-3.65)/0.25,0,1)-0.42*clip((mod(t+0.8,12.6)-11.55)/0.5,0,1)',
scale=out_color_matrix=bt709,format=yuv420p[v]"""
Path('v3.filter').write_text(fx)
sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','30','-start_number',str(cut),'-i',str(frames/'%04d.png'),
    '-framerate','30','-i',str(frames/'%04d.png'),*(['-i','v3.wav'] if Path('v3.wav').exists() else ['-f','lavfi','-i','anullsrc=r=48000:cl=stereo']),
    '-/filter_complex','v3.filter','-map','[v]','-map','2:a','-t',str(count/30),'-c:v','libx264','-preset','fast',
    '-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k',
    '-ar','48000','-movflags','+faststart',out],check=True)
