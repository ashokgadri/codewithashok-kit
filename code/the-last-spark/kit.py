# Shared split-screen set, materials, limbs, flame and smoke. Each character file runs this first.
import bpy, math, sys, os, random, json
import numpy as np
from mathutils import Vector as V, Matrix as M
HERE=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:]; A[1]=os.path.abspath(A[1])
FPS=30; random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def link(o): S.collection.objects.link(o); return o
def ss(a,b,t): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def keys(t,ks):
    if t<=ks[0][0]: return ks[0][1]
    for (a,va),(b,vb) in zip(ks,ks[1:]):
        if t<b: return lerp(va,vb,ss(a,b,t))
    return ks[-1][1]
def ring(t,t0,amp,f=3,k=4): return 0 if t<t0 else amp*math.sin(2*math.pi*f*(t-t0))*math.exp(-k*(t-t0))
def nz(t,s): return (math.sin(t*7.3+s)+.6*math.sin(t*13.7+s*2.1)+.4*math.sin(t*23.1+s*3.7))/2
# ---------- materials
def mat(name,c,rough=.5,metal=0,coat=0,em=None,es=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return m
def worn(name,paint,rust,scale=3.2,lo=.47,hi=.56,metal=.3,bs=.5):
    m=mat(name,paint,.6,metal); nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=10; n.inputs['Roughness'].default_value=.68; L(tc.outputs['Object'],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=lo; e[0].color=(*paint,1); e[1].position=hi; e[1].color=(*rust,1); x=e.new((lo+hi)/2); x.color=tuple(v*.25 for v in rust)+(1,); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bs; bp.inputs['Distance'].default_value=.04; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=lo; mr.inputs[2].default_value=hi; mr.inputs[3].default_value=.42; mr.inputs[4].default_value=.95; L(n.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs['Roughness']); return m
def emis(name,c,s):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0]); return m,e.inputs[1]
AMB=(1,.42,.06)
OLD=dict(body=worn('ob',(.10,.15,.155),(.24,.075,.025)),trim=worn('ot',(.20,.10,.03),(.13,.04,.015),5),joint=worn('oj',(.03,.03,.03),(.10,.035,.015),6),screen=mat('os',(.004,.004,.005),.22,0,.6))
NEW=dict(body=mat('nb',(.82,.82,.80),.22,0,.7),trim=mat('nt',(.95,.27,.03),.3,0,.6),joint=mat('nj',(.05,.052,.06),.45),screen=mat('ns',(.004,.004,.006),.05,0,1.))
def bump(nt,b,scale,strength,detail=6,coord='Object'):
    N=nt.nodes; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=.05
    nt.links.new(tc.outputs[coord],n.inputs['Vector']); nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return n
# ---------- mesh helpers
def obj(me,m,name='o'): me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return link(bpy.data.objects.new(name,me))
def bake(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def rbox(sx,sy,sz,bev,m,seg=6):
    x,y,z=sx/2,sy/2,sz/2; me=bpy.data.meshes.new('b'); me.from_pydata([(a,b,c) for a in(-x,x) for b in(-y,y) for c in(-z,z)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=obj(me,m)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='NONE'; bpy.context.view_layer.update(); return bake(o)
def lathe(P,m,seg=32):
    v=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z) for r,z in P for i in range(seg)]; f=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(P)-1) for i in range(seg)]
    me=bpy.data.meshes.new('l'); me.from_pydata(v,[],f); return obj(me,m)
