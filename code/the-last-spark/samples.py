import subprocess as sp, numpy as np
from scipy.io.wavfile import write
def get(k):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f'recordings/{k}.mp3','-ac','1','-ar','48000','-f','f32le','-']),np.float32)
