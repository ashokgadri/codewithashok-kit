# 2026 burns down like a real match: the glowing line travels down the stick, the wood behind it shrinks, twists and goes black.
import os; HERE_=os.path.dirname(os.path.abspath(__file__)); K='match'; os.environ['KIND']=K; DUR=12.6; S0=1.1
exec(open(os.path.join(HERE_,'base.py')).read())
LEN=2.07; HZ=1.42
def burnmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N['Principled BSDF']
    def math_(op,a,b_=None,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,q in enumerate((a,b_,c)):
            if q is None: continue
            if isinstance(q,(int,float)): n.inputs[i].default_value=q
            else: L(q,n.inputs[i])
        return n.outputs[0]
    uv=N.new('ShaderNodeUVMap'); sx=N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0],sx.inputs[0]); z=math_('MULTIPLY',sx.outputs[1],LEN); cb=N.new('ShaderNodeCombineXYZ'); ang=math_('MULTIPLY',sx.outputs[0],6.2832); L(math_('MULTIPLY',math_('COSINE',ang),.16),cb.inputs[0]); L(math_('MULTIPLY',math_('SINE',ang),.16),cb.inputs[1]); L(z,cb.inputs[2])
    def noise(sc,det,scale=(1,1,1)): mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; L(cb.outputs[0],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; L(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    F=N.new('ShaderNodeValue'); E=N.new('ShaderNodeValue'); d=math_('ADD',math_('SUBTRACT',z,F.outputs[0]),math_('MULTIPLY',math_('SUBTRACT',noise(6,5),.5),.30))    # height above the burning line, ragged
    def ramp(fac,pts):
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[0].color=pts[0][0],(*pts[0][1],1); e[1].position,e[1].color=pts[-1][0],(*pts[-1][1],1)
        for p,c in pts[1:-1]: x=e.new(p); x.color=(*c,1)
        L(fac,r.inputs[0]); return r.outputs[0]
    def mix(f,a,b_): x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L(f,x.inputs[0]); L(a,x.inputs[6]); L(b_,x.inputs[7]); return x.outputs[2]
    wood_=ramp(noise(2.4,7,(14,14,1.1)),[(.35,(.52,.29,.11)),(.62,(.82,.59,.33))]); red=ramp(noise(30,3),[(.3,(.23,.004,.002)),(.7,(.66,.031,.009))]); hd=math_('GREATER_THAN',math_('ADD',z,math_('MULTIPLY',noise(9,3),.06)),HZ+.05); fresh=mix(hd,wood_,red)
    scorch=math_('MULTIPLY_ADD',d,3.2,.72); f1=ramp(scorch,[(0,(0,0,0)),(.35,(.25,)*3),(.72,(1,1,1))])     # browns ahead of the line
    brown=ramp(scorch,[(.1,(.30,.13,.04)),(.45,(.10,.035,.01)),(.74,(.013,.011,.01))]); vor=N.new('ShaderNodeTexVoronoi'); vor.feature='DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value=10
    L(cb.outputs[0],vor.inputs['Vector'])
    edge=ramp(vor.outputs[0],[(0,(.002,)*3),(.058,(.045,)*3),(.24,(.095,.089,.081))])
    ash=ramp(noise(9,6,(2,2,1.1)),[(.38,(.005,.004,.003)),(.535,(.019,.016,.014)),(.66,(.21,.20,.19))])
    char=mix(noise(26,5),ash,edge)
    L(mix(f1,fresh,char),b.inputs['Base Color'])
    ck=noise(17,6,(1,1,2.2)); glow=ramp(math_('MULTIPLY_ADD',d,2.2,.3),[(.24,(0,0,0)),(.31,(1,1,1)),(.38,(.30,)*3),(.70,(.055,)*3),(1,(.009,)*3)]); veins=ramp(ck,[(.40,(1,1,1)),(.48,(.025,)*3)]); col=ramp(glow,[(0,(1,.05,.0)),(1,(1,.27,.03))]); L(col,b.inputs['Emission Color']); L(math_('MULTIPLY',math_('MULTIPLY',glow,veins),E.outputs[0]),b.inputs['Emission Strength'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.095; L(mix(f1,noise(103,3),mix(ck,edge,ash)),bp.inputs['Height']); L(math_('MULTIPLY_ADD',f1,.61,.23),bp.inputs['Strength']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.62; return m,F.outputs[0],E.outputs[0]
class Burner: # one mesh from hip to tip, re-shaped every frame from the height of the burning line
    n,seg=154,52
    def __init__(s):
        s.m,s.F,s.E=burnmat('burn'); n,g=s.n,s.seg; s.z=np.linspace(0,LEN,n+1); a=np.arange(g+1)*2*np.pi/g; sq=.109/np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)))**.86
        hp=np.array([(1.36,.118),(1.42,.125),(1.47,.185),(1.55,.225),(1.68,.262),(1.76,.268),(1.88,.238),(1.97,.17),(2.03,.095),(2.07,.003)]); hr=np.interp(s.z,hp[:,0],hp[:,1]);
        for _ in range(3): hr[70:-2]=(hr[69:-3]+2*hr[70:-2]+hr[71:-1])/4
        k=np.clip((s.z-1.33)/.06,0,1)[:,None]; s.r=(1-k)*sq[None]+k*hr[:,None]*np.ones(g+1)[None]; s.r*=1-.39*k; s.r[0]*=.9
        s.grit=.045*np.sin(11*a[None]+s.z[:,None]*75)*np.cos(9*a[None]-s.z[:,None]*42)+.048*np.sin(8*a[None]+s.z[:,None]*48)
        s.r*=1+s.grit*k*.36; s.a=a; f=[(j*(g+1)+i,j*(g+1)+i+1,(j+1)*(g+1)+i+1,(j+1)*(g+1)+i) for j in range(n) for i in range(g)]
        me=bpy.data.meshes.new('bn'); me.from_pydata([(0,0,0)]*((n+1)*(g+1)),[],f); uv=[c for j in range(n) for i in range(g) for c in((i/g,j/n),((i+1)/g,j/n),((i+1)/g,(j+1)/n),(i/g,(j+1)/n))]; me.uv_layers.new().data.foreach_set('uv',np.array(uv,'f').ravel()); s.o=obj(me,s.m)
        s.lump=1+.16*np.sin(s.z*9+1)[:,None]+.10*np.sin(s.z*21)[:,None]+.12*np.sin(3*a[None]+s.z[:,None]*7)+.07*np.sin(5*a[None]-s.z[:,None]*17)
    def shape(s,zf,bend,emb,Fm):
        z=s.z; u=np.clip((z-zf)/.30,0,1); u=u*u*(3-2*u); t=np.clip((z-zf)/max(.3,LEN-zf),0,1); th=np.radians(bend)*t**1.1+u*.20*np.sin(z*5.2+.6); ph=u*.20*np.cos(z*4.3); ds=(LEN/s.n)*(1-.095*u)
        T3=np.stack([np.sin(th),np.sin(ph)*np.cos(th),np.cos(th)*np.cos(ph)],1); P=np.concatenate([[[0,0,0]],np.cumsum(T3[:-1]*ds[:-1,None],0)]); X=np.stack([np.cos(th),0*th,-np.sin(th)],1); Y=np.cross(T3,X); tw=u*.9*np.clip(z-zf,0,2)
        w=lerp(1,np.where(z>1.38,.81,.74),u)[:,None]*(1+(s.lump-1)*u[:,None]); r=s.r*w*(1+u[:,None]*s.grit*2.55); A_=s.a[None]+tw[:,None]; co=P[:,None]+X[:,None]*(r*np.cos(A_))[...,None]+Y[:,None]*(r*np.sin(A_))[...,None]
        s.o.data.vertices.foreach_set('co',co.astype('f').ravel()); s.o.data.update(); s.o.matrix_world=Fm; s.F.default_value=zf; s.E.default_value=emb; s.P,s.X,s.Y,s.T3,s.Fm=P,X,Y,T3,Fm
        i=int(round(1.70/LEN*s.n)); hf=M.Identity(4);
        for c,v in enumerate((X[i],Y[i],T3[i])): hf.col[c]=(*v,0)
        hf.col[3]=(*P[i],1); s.H=Fm@hf@M.Diagonal((lerp(1,.72,u[i]),)*3+(1,))
    def at(s,z): i=int(np.clip(round(z/LEN*s.n),0,s.n)); return s.Fm@V(s.P[i])
def limbmat(name): # limbs char with a single dial
    m=wood(); m.name=name; nt=m.node_tree; b=nt.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[7].default_value=(.010,.009,.009,1); nt.links.new(src,mx.inputs[6]); nt.links.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Emission Color'].default_value=(1,.12,.01,1); return m,mx.inputs[0],b.inputs['Emission Strength']
class Fig:
    def arms(s,yaw,hands,zf): # shoulders sit on the burnt, bent stick, so the arms sink with it
        b=s.b; i=int(1.0/LEN*b.n); fw=R(yaw,'Z')@V((1,0,0)); k=1-.42*ss(.95,.65,zf) if False else 1-.42*(1-ss(.65,.98,zf)); AR=SPEC['arm']
        for l,(hp,hd,op) in zip(s.c.limb,hands):
            y=l['y']; sh=b.Fm@V(b.P[i]+b.Y[i]*y*.124*k); dr=b.Fm@V(b.P[i])-s.F@V((0,0,1.0)); old=V(hp); hp=old+dr*.85; hp.z=max(.12,hp.z); d=hp-old; hd=V(hd).normalized(); wr=hp-hd*.05; el=ik(sh,wr,AR,AR,V((0,0,-1))-fw*.5+R(yaw,'Z')@V((0,y*.4,0)))
            for o,(a,e) in zip(l['seg'][:2],((sh,el),(el,wr))): between(o,a,e,AR)
            l['jt'][0].matrix_world=M.Translation(sh); l['jt'][1].matrix_world=M.Translation(el)
            for o in [l['palm']]+l['fg']: o.matrix_world=M.Translation(d)@o.matrix_world
    def __init__(s,nm):
        s.c=Char(False); s.b=Burner(); s.lm,s.ch,s.le=limbmat(nm)
        for o,_ in s.c.p: o.hide_render=True
        for l in s.c.limb:
            for o in l['seg']+l['jt']+[l['palm'],l['ft']]+l['fg']: o.data=o.data.copy(); o.data.materials[0]=s.lm
        for o,_ in s.c.eyes: o.hide_render=True
        wm_=mat('ew',(.46,.39,.29),.25); s.e=[]; bm_=mat('brw',(.03,.016,.01),.7)
        for q in(-1,1): s.e.append((ball(.036,wm_),ball(.031,bead),ball(.006,emis('hl2',(1,1,1),4)[0],6),rbox(.014,.064,.011,.004,bm_,3),q))
    def pose(s,pel,yaw,lean,roll,feet,hands,zf,bend,emb,blink=1,sad=0,look=(0,0),char=0,sq=0,show=True):
        Fm=frame(pel,yaw,lean,roll); s.F=Fm; s.c.pose(pel,yaw,lean,roll,feet,hands,blink,sq); s.b.shape(zf,bend,emb,Fm@M.Diagonal((1-sq*.4,1-sq*.4,1+sq,1))); s.ch.default_value=char; s.le.default_value=0; s.arms(yaw,hands,zf)
        for o,_ in s.c.eyes: o.hide_render=True
        for w,p,h,br,q in s.e:
            c=s.b.H@T(.133,.058*q,.032); w.matrix_world=c@M.Diagonal((.5,1,max(.06,min(1.12,blink)),1)); p.matrix_world=c@T(.013,look[0]*.011,look[1]*.011)@M.Diagonal((.4,1,max(.06,blink),1)); h.matrix_world=c@T(.025,look[0]*.011-.006,look[1]*.011+.009); h.hide_render=blink<.5 or not show; br.matrix_world=c@T(-.002,0,.047+.008*(blink-1))@R(-q*sad,'X')
        for o in [s.b.o]+[x for e_ in s.e for x in(e_[0],e_[1],e_[3])]+[x for l in s.c.limb for x in l['seg']+l['jt']+[l['palm'],l['ft']]+l['fg']]: o.hide_render=not show
def wrapflame(): # clear at the bottom so the black stick shows inside, blue foot, bright tongue
    m=M_flame.copy(); N=m.node_tree.nodes
    for n in N:
        if n.type=='VALTORGB' and abs(n.color_ramp.elements[0].color[0]-.25)<.01: e=n.color_ramp.elements; e[0].color=(.10,)*3+(1,); e[1].position=.62; x=e.new(.28); x.color=(.14,)*3+(1,)
    return m
WF=wrapflame()
for n in WF.node_tree.nodes:
    if n.type=='MAP_RANGE' and abs(n.inputs[4].default_value-7.5)<.01: n.inputs[3].default_value=.18; n.inputs[4].default_value=7.7
    if n.type=='VALTORGB' and abs(n.color_ramp.elements[-1].color[1]-.72)<.01: e=n.color_ramp.elements; e[0].color=(1,.10,.0,1); e[1].color=(1,.19,.004,1); e[2].color=(1,.66,.18,1)
class Fire: # a main tongue and two smaller ones that lick round it
    def __init__(s):
        s.f=[Flame() for _ in range(3)]
        for q in s.f: q.o.data.materials[0]=WF
    def set(s,p,h,w,bend,tv,power,seed=0):
        a=round(9/W0)*W0; s.f[0].set(p,h*(1+.10*pz(tv,1,seed)),w,bend+.05*pz(tv,.8,seed+2),tv*round(11*DUR/(2*math.pi))*2*math.pi/DUR/11,seed,power)
        for i,q in enumerate(s.f[1:]): k=(tv*(1.7+.6*i)*1.0*round(DUR)/DUR+i*.5)%1; q.set(p+V((.10*w/.2*math.sin(seed+i*2.6+a*tv*.2),-.05,.02+h*.35*k)),h*(.62-.42*k)*min(1,k*5)*min(1,(1-k)*4),w*.46*min(1,k*5,(1-k)*5),bend*.55*min(1,k*5,(1-k)*5),tv,seed+i*2.1,0)
# ---------- the two table tops
room(worn('slate',(.235,.237,.24),(.231,.23,.23),.7,.01,.99,0,.022),mat('ivory',(.64,.59,.51),.36))
light(LL,(184,58),((1,.79,.59),(.68,.77,1))); light(LR,(345,92),((1,.94,.86),(.78,.87,1)))
for ob in bpy.data.objects:
    if ob.name.startswith("rk") and ob.location.x<-.09:
        ob.hide_render=False; ob.scale*=.56 if ob.location.y>-2 else .83
soot=mat('soot',(.012,.011,.011),.95); bump(soot.node_tree,soot.node_tree.nodes['Principled BSDF'],9,1.); gash=mat('gash',(.16,.155,.15),.95); bump(gash.node_tree,gash.node_tree.nodes['Principled BSDF'],14,.8)
rn=random.Random(3); XO,XN=-.92,.84
for i in range(120): a=rn.uniform(0,6.28); q=abs(rn.gauss(0,.26)); o=ball(rn.uniform(.012,.05),rn.choice((soot,soot,gash)),5); o.location=(XO+q*math.cos(a)*1.25,PY-.02+q*math.sin(a),.012+.09*math.exp(-(q/.2)**2)*rn.random()); o.scale=(1.3,1,.5); o.rotation_euler=(rn.random(),rn.random(),rn.random()*6)
# ---------- story
OLDM,NEWM=Fig('lo'),Fig('ln'); FO,FN=Fire(),Fire(); SM=[Smoke() for _ in range(3)]
LIT,OUT,BRK=4.75,7.35,8.36; YO,YN=-58,226
wo=Steps((-2.85,PY),YO,.12)
for i,(f,t,x,y,l) in enumerate(((0,.42,-2.35,.02,.10),(1,.80,-2.25,.10,.07),(0,1.34,-1.72,-.10,.16),(1,1.58,-1.66,.20,.05),(0,2.30,-1.30,.16,.12),(1,2.52,-1.16,.02,.08),(0,2.74,-1.02,.10,.05),(1,3.35,XO,PY,.09),(0,3.62,XO,PY,.04))): wo.to(f,t-(.20 if i in(3,5,6) else .30),t,x,y,YO,l); ev('tap',t,who='old',x=x,hard=1.2 if i in(2,4) else .8)
wn=Steps((3.0,PY),188,.12)
for i in range(6): t=.75+i*.36; x=lerp(3.0,XN,(i+1)/6); wn.to(i%2,t-.30,t,x,PY,194,.11); ev('tap',t,who='new',x=x,hard=.7)
for f,t,x,y,yw,l in((0,2.95,XN,PY,YN,.05),(1,3.17,XN,PY,YN,.04),(1,10.42,XN,PY,300,.08),(0,10.64,XN,PY,345,.08)): wn.to(f,t-.24,t,x,y,yw,l); ev('tap',t,who='new',x=x,hard=.7)
for i in range(6): t=10.95+i*.30; x=lerp(XN,3.3,(i+1)/6); wn.to((i+1)%2,t-.26,t,x,PY,352,.13); ev('tap',t,who='new',x=x,hard=.7)
ev('ignite',LIT); ev('out',OUT); ev('crumble',BRK); [ev('bit',BRK+.10+.045*i) for i in range(12)]; [ev('crack',t) for t in(1.0,2.05,3.0,3.9,5.3,5.75,6.2,6.55,6.9,7.15)]
ev('knee',7.92)
exec(open(os.path.join(HERE_,'atmosphere.py')).read())
for l in OLDM.c.limb:
    for o in l['seg']+l['jt']+[l['palm'],l['ft']]+l['fg']:
        o.data.materials[0]=carbon
        for v in o.data.vertices:
            v.co.x*=rn.uniform(.72,1.41); v.co.y*=rn.uniform(.81,1.32)

bridge=Fire()
wall=objs("wall")[0]
rim=area((-1.65,1.7,4.12),(-.78,.1,1.6),.55,1.4,105,(1,.72,.49))
cinder=emis("cinder",(1,.19,.018),4)[0]
dust=[]
for i in range(100):
    r=rn.uniform(.005,.038)
    ob=ball(r,cinder if i%9==0 else (gash if i%4==0 else soot),5)
    dust.append((ob,r,rn.random(),rn.uniform(-1.35,.64),rn.uniform(-1.2,.9),rn.uniform(.3,1.9)))
def contact(fig,p,yaw,lean,roll,zf,bend,x,weight):
    if weight:
        fig.b.shape(zf,bend,0,frame(p,yaw,lean,roll))
        p+=weight*(V((x,-.26,2.24))-fig.b.at(1.74))
    return p

def seek(s,tv):
    f,c=wo.at(s); st=[.42,.80,1.34,1.58,2.30,2.52,2.74,3.35]; wob=math.sin(s*5.1)*7*(1-ss(3.4,3.9,s))+sum(7*(-1)**i*hit(s,t+.12,.16) for i,t in enumerate(st)); dip=sum(.087*hit(s,t+.07,.105) for t in st); trem=(.6*math.sin(s*43) if 4.1<s<LIT else 0)
    # The flame consumes the last intact fibres at the crown.
    zf=keys(s,[(0,-.18),(4.7,-.19),(OUT,-.35),(99,-.35)])
    trem=hit(s,7.32,.43)*math.sin(48*s)
    touch=ss(3.8,4.6,s)*(1-ss(4.81,5.29,s))
    fold=ss(7.45,7.93,s)
    fall=min(1,max(0,(s-7.9)/.46))**1.9
    bounce=hit(s,8.423,.049)
    bend=keys(s,[(0,29),(3.48,41),(4.65,24),(5.45,39),(7.38,49),(7.94,38),(8.36,12),(99,12)])+2*pz(tv,.4,1)*(1-fold)
    ln=keys(s,[(0,10),(1.47,22),(2.1,11),(2.57,24),(3.3,10),(4.62,21),(5.45,13),(7.4,19),(7.93,28),(99,28)])+trem*2.4+fall*55-3*bounce
    oy=lerp(YO,-34,touch)-9*fold+17*fall
    sink=ss(11.09,11.7,s)
    pel=V((c.x-.21*fold-.23*fall,c.y-.22*fold-.30*fall,.805-dip-.035*trem-.385*fold-.31*fall+.042*bounce-.53*sink))
    pel=contact(OLDM,pel,oy,ln,wob*.6,zf,bend,-.14,touch)
    Fo=frame(pel,oy,ln,wob*.6)
    fl=1 if s<2.8 else 0; sw=math.sin(s*6); sx,sy,sz=SPEC['sh']; hands=[]
    for y in (-1,1):
        p=Fo@V((.29+.09*sw*y,y*.26,.23+.09*sw*y))
        if y==1:p=p.lerp(V((-.075,-.60,1.82)),ss(3.15,3.91,s)*(1-ss(5.14,6.02,s)))
        p=p.lerp(V((-.54+.27*y,-1.78+.17*y,.128-.53*sink)),ss(7.55,8.35,s))
        hands.append((p,dn.lerp(V((.28,0,1)),ss(3.15,3.91,s)*(1-ss(5.14,6.02,s))) if y==1 else dn,15))
    bl=.67*(1-hit(s,2.1,.09))*(1-ss(6.7,7.45,s))
    show=.001<s<11.72
    emb=(2.6+1.8*touch)*(1-ss(OUT,BRK+.83,s))*(1+.28*pz(tv,1.3,2))
    OLDM.pose(pel,oy,ln,wob*.6,f,hands,zf,bend,emb,bl,24,(.55,.16 if s<5 else -.7),1,0,show)
    # Each knee reaches the floor separately, with the shins trailing.
    for i,l in enumerate(OLDM.c.limb):
        k=ss(7.5+.13*i,7.92+.13*i,s)
        if not k: continue
        hip=l['jt'][3].matrix_world.translation
        knee=l['jt'][2].matrix_world.translation.lerp(V((-1.15+.23*i,-.39-.09*i,.046+.12*i*fall-.53*sink)),k)
        ankle=V(f[i][0])+V((0,0,.07-.53*sink))
        l['jt'][2].matrix_world=M.Translation(knee)
        between(l['seg'][2],hip,knee,SPEC['leg']); between(l['seg'][3],knee,ankle,SPEC['leg'])
        l['ft'].matrix_world=M.Translation((0,0,-.53*sink))@l['ft'].matrix_world
    if show and s<OUT:
        a=OLDM.b.at(1.83)
        h=(.61+.105*pz(tv,.87,1)+.16*touch)*(1-ss(5.81,OUT,s))**.59
        FO.set(a-V((0,0,.058)),h,.139*min(1,h*3),.078+.23*touch,tv,84*h*(1+.21*pz(tv,1.9,1)),1.)
    else: FO.set(V((0,0,0)),0,.1,0,tv,0)
    atmosphere(s,tv,OLDM.b.at(1.97),sink)
    for ob,r,seed,vx,vy,up in dust:
        age=s-BRK-.13*seed
        ob.hide_render=age<0 or s>11.73
        if ob.hide_render: continue
        z0=.04+.17*seed
        land=(up+math.sqrt(up**2+19.62*z0))/9.81
        dt=max(0,age-land)
        z=max(0,z0+up*age-4.905*age**2)+.076*abs(math.sin(dt*19))*math.exp(-8*dt)
        travel=min(age,land)+.09*(1-math.exp(-dt*6))
        ob.location=(-.59+vx*travel,-1.64+vy*travel,r*.6+z)
        fade=1-ss(11.16,11.7,s)
        if ob.data.materials[0]==cinder: fade*=1-ss(.32,1.31,age)
        ob.scale=(fade,fade*.73,fade*.59)
    # 2027
    nf,nc=wn.at(s); out=s>10.8; inn=.4<s<2.55; bob=.035*abs(math.sin(math.pi*(s-10.95)/.30))*out+.055*abs(math.sin(math.pi*(s-.75)/.36))*inn; j=hit(s,LIT+.15,.10); yw=keys(s,[(0,190),(2.6,196),(3.2,YN),(7.03,YN),(7.8,250),(8.56,219),(9.96,214),(10.42,232),(10.84,346),(99,352)])
    nl=keys(s,[(0,5),(2.4,5),(2.75,-3),(3.3,3),(4.1,3),(4.6,23),(LIT,23),(LIT+.29,-6),(5.3,2),(6.4,13),(6.9,13),(7.55,4),(8.49,14),(9.63,11),(10.41,3),(10.86,6),(99,6)])+ring(s,3.74,3,3,5); np_=V((nc.x,nc.y,SPEC['hip']-.03+bob+.10*j)); yw=lerp(yw,215,touch); np_=contact(NEWM,np_,yw,nl,0,2.5,0,.165,ss(3.83,4.57,s)*(1-ss(4.78,4.97,s))); G=frame(np_,yw,nl); swg=.22*math.sin(math.pi*(s-10.95)/.30)*out+.17*math.sin(math.pi*(s-.75)/.36)*inn
    hn=[]
    for y in(-1,1): p=G@V((.05+swg*y,y*.225,.32+.10*j)); hn.append((p,dn,20))
    hc=ss(6.0,6.4,s)*(1-ss(9.96,10.65,s)); hn[1]=(hn[1][0].lerp(G@V((.22,.02,.86)),hc),dn.lerp(V((-1,0,.3)),hc),20)      # hand on heart
    reach=ss(3.38,4.14,s)*(1-ss(5.22,6.12,s))
    hn[0]=(hn[0][0].lerp(V((.075,-.57,1.75)),reach),dn.lerp(V((-.35,0,1)),reach),14)
    e=keys(s,[(0,1),(3.1,1),(3.35,1.12),(99,1)])*(1-hit(s,2.7,.05))*(1-hit(s,3.95,.05))*(1-hit(s,LIT+.03,.07))*(1-hit(s,6.65,.08)); vis=.3<s<12.5; sn=ss(5.4,6.0,s)*(1-ss(10.32,10.74,s))
    zn=keys(s,[(0,2.5),(LIT,2.5),(LIT+.25,2.02),(5.6,1.96),(7.5,1.93),(12.5,1.86),(99,1.5)]); NEWM.pose(np_,yw,nl,0,nf,hn,zn,keys(s,[(LIT,0),(12.6,4),(99,4)]),1.7 if s>LIT else 0,e*(1+.15*j),10+18*sn,(.55 if s<10.5 else 0,-.88*sn+.3*(LIT-.8<s<LIT)),0,.07*j,vis)
    e=0 if s<LIT-.03 or not vis else keys(s,[(LIT-.03,.15),(LIT+.10,1.34),(LIT+.45,.95),(LIT+.9,.82),(99,.79)])
    FN.set(NEWM.b.at(min(zn,1.83))-V((0,0,.11)),e,.164+.035*min(1.4,e),.02-.12*ss(10.6,11,s),tv,88*e*(1-ss(11.8,12.4,s))*(1+.19*pz(tv,1.65,2)),4.)
    # Pull the divider behind their faces while the flame crosses.
    for v in wall.data.vertices:
        y=lerp(-7.4,.65,touch) if v.index<4 else 6.5
        v.co.y=y
        v.co.x=(-1 if v.index%4<2 else 1)*.015*(y+13.4)/13.4*(1-.78*touch)
    wall.data.update()

    transfer=ss(4.47,4.72,s)*(1-ss(4.8,4.95,s))
    if transfer>0:
        origin=OLDM.b.at(1.86).lerp(NEWM.b.at(1.91),ss(4.45,4.84,s))
        bridge.set(origin+V((0,-.08,.03)),.38*transfer,.105*transfer,.15*transfer,tv,38*transfer,6)
    else:
        bridge.set(V((0,0,0)),0,0,0,tv,0,6)
    pulse(s,LIT,.45)
    push=ss(2.86,4.68,s)*(1-ss(4.98,7.15,s))
    cam(1.77+.15*push-.13*hit(s,8.56,.95),13.5-2.01*push-.62*hit(s,8.4,.94),2.03)
    cd.dof.focus_distance+=.24-.19*touch-.61*hit(s,8.39,.63)
    rim.energy=146+19*pz(tv,1.2,2)+105*hit(s,4.76,.19)
# Cache the moving smoke source for individual stills and resumed renders.
for i in range(181,225):
    seek(story(i/FPS),i/FPS)
main(seek)