def ball(r,m,n=14): return lathe([(max(1e-4,r*math.sin(math.pi*i/n)),-r*math.cos(math.pi*i/n)) for i in range(n+1)],m)
def torus(R,r,m,n=12): return lathe([(R+r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n+1)],m,40)
def capsule(r,h,m,n=6): return lathe([(max(1e-4,r*math.cos(a)),-h/2+r*math.sin(a)) for a in [(-math.pi/2)+i*math.pi/2/n for i in range(n+1)]]+[(max(1e-4,r*math.cos(a)),h/2+r*math.sin(a)) for a in [i*math.pi/2/n for i in range(n+1)]],m,24)
def tube(P,r,m,seg=8):
    v=[];P=[V(p) for p in P]
    for j,p in enumerate(P):
        q=(P[min(j+1,len(P)-1)]-P[max(j-1,0)]).normalized().to_track_quat('Z','Y')
        v+=[tuple(p+q@V((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),0))) for i in range(seg)]
    f=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(P)-1) for i in range(seg)]+[tuple(range(seg))[::-1],tuple(range(len(v)-seg,len(v)))]
    me=bpy.data.meshes.new('t'); me.from_pydata(v,[],f); return obj(me,m)
T=lambda x,y,z: M.Translation((x,y,z))
R=lambda d,ax: M.Rotation(math.radians(d),4,ax)
def between(o,a,b,L0): # cylinder built along z from 0 to L0
    d=b-a; o.matrix_world=M.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((1,1,max(.01,d.length/L0),1))
def ik(a,b,l1,l2,pole):
    d=b-a; D=d.length; u=d.normalized()
    if D>=(l1+l2)*.999: return a+d*(l1/(l1+l2))          # the arm telescopes when it runs out of reach
    x=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-x*x)); p=pole-u*pole.dot(u); return a+u*x+p.normalized()*h
UA=FA=.6; TH=SH=.5; HIP=1.06
def flame_mat():
    m=bpy.data.materials.new('flame'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); L=nt.links.new
    uv=N.new('ShaderNodeUVMap'); sx=N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0],sx.inputs[0])
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; L(lw.outputs['Facing'],inv.inputs[1])
    cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(1,.16,.002,1); e[1].position=.9; e[1].color=(1,.72,.2,1); x=e.new(.45); x.color=(1,.33,.02,1); L(inv.outputs[0],cr.inputs[0])
    h=N.new('ShaderNodeValToRGB'); e=h.color_ramp.elements; e[0].position=0; e[0].color=(.05,.12,.6,1); e[1].position=.24; e[1].color=(1,1,1,1); L(sx.outputs[1],h.inputs[0])
    mul=N.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1; L(cr.outputs[0],mul.inputs[6]); L(h.outputs[0],mul.inputs[7])
    em=N.new('ShaderNodeEmission'); sr=N.new('ShaderNodeMapRange'); sr.inputs[1].default_value=.1; sr.inputs[2].default_value=.95; sr.inputs[3].default_value=1.1; sr.inputs[4].default_value=7.5; L(inv.outputs[0],sr.inputs[0]); L(sr.outputs[0],em.inputs[1]); L(mul.outputs[2],em.inputs[0])
    al=N.new('ShaderNodeValToRGB'); e=al.color_ramp.elements; e[0].position=.03; e[0].color=(0,0,0,1); e[1].position=.8; e[1].color=(1,1,1,1); L(inv.outputs[0],al.inputs[0])
    ah=N.new('ShaderNodeValToRGB'); e=ah.color_ramp.elements; e[0].position=0; e[0].color=(.25,.25,.25,1); e[1].position=.3; e[1].color=(1,1,1,1); L(sx.outputs[1],ah.inputs[0])
    am=N.new('ShaderNodeMath'); am.operation='MULTIPLY'; L(al.outputs[0],am.inputs[0]); L(ah.outputs[0],am.inputs[1])
    tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L(am.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0]); return m
M_flame=flame_mat()
def smoke_mat():
    m=bpy.data.materials.new('smoke'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); L=nt.links.new
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; L(lw.outputs['Facing'],inv.inputs[1])
    p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=2.2; L(inv.outputs[0],p.inputs[0])
    at=N.new('ShaderNodeUVMap'); sx=N.new('ShaderNodeSeparateXYZ'); L(at.outputs[0],sx.inputs[0]); am=N.new('ShaderNodeMath'); am.operation='MULTIPLY'; L(p.outputs[0],am.inputs[0]); L(sx.outputs[1],am.inputs[1])
    em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(.62,.66,.78,1); em.inputs[1].default_value=.9; tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L(am.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0]); return m
