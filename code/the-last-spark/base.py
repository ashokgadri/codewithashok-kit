# Shared plumbing only (time, camera, brows, sparks). Each reel has its own world, movement and length.
exec(open(os.path.join(HERE_,'kit.py')).read()); exec(open(os.path.join(HERE_,'cast.py')).read())
W0=2*math.pi/DUR; PY=.1; dn=V((0,0,-1)); EV=[]
story=lambda tv: (tv+S0)%DUR
def ev(k,s,**a): EV.append(dict(k=k,t=round((s-S0)%DUR,3),**a))
def pz(t,rate,s): f=lambda w: round(w*rate/W0)*W0; return (math.sin(t*f(7.3)+s)+.6*math.sin(t*f(13.7)+s*2.1)+.4*math.sin(t*f(23.1)+s*3.7))/2
hit=lambda s,t0,w=.07: math.exp(-((s-t0)/w)**2)
def frame(p,yaw,lean,roll=0): return M.Translation(p)@R(yaw,'Z')@R(lean,'Y')@R(roll,'X')
objs=lambda nm: [o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name==nm]
ARE=[o.data for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='AREA']; LL,LR=ARE[:2],ARE[2:4]
for o in ASH: o[0].hide_render=True
for o in bpy.data.objects:
    if o.name.startswith('rk'): o.hide_render=True
def room(l,r): objs('gd')[0].data.materials[0]=l; objs('gl')[0].data.materials[0]=r
def light(ls,es,cs):
    for l,e,c in zip(ls,es,cs): l.energy=e; l.color=c
def cam(zc,d,h=2.35,x=0): CAM.location=(x,-d,h); CAM.rotation_euler=(V((0,0,zc))-CAM.location).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=d-.3
def pulse(s,t0,a=1): wS.default_value=5+6*a*hit(s,t0+.03,.12); sS.default_value=.4+.35*a*hit(s,t0+.03,.12)
def planks(name,a,b,n=1.1,rough=.5): # boards running toward the camera, with grain and dark gaps
    m=mat(name,a,rough); nt=m.node_tree; N=nt.nodes; L=nt.links.new; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,.7,.7); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; no.inputs['Detail'].default_value=8; no.inputs['Distortion'].default_value=.8; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.32; e[0].color=(*b,1); e[1].position=.68; e[1].color=(*a,1); L(no.outputs[0],r.inputs[0]); sx=N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0]); f=N.new('ShaderNodeMath'); f.operation='PINGPONG'; f.inputs[1].default_value=n/2; L(sx.outputs[0],f.inputs[0]); g=N.new('ShaderNodeMapRange'); g.inputs[1].default_value=.006; g.inputs[2].default_value=.022; L(f.outputs[0],g.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*[q*.12 for q in b],1); L(g.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[7]); L(mx.outputs[2],N['Principled BSDF'].inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.03; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],N['Principled BSDF'].inputs['Normal']); return m
class Steps: # planted feet, each with its own timing
    def __init__(s,c,yaw,hy): s.hy=hy; s.f=[[(side(c,yaw,y,hy),yaw),[]] for y in(-1,1)]
    def to(s,i,t0,t1,x,y,yaw,lift,z=0): s.f[i][1].append((t0,t1,side((x,y),yaw,(-1,1)[i],s.hy)+V((0,0,z)),yaw,lift))
    def at(s,t):
        out=[]
        for (p,y),mv in s.f:
            p=V(p); h=0
            for t0,t1,q,yq,lf in mv:
                if t>=t1: p,y=V(q),yq
                elif t>t0: k=ss(t0,t1,t); p,y=p.lerp(V(q),k),lerp(y,yq,k); h=lf*math.sin(math.pi*(t-t0)/(t1-t0)); break
                else: break
            out.append((p+V((0,0,h)),y))
        return out,(out[0][0]+out[1][0])/2
spm,spS=emis('spark',(.75,.88,1),0); SPK=[tube([(0,0,0),(0,0,1)],.007,spm,5) for _ in range(9)]; spl=bpy.data.lights.new('sp','POINT'); spl.color=(.7,.85,1); spl.shadow_soft_size=.03; SPL=link(bpy.data.objects.new('sp',spl))
for o in SPK: o.hide_render=True
def spk(tv,con,z,reach=1):
    rn=random.Random(int(tv*30)); spS.default_value=30*z; SPL.location=con+V((0,-.1,0)); spl.energy=70*z
    for o in SPK:
        o.hide_render=z<.08
        if z>=.08: a=con+V((rn.uniform(-.03,.03),-.03,rn.uniform(-.03,.03))); r_=reach*rn.uniform(.08,.34)*(.4+z); th=rn.uniform(0,6.28); between(o,a,a+V((math.cos(th)*r_,rn.uniform(-.1,.02),math.sin(th)*r_)),1)
def main(seek):
    json.dump(sorted(EV,key=lambda e:e['t']),open(f'{HERE_}/{K}-events.json','w')); n=round(DUR*FPS); go=lambda tv: seek(story(tv),tv)
    if A[0]=='video' and len(A)>5:
        st=int(A[6]) if len(A)>6 else 1
        for i in range(int(A[4]),min(int(A[5]),n),st):
            p=f'{A[1]}/{i:04d}.png'
            if not os.path.exists(p): go(i/FPS); bpy.context.view_layer.update(); S.render.filepath=p; bpy.ops.render.render(write_still=True)
    else: run(go,DUR)
