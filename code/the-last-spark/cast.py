# The four characters. Uses kit.py; KIND picks one.
SPEC=dict(match=dict(hip=.86,leg=.41,hy=.10,sh=(.02,.19,1.02),arm=.46,r=.032,hand=.47), bulb=dict(hip=.92,leg=.44,hy=.15,sh=(0,.33,.36),arm=.52,r=.05,hand=.72), battery=dict(hip=.82,leg=.39,hy=.19,sh=(0,.5,.78),arm=.52,r=.058,hand=.8))[K if K!='robot' else 'match']
bead=mat('bead',(.006,.006,.008),.04,0,1.); white=mat('white',(.9,.9,.88),.3)
def ember():
    m=worn('charred',(.012,.011,.011),(.045,.040,.038),5,.4,.62,0,1.); nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=8; L(tc.outputs['Object'],vo.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(1,.13,.01,1); e[1].position=.016; e[1].color=(0,0,0,1); L(vo.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Emission Color']); return m,b.inputs['Emission Strength']
def wood():
    m=mat('wood',(.72,.47,.24),.6); nt=m.node_tree; N=nt.nodes; L=nt.links.new; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(14,14,1.1); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=7; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.35; e[0].color=(.50,.27,.10,1); e[1].position=.62; e[1].color=(.80,.56,.30,1); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],N['Principled BSDF'].inputs['Base Color']); return m
def glass(tint,rough,alpha):
    m=bpy.data.materials.new('glass'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); L=nt.links.new; tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*tint,1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=rough; fr=N.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.28; mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=alpha; mr.inputs[4].default_value=.85; L(fr.outputs['Facing'],mr.inputs[0]); mx=N.new('ShaderNodeMixShader'); L(mr.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(gl.outputs[0],mx.inputs[2])
    em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.55,.16,1); em.inputs[1].default_value=0; ad=N.new('ShaderNodeAddShader'); L(mx.outputs[0],ad.inputs[0]); L(em.outputs[0],ad.inputs[1]); o=N.new('ShaderNodeOutputMaterial'); L(ad.outputs[0],o.inputs[0]); return m,em.inputs[1]
