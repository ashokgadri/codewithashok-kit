"""Mix recorded effects to Blender cues. Run from the V3 directory."""
import json
import numpy as np
from scipy.signal import butter,sosfilt
from samples import get,sp,write
R=48000
N=round(12.6*R)
m=np.zeros((N,2))
events=json.load(open('match-events.json'))
c={e['k']:e['t'] for e in events}
src={k:get(k) for k in (1330,1329,2590,2945,404,1269,534,3141)}
def lay(k,at,start,d,peak,p=0,attack=.004,release=.05,hp=85):
    x=src[k][round(start*R):round((start+d)*R)]
    x=sosfilt(butter(2,hp,fs=R,btype='highpass',output='sos'),x)
    t=np.arange(len(x))/R
    x*=np.minimum(1,t/attack)*np.minimum(1,(len(x)/R-t)/release)
    x*=peak/max(abs(x))
    m[(round(at*R)+np.arange(len(x)))%N]+=x[:,None]*np.sqrt([1-p,1+p])
# Continuous crackle through the loop point.
a,b,h=c['ignite'],c['out'],c['crumble']
lay(1330,-.94,1.1,b+.96,.32,-.2,.56,.83)
lay(1329,a,2.1,7.89,.16,.22,.38,1.26)
steps=[.23,.77,2.50,3.69,4.28,5.30,6.49,7.14,8.56]
for i,e in enumerate(j for j in events if j['k']=='tap'):
    t=e['t']
    old=e['who']=='old'
    pan=e['x']*.15
    level=(.155 if old else .089)*min(1,(3.7-abs(e['x']))/.99)*e['hard']**.5
    if min(abs(t-f['t']) for f in events if f['k']=='tap' and f['who']!=e['who'])<.07 and not old: level*=.38
    lay(1269,t-.062,steps[i%9]-.062,.233,level,pan,.018,.085,145)
    lay(534,t-.042,[.16,.78,1.38,2.04,2.58,3.26][i%6],.218,level*.45,pan,.01,.09,115)
lay(2590,a-.12,0,.39,.44,.08)
lay(2590,a+.01,.39,2.12,.38,.18,.06,.76)
lay(2590,b-.05,.81,.57,.050,-.25,.055,.39)
# Separate low knee impact and shorter second contact.
knee=c['knee']
lay(534,knee-.05,2.58,.245,.16,-.23,.006,.105)
lay(1269,knee+.09,3.65,.174,.075,-.19)
lay(534,h-.067,4.37,.32,.28,-.2,.014,.14)
lay(2945,h-.04,0,.39,.41,-.19)
lay(3141,h+.025,0,.72,.12,-.23)
lay(404,h+.02,.01,1.22,.39,-.26,.055,.29)
# Leave space between the last debris and the first turning foot.
t=np.arange(N)/R
m*=np.interp(t,[0,h+.42,h+1.04,9.01,9.27,12.6],[1,1,.08,.08,1,1])[:,None]
m=.615*np.tanh(m*6.8)
# Start 24 frames into the walk, exactly 1,600 samples per video frame.
m=np.roll(m,-24*1600,axis=0)
write('v3.wav',R,np.round(m*32767).astype('int16'))