M_smoke=smoke_mat()
class Flame:
    def __init__(s,light=True,n=43,seg=24):
        s.n,s.seg=n,seg; f=[];uv=[]
        for j in range(n):
            for i in range(seg):
                f.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i)); uv+=[(0,j/n),(0,j/n),(0,(j+1)/n),(0,(j+1)/n)]
        me=bpy.data.meshes.new('fl'); me.from_pydata([(0,0,0)]*((n+1)*seg),[],f); me.materials.append(M_flame); me.uv_layers.new().data.foreach_set('uv',np.array(uv).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(f))
        s.o=link(bpy.data.objects.new('fl',me)); s.o.visible_diffuse=False; s.o.visible_shadow=False
        l=bpy.data.lights.new('l','POINT'); l.color=(1,.5,.17); l.shadow_soft_size=.09; s.l=link(bpy.data.objects.new('l',l))
    def set(s,p,h,w,bend,t,seed,power):
        s.o.hide_render=s.l.hide_render=h<.02
        if h<.02: return
        u=np.linspace(0,1,s.n+1); r=w*2.05*np.power(u+.012,.55)*np.power(1-u,.95); a=np.arange(s.seg)*2*np.pi/s.seg
        r*=1+.083*np.sin(10*u-15*t+seed)+.052*np.sin(20*u-21*t+seed)
        cx=h*.023*np.sin(13*u-t*17+seed)*u**1.5+bend*u**1.7+h*.05*np.sin(u*5-t*11+seed)*u**1.3; cy=h*.03*np.sin(u*4-t*9+seed*2)*u
        co=np.stack([(cx[:,None]+r[:,None]*(1+.045*np.sin(3*a[None,:]+8*u[:,None]-t*9))*np.cos(a)),(cy[:,None]+r[:,None]*np.sin(a)),np.repeat((u*h-.06*min(1,h))[:,None],s.seg,1)],-1)
        s.o.data.vertices.foreach_set('co',co.astype('f').ravel()); s.o.data.update(); s.o.location=p
        s.l.location=V(p)+V((bend*.4,-.05,h*.5)); s.l.data.energy=power
class Smoke:
    def __init__(s,n=90,seg=12):
        s.n,s.seg=n,seg; f=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(n) for i in range(seg)]
        me=bpy.data.meshes.new('sm'); me.from_pydata([(0,0,0)]*((n+1)*seg),[],f); me.materials.append(M_smoke); me.uv_layers.new(); me.polygons.foreach_set('use_smooth',[True]*len(f)); s.o=link(bpy.data.objects.new('sm',me)); s.o.visible_shadow=False; s.o.visible_diffuse=False
    def set(s,p,t,t0,t1,seed,gain=1):
        s.o.hide_render=t<=t0+.03
        if t<=t0+.03: return
        a0=max(0,t-t1); a1=t-t0; age=np.linspace(a0,a1,s.n+1); born=t-age
        z=1.59*age; amp=.16*np.minimum(age,2.2)**1.5; cx=amp*np.sin(born*4.1+seed-age*2.7)+.06*age*np.sin(born*5.3+seed*2)-.135*age; cy=amp*.8*np.cos(born*2.7+seed)
        # Each ring keeps the emitter position at its own birth time.
        stamps=sorted(history)
        trail=np.asarray([list(history[f]) for f in stamps])
        if not stamps:
            s.o.hide_render=True
            return
        for _ in range(6): trail[1:-1]=.25*trail[:-2]+.5*trail[1:-1]+.25*trail[2:]
        cx+=np.interp(born*30,stamps,trail[:,0])
        cy+=np.interp(born*30,stamps,trail[:,1])
        z+=np.interp(born*30,stamps,trail[:,2])-.018
        r=.012+.038*age**1.1; al=np.clip(age/.12,0,1)*np.exp(-age*.8)*np.clip((a1-age)/.25,0,1)*.63*gain
        if t>t1: al*=np.clip((age-a0)/.5,0,1)
        th=np.arange(s.seg)*2*np.pi/s.seg
        co=np.stack([cx[:,None]+r[:,None]*np.cos(th),cy[:,None]+r[:,None]*np.sin(th),np.repeat(z[:,None],s.seg,1)],-1); s.o.data.vertices.foreach_set('co',co.astype('f').ravel())
        uv=np.zeros((s.n*s.seg*4,2),'f'); uv[:,1]=np.repeat(np.stack([al[:-1],al[:-1],al[1:],al[1:]],1),s.seg,0).ravel(); s.o.data.uv_layers[0].data.foreach_set('uv',uv.ravel()); s.o.data.update(); s.o.location=p
