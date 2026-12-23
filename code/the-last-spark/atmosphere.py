# Scattered carbon, drifting motes, and density-shaped smoke
carbon=worn('carbon',(.005,.004,.003),(.102,.089,.077),22,.37,.70,0,.88)
air=random.Random(249)
motes=[]
for i in range(76):
    o=ball(air.uniform(.002,.011),air.choice([soot,gash,gash,mat('fleck',(.32,.31,.29))]),4)
    motes.append((o,air.uniform(-3,-.22),air.uniform(-2.8,3),air.random(),air.choice([1,1,2])))
def fog(name,tint,amount):
    m=mat(name,tint)
    n=m.node_tree.nodes; L=m.node_tree.links.new
    out=n['Material Output']
    n.remove(n['Principled BSDF'])
    uv=n.new('ShaderNodeTexCoord')
    dist=n.new('ShaderNodeVectorMath'); dist.operation='DISTANCE'; dist.inputs[1].default_value=(.5,.5,.5)
    L(uv.outputs['Generated'],dist.inputs[0])
    remap=n.new('ShaderNodeMapRange'); remap.inputs[1].default_value=.05; remap.inputs[2].default_value=.5
    remap.inputs[3].default_value=amount; remap.inputs[4].default_value=0
    L(dist.outputs['Value'],remap.inputs[0])
    noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=3.2; noise.inputs['Detail'].default_value=4
    L(uv.outputs['Generated'],noise.inputs[0])
    mul=n.new('ShaderNodeMath'); mul.operation='MULTIPLY'
    L(remap.outputs[0],mul.inputs[0]); L(noise.outputs[0],mul.inputs[1])
    vol=n.new('ShaderNodeVolumeScatter'); vol.inputs['Color'].default_value=(*tint,1)
    L(mul.outputs[0],vol.inputs['Density']); L(vol.outputs[0],out.inputs['Volume'])
    return m
mist=fog('curl',(.65,.74,.84),.81)
powder=fog('powder',(.45,.42,.4),2.7)
def parcel(m):
    mesh=bpy.data.meshes.new('air')
    mesh.from_pydata([(x,y,z) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    return obj(mesh,m)
cloud=[parcel(mist) for i in range(6)]
plume=[parcel(powder) for i in range(3)]
history={}
def atmosphere(s,tv,tip,sink):
    for o,x,y,p,k in motes:
        age=(p+k*tv/DUR)%1
        o.location=(x+.14*math.sin(6.28*age+3*y),y,5.7*age-.3)
        o.scale=(1.22,.57,.84); o.rotation_euler=(age*14,p*8,age*12)
    if 7.1<s<8.58: history[round(s*30)]=tip.copy()
    for i,o in enumerate(cloud):
        birth=7.24+i*.175
        age=s-birth
        o.hide_render=age<=0 or age>2.18
        if o.hide_render: continue
        pos=history.get(round(birth*30),V((-.46,-1.09,1.81-.97*ss(7.47,8.32,birth))))
        r=(.032+.11*age)*ss(0,.18,age)*(1-ss(1.22,2.18,age))
        o.location=pos+V((-.14*age+.11*age*math.sin(age*3+i*.58),.04*math.sin(i),1.49*age))
        r=max(.009,r); o.scale=(r,r*1.13,2.38*r); o.rotation_euler=(.05,.36*math.sin(age*3+i*.58),0)
    for i,o in enumerate(plume):
        age=s-BRK-.013*i
        o.hide_render=age<0 or age>1.19
        if o.hide_render: continue
        r=.39*ss(0,.29,age)*(1-ss(.36,1.19,age))
        o.location=(-.68+(.45*i-.35)*age,-1.72+.21*math.cos(i*3),.058+age*(.21+.15*math.sin(i)))
        r=max(.009,r); o.scale=(r,r,.58*r)
    for i,q in enumerate(SM):
        q.set(V((0,0,0)),s,OUT-.04,8.08,1+i*1.73,(.51,.22,.085)[i]*(1-ss(8.35,9.59,s)))
        q.o.hide_render|=s>9.59