class Char:
    def __init__(s,old):
        s.old=old; s.p=[]; s.eyes=[]; k=OLD if old else NEW; add=lambda o,m=M(): (s.p.append((o,m)),o)[1]; s.add=add
        def eyes(x,y,z,r,tilt=0,m=bead):
            for q in(-1,1): s.eyes.append((ball(r,m),T(x,y*q,z)@R(tilt,'Y'))); s.eyes.append((ball(r*.3,emis('hl',(1,1,1),3 if not old else 1.6)[0],6),T(x+r*.36,y*q-r*.4,z+r*.42)))
        if K=='match':
            if old: body,s.emb=ember(); hd=body; lm=body; jm=body
            else: body=wood(); lm=body; jm=body; hd=mat('phos',(.62,.028,.02),.75); hd.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.1
            stick=rbox(.30,.30,1.36,.035,body,4); n=len(stick.data.vertices)
            if old: # shrink, twist and buckle the burnt stick
                bm_=__import__('bmesh').new(); bm_.from_mesh(stick.data); __import__('bmesh').ops.subdivide_edges(bm_,edges=[e for e in bm_.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.8],cuts=22,use_grid_fill=True); bm_.to_mesh(stick.data); bm_.free()
                for v in stick.data.vertices:
                    z=v.co.z; g=.86+.13*math.sin(z*11)+.07*math.sin(z*23+1); a=.35*math.sin(z*2.1); x,y=v.co.x*g,v.co.y*g; v.co=(x*math.cos(a)-y*math.sin(a)+.055*math.sin(z*4.2),x*math.sin(a)+y*math.cos(a)+.045*math.cos(z*5),z)
                stick.data.polygons.foreach_set('use_smooth',[True]*len(stick.data.polygons))
            add(stick,T(0,0,.68)); add(lathe([(.15,0),(.12,.06),(.12,.14)],body),T(0,0,1.33))
            P=[(.0001,-.02),(.12,0),(.20,.09),(.255,.22),(.265,.34),(.235,.48),(.16,.59),(.07,.645),(.0001,.655)]; h=lathe([(r*(1 if not old else .92),z) for r,z in P],hd,36)
            for v in h.data.vertices: c_=v.co; j=(.014 if not old else .045)*(math.sin(c_.x*31+c_.z*17)+math.sin(c_.y*29-c_.z*23)); v.co=(c_.x*(1+j),c_.y*(1+j),c_.z)
            add(h,T(0,0,1.42)); eyes(.225 if not old else .20,.105,1.42+.30,.05 if not old else .042,m=mat('oe',(.9,.5,.2),.3,0,0,(1,.35,.05),2.2) if old else bead); s.top=V((0,0,2.05))
        if K=='bulb':
            cap=OLD['joint'] if old else mat('brass',(.80,.62,.32),.22,1); lm=OLD['trim'] if old else mat('steel',(.78,.79,.80),.2,1); jm=OLD['joint'] if old else mat('blk',(.03,.03,.035),.4)
            th=[(.10,-.02),(.17,.05)]
            for i in range(5): z=.09+i*.1; th+=[(.30,z),(.335,z+.03),(.335,z+.05),(.30,z+.08)]
            add(lathe(th+[(.31,.62),(.27,.64)],cap,40)); add(lathe([(.0001,-.06),(.09,-.05),(.12,.0),(.18,.06)],jm))
            BP=[(.27,0),(.275,.10),(.32,.24),(.44,.42),(.56,.62),(.615,.82),(.60,1.02),(.52,1.20),(.38,1.33),(.20,1.40),(.0001,1.42)]; FP=[]
            for a_,b_ in zip(BP,BP[1:]): FP+=[(lerp(a_[0],b_[0],q/4),lerp(a_[1],b_[1],q/4)) for q in range(4)]
            for _ in range(3): FP=[FP[0]]+[((a_[0]+2*b_[0]+c_[0])/4,(a_[1]+2*b_[1]+c_[1])/4) for a_,b_,c_ in zip(FP,FP[1:],FP[2:])]+[FP[-1]]
            gm,s.glow=glass((.50,.42,.36) if old else (.97,.98,.98),.16 if old else .02,.10 if old else .05); g=lathe(FP+[(.0001,FP[-1][1]+.004)],gm,56); g.visible_shadow=False; add(g,T(0,0,.58))
            sm=mat('stem',(.5,.5,.5),.3); add(lathe([(.10,0),(.07,.25),(.045,.42),(.0001,.45)],sm),T(0,0,.60)); w=mat('wire',(.4,.4,.42),.3,1)
            for q in(-1,1): add(tube([(0,q*.03,.95),(0,q*.12,1.15),(0,q*.2,1.38)],.011,w))
            fm,s.fil=emis('fil',(1,.50,.12),0); n=90; add(tube([(.035*math.cos(i*.9),lerp(-.2,.2,i/n),1.38+.09*math.sin(math.pi*i/n)+.035*math.sin(i*.9)) for i in range(n+1)],.0105,fm,6))
            if old:
                cr=mat('crk',(.75,.72,.68),.4)
                for pts in([(.60,-.5,1.75),(.57,-.38,1.62),(.60,-.40,1.5),(.585,-.24,1.4)],[(.57,-.38,1.62),(.55,-.3,1.75),(.50,-.26,1.86)]):
                    q=[]
                    for x,y,z in pts: rr=np.interp(z-.58,[p_[1] for p_ in FP],[p_[0] for p_ in FP])+.002; q.append((math.sqrt(max(0,rr*rr-y*y)),y,z))
                    add(tube(q,.0045,cr,5))
            l=bpy.data.lights.new('bl','POINT'); l.color=(1,.56,.2); l.shadow_soft_size=.16; s.l=link(bpy.data.objects.new('bl',l)); s.top=V((0,0,1.42)); eyes(.545,.19,1.16,.066)
        if K=='battery':
            wr=OLD['body'] if old else mat('wrap',(.80,.82,.82),.2,0,.8); ac=OLD['trim'] if old else mat('acc',(.02,.34,.30),.22,0,.8); mt=OLD['joint'] if old else mat('chr',(.8,.8,.8),.16,1); lm,jm=(OLD['trim'],OLD['joint']) if old else (mat('lm',(.10,.11,.12),.35),mat('jm',(.03,.03,.035),.4))
            add(lathe([(.0001,0),(.40,0),(.45,.03),(.46,.07)],mt,48)); add(lathe([(.46,.07),(.47,.09),(.47,1.36),(.46,1.38)],wr,64)); add(lathe([(.472,1.38),(.482,1.40),(.482,1.60),(.46,1.64)],ac,64)); add(lathe([(.46,1.64),(.44,1.67),(.20,1.68),(.18,1.70),(.18,1.80),(.15,1.83),(.0001,1.83)],mt,48))
            def patch(r,a,z0,z1,m,n=16): # a curved plate on the front of the can
                v=[(q*math.cos(lerp(-a,a,i/n)),q*math.sin(lerp(-a,a,i/n)),z) for i in range(n+1) for q in(r,r-.02) for z in(z0,z1)]; f=[]
                for i in range(n): b0=i*4; f+=[(b0,b0+4,b0+5,b0+1),(b0+1,b0+5,b0+7,b0+3),(b0+2,b0,b0+4,b0+6)]
                me=bpy.data.meshes.new('pt'); me.from_pydata(v,[],f); return obj(me,m)
            add(patch(.476,.62,.16,.94,mat('win',(.006,.007,.008),.12,0,.6))); s.bars=[]
            for i in range(4): bm_,st=emis('bar'+str(i),(1,.035,.012) if old else (.06,1,.32),0); add(patch(.484,.5,.20+i*.18,.34+i*.18,bm_)); s.bars.append(st)
            l=bpy.data.lights.new('bl','POINT'); l.color=(1,.08,.03) if old else (.2,1,.5); l.shadow_soft_size=.25; s.l=link(bpy.data.objects.new('bl',l)); s.top=V((.7,0,.5)); eyes(.455,.17,1.17,.066,m=mat('oe',(.8,.75,.6),.35) if old else bead)
        r=SPEC['r']; q=SPEC['hand']; s.limb=[]
        for y in(-1,1): s.limb.append(dict(y=y,seg=[lathe([(r*(.89+.038*math.sin(i*1.8)),i*L_/18) for i in range(19)],lm,16) for L_ in(SPEC['arm'],SPEC['arm'],SPEC['leg'],SPEC['leg'])],jt=[ball(r*1.16,jm) for _ in range(4)],palm=ball(.10*q,jm),fg=[capsule(.03*q*1.15,.13*q*1.2,jm) for _ in range(4)],ft=ball(.17,jm if K!='match' else lm)))
    def pose(s,pel,yaw,lean,roll,feet,hands,blink=1,sq=0):
        F=M.Translation(pel)@R(yaw,'Z')@R(lean,'Y')@R(roll,'X')@M.Diagonal((1-sq*.4,1-sq*.4,1+sq,1)); s.F=F; fw=R(yaw,'Z')@V((1,0,0)); LG,AR=SPEC['leg'],SPEC['arm']
        for o,m in s.p: o.matrix_world=F@m
        for i,(o,m) in enumerate(s.eyes): o.matrix_world=F@m@M.Diagonal((.55,1,max(.08,blink),1)); o.hide_render=bool(i%2) and blink<.5
        for l,(fp,fy),(hp,hd,op) in zip(s.limb,feet,hands):
            y=l['y']; hip=F@V((0,y*SPEC['hy'],.03)); an=V(fp)+V((0,0,.09)); kn=ik(hip,an,LG,LG,fw+V((0,0,.1))); sx,sy,sz=SPEC['sh']; sh=F@V((sx,y*sy,sz)); hd=V(hd).normalized(); wr=V(hp)-hd*.05; el=ik(sh,wr,AR,AR,V((0,0,-1))-fw*.5+R(yaw,'Z')@V((0,y*.4,0)))
            for o,(a,b,L_) in zip(l['seg'],((sh,el,AR),(el,wr,AR),(hip,kn,LG),(kn,an,LG))): between(o,a,b,L_)
            for o,p in zip(l['jt'],(sh,el,kn,hip)): o.matrix_world=M.Translation(p)
            l['ft'].matrix_world=M.Translation(fp)@R(fy,'Z')@T(.072,0,.04)@M.Diagonal((.98,.34,.23,1)); k=SPEC['hand']; q=M.Translation(hp)@hd.to_track_quat('Z','Y').to_matrix().to_4x4(); l['palm'].matrix_world=q@M.Diagonal((1,1,.9,1))
            ops=op if isinstance(op,tuple) else (op,)*4
            for i,(o,q_) in enumerate(zip(l['fg'],ops)): o.matrix_world=q@R([90,130,50,-90][i],'Z')@T(.055*k,0,.05*k)@R(q_,'Y')@T(0,0,.09*k)