# ---------- set: two rooms and a wall of light between them
def quad(vs,m): me=bpy.data.meshes.new('q'); me.from_pydata(vs,[],[(0,1,2,3)]); return obj(me,m)
def cyc(x0,x1,m):
    P=[(-9,0),(3.5,0)]+[(3.5+3*math.sin(a),3-3*math.cos(a)) for a in [math.pi/2*i/16 for i in range(1,17)]]+[(6.5,16)]; me=bpy.data.meshes.new('cy'); me.from_pydata([(x,y,z) for y,z in P for x in(x0,x1)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)]); return obj(me,m)
gd=worn('gd',(.030,.031,.036),(.075,.068,.066),1.1,.35,.7,0,.6); cyc(-9,0,gd); gl=mat('gl',(.52,.53,.55),.24); cyc(0,9,gl)
# the wall is a wedge that narrows toward the lens, so it looks equally wide all the way down; it lights the rooms softly but looks bright
wm=bpy.data.materials.new('wall'); wm.use_nodes=True; _n=wm.node_tree; _n.nodes.clear(); _e=_n.nodes.new('ShaderNodeEmission'); _e.inputs[0].default_value=(1,.97,.93,1); _l=_n.nodes.new('ShaderNodeLightPath'); _m=_n.nodes.new('ShaderNodeMix'); _n.links.new(_l.outputs['Is Camera Ray'],_m.inputs[0]); _n.links.new(_m.outputs[0],_e.inputs[1]); _o=_n.nodes.new('ShaderNodeOutputMaterial'); _n.links.new(_e.outputs[0],_o.inputs[0]); sS,wS=_m.inputs[2],_m.inputs[3]
_h=lambda y: .030*(y+13.4)/13.4
_p=[(sx*_h(y),y,z) for y in(-7.4,6.5) for sx in(-1,1) for z in(-.01,15)]; _me=bpy.data.meshes.new('w'); _me.from_pydata(_p,[],[(0,2,3,1),(0,1,5,4),(2,6,7,3)]); obj(_me,wm)
def area(loc,to,sx,sy,e,c):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.visible_camera=False; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return l
area((-3.2,3.2,7),(-1.1,0,1.4),2,3,190,(.5,.65,1)); area((-3.4,-4.4,4.6),(-1.1,0,1.5),1.6,2.4,75,(.62,.75,1))
area((2.6,-1.5,8),(1.2,.5,0),5,5,430,(1,.97,.93)); area((4.2,-4.4,3.6),(1.1,0,1.6),2,3,110,(1,.95,.9));
# rubble on the 2026 side, a few flakes that crossed over
rb=worn('rb',(.02,.02,.022),(.08,.03,.015),4); shapes=[]
for i in range(6):
    me=bpy.data.meshes.new('r'); n=8; pts=[]; fs=[]
    for a in range(5):
        for b in range(n): r=math.sin(math.pi*(a+.5)/5)*random.uniform(.65,1.15); pts.append((r*math.cos(2*math.pi*b/n),r*math.sin(2*math.pi*b/n),-.6*math.cos(math.pi*(a+.5)/5)))
    for a in range(4):
        for b in range(n): fs.append((a*n+b,a*n+(b+1)%n,(a+1)*n+(b+1)%n,(a+1)*n+b))
    fs+=[tuple(range(n))[::-1],tuple(range(4*n,5*n))]; me.from_pydata(pts,[],fs); me.materials.append(rb); shapes.append(me)
nut=lathe([(.6,0),(1,0),(1,.5),(.6,.5),(.6,0)],OLD['trim'],6); nut.hide_render=True
for i in range(150):
    x=-abs(random.gauss(0,1.5))-.12 if i<136 else random.uniform(.1,.8); y=random.uniform(-4.5,3.2); s_=random.uniform(.02,.09)*(1.7 if random.random()<.12 and abs(y)>1 else 1)*(1 if x<0 else .45)
    o=link(bpy.data.objects.new('rk',nut.data if i%11==0 else random.choice(shapes))); o.location=(x,y,s_*.35); o.scale=(s_,)*3; o.rotation_euler=[random.uniform(-.5,.5),random.uniform(-.5,.5),random.uniform(0,6)]
ashm=mat('ash',(.35,.35,.36),.9); am=ball(.011,ashm,5); am.hide_render=True; ASH=[]
for i in range(80): o=link(bpy.data.objects.new('as',am.data)); ASH.append((o,random.uniform(-2.4,-.08),random.uniform(-4,3),random.uniform(0,7),random.uniform(.12,.4),random.uniform(0,9)))
cd=bpy.data.cameras.new('c'); CAM=link(bpy.data.objects.new('c',cd)); S.camera=CAM; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=64; cd.dof.use_dof=True; cd.dof.aperture_fstop=.39
def foot(t,start,moves,lift=.13):
    p,y=V(start[0]),start[1]; z=0
    for t0,t1,q,yq in moves:
        if t>=t1: p,y=V(q),yq
        elif t>t0: k=ss(t0,t1,t); p,y=p.lerp(V(q),k),lerp(y,yq,k); z=lift*math.sin(math.pi*(t-t0)/(t1-t0)); break
        else: break
    return p+V((0,0,z)),y
def side(c,yaw,y,d=.24): return V((c[0],c[1],0))+(R(yaw,'Z')@V((0,y*d,0)))
def fwd(yaw): return R(yaw,'Z')@V((1,0,0))
def rest(F,y,fx=.1,z=-1.02): return F@V((fx,y*.68,.8+z))
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='OPTIX'; P.get_devices()
for d in P.devices: d.use=d.type=='OPTIX'
cy=S.cycles; cy.device='GPU'; cy.samples=int(A[3]); cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPTIX'; cy.max_bounces=4; cy.transparent_max_bounces=12; cy.volume_bounces=0; cy.volume_step_rate=2; cy.volume_max_steps=40; cy.sample_clamp_indirect=3; cy.use_light_tree=True; cy.caustics_reflective=cy.caustics_refractive=False
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,int(A[2]); S.render.use_persistent_data=True; S.render.image_settings.file_format='PNG'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.2
S.world=bpy.data.worlds.new('w'); os.makedirs(A[1],exist_ok=True)
def run(seek,dur):
    if A[0]=='still': todo=[(float(t),f'{A[1]}/{float(t):06.2f}.png') for t in A[4:]]
    else: todo=[(i/FPS,f'{A[1]}/{i:04d}.png') for i in range(round(dur*FPS))]
    for t,p in todo:
        if A[0]=='video' and os.path.exists(p): continue
        seek(t); bpy.context.view_layer.update(); S.render.filepath=p; bpy.ops.render.render(write_still=True)
def camera(t,dur,z0=1.95,d0=14.4,d1=13.6):
    d=lerp(d0,d1,ss(0,dur,t)); CAM.location=(0,-d,2.35); CAM.rotation_euler=(V((0,0,z0))-CAM.location).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=d-.3
