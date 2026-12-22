import bpy,math,sys,os
from math import sin,cos,pi
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__));what=sys.argv[1];SM=int(sys.argv[2]);RES=float(sys.argv[3]);extra=sys.argv[4:]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(n,c,rough=.3,metal=0,coat=0,trans=0,tex=None,ior=1.46,sss=0):
    m=bpy.data.materials.new(n)
    try:m.use_nodes=True
    except Exception:pass
    nt=m.node_tree;b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');I=b.inputs
    I['Base Color'].default_value=(*[((v/255)/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c],1)
    for k,v in{'Roughness':rough,'Metallic':metal,'Coat Weight':coat,'Coat Roughness':.06,'Transmission Weight':trans,'IOR':ior}.items():I[k].default_value=v
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Scale'].default_value=.12
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+'/'+tex);nt.links.new(t.outputs['Color'],I['Base Color'])
    return m
def link(o,m):sc.collection.objects.link(o);o.data.materials.append(m);return o
def rings(name,R,m,N=128,arc=(0,1),cap=True,p=2):
    V=[];F=[];full=arc==(0,1);W=N+1
    f=lambda v:math.copysign(abs(v)**(2/p),v)
    for z,rx,ry in R:
        for i in range(W):
            a=(arc[0]+(arc[1]-arc[0])*i/N-.5)*2*pi;V.append((rx*f(sin(a)),-ry*f(cos(a)),z))
    for j in range(len(R)-1):
        for i in range(N):F.append((j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i))
    if cap and full:F.append(tuple(reversed(range(N))));F.append(tuple((len(R)-1)*W+i for i in range(N)))
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);uv=me.uv_layers.new();z0,z1=R[0][0],R[-1][0]
    for pl in me.polygons:
        for li,vi in zip(pl.loop_indices,pl.vertices):uv.data[li].uv=((vi%W)/N,(V[vi][2]-z0)/((z1-z0) or 1))
        pl.use_smooth=len(pl.vertices)==4
    o=link(bpy.data.objects.new(name,me),m);e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=math.radians(38);return o
def rod(pts,r,m):
    cu=bpy.data.curves.new('rod','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=5;cu.use_fill_caps=True
    s=cu.splines.new('POLY');s.use_smooth=True;s.points.add(len(pts)-1)
    for q,pt in zip(s.points,pts):q.co=(*pt,1)
    return link(bpy.data.objects.new('rod',cu),m)
def cyl(z0,z1,r,b,m,N=128):
    P=[(z0+b*(1-cos(t*pi/12)),)+((r-b+b*sin(t*pi/12)),)*2 for t in range(7)]+[(z1-b+b*sin(t*pi/12),)+((r-b+b*cos(t*pi/12)),)*2 for t in range(7)]
    return rings('c',P,m,N)
blk=mat('blk',(24,22,18),.28,0,.6);gold=mat('gold',(226,176,60),.2,1);yel=mat('yel',(246,205,44),.24,0,.6)
def tube():
    body=mat('t',(255,255,255),.33,0,.35,tex='tube_tex.png',sss=.06)
    R=[(.62,.60,.60),(.64,.66,.66),(.68,.69,.69)]
    for i in range(1,41):
        k=i/40;e=k**1.35;R.append((.68+2.2*k,.69+.17*k,.69*(1-e)+.032*e))
    R+=[(2.9,.862,.03),(3.05,.866,.03)];rings('b',R,body,160)
    w=mat('w',(250,249,244),.35)
    for i in range(7):rings('cr',[(2.90+i*.02,.868,.034),(2.907+i*.02,.868,.041),(2.914+i*.02,.868,.034)],w,64,cap=False)
    cyl(.03,.62,.6,.05,yel,180)
    for i in range(72):
        a=i/72*2*pi;rod([(.6*sin(a),-.6*cos(a),.1),(.6*sin(a),-.6*cos(a),.54)],.011,yel)
def serum():
    amb=mat('a',(214,120,28),.03,0,0,.92,ior=1.35);liq=mat('l',(226,132,30),.12,0,0,.35)
    pr=[(.03,.52,.52),(.05,.58,.58),(.1,.62,.62),(1.62,.62,.62)]+[(1.62+.24*sin(t*pi/16),)+((.62-.34*(1-cos(t*pi/16))),)*2 for t in range(1,9)]+[(2.0,.28,.28)]
    rings('g',pr,amb);rings('l',[(.12,.54,.54),(1.5,.54,.54)],liq)
    rings('lb',[(.42,.626,.626),(1.38,.626,.626)],mat('lab',(255,255,255),.55,tex='serum_tex.png'),96,arc=(.2,.8),cap=False)
    cyl(1.92,2.26,.34,.03,gold)
    rings('r',[(2.24,.27,.27),(2.32,.25,.25),(2.5,.235,.235),(2.8,.235,.235)]+[(2.8+.22*sin(t*pi/16),)+((.235*cos(t*pi/16)+.002),)*2 for t in range(1,9)],mat('rub',(30,27,23),.5))
def mas():
    cyl(.04,1.5,.3,.05,mat('pk',(232,120,156),.2,.75,.5));cyl(1.5,1.6,.302,.012,gold);cyl(1.6,3.05,.3,.06,blk)
def szam():
    m=mat('s',(141,185,166),.36,0,.25,tex='szam_tex.png',sss=.04)
    P=[(.03+.12*(1-cos(t*pi/16)),.62+.12*sin(t*pi/16),.42+.12*sin(t*pi/16)) for t in range(9)]+[(1.85+.3*sin(t*pi/16),.74-.5*(1-cos(t*pi/16)),.54-.3*(1-cos(t*pi/16))) for t in range(9)]
    rings('b',P,m,160,p=2.4);cyl(2.12,2.42,.26,.03,blk);cyl(2.42,2.6,.1,.01,blk);cyl(2.58,2.78,.22,.05,blk);rod([(0,0,2.72),(-.3,-.12,2.74),(-.5,-.2,2.72),(-.58,-.23,2.64)],.065,blk)
def cart(part):
    ch=mat('ch',(205,207,210),.13,1);X=lambda x:(x-310)/100;Z=lambda y:(280-y)/100
    rear=part=='B';y0=.95 if rear else -.95;q=[(136,150),(582,150),(528,330),(181,330)]
    lerp=lambda a,b,k:tuple(a[i]+(b[i]-a[i])*k for i in(0,1))
    P=lambda pt,y,k:(X(pt[0]),y*(1-.12*k),Z(pt[1]))
    for i in range(17):
        k=i/16;rod([P(lerp(q[0],q[1],k),y0,0),P(lerp(q[3],q[2],k),y0,1)],.017,ch)
    for j in range(1,6):
        k=j/6;rod([P(lerp(q[0],q[3],k),y0,k),P(lerp(q[1],q[2],k),y0,k)],.017,ch)
    rod([P(q[0],y0,0),P(q[1],y0,0)],.062,yel);rod([P(q[3],y0,1),P(q[2],y0,1)],.04,ch)
    if rear:
        for a,b in((0,3),(1,2)):
            for i in range(9):
                y=.95-1.9*i/8;rod([P(q[a],y,0),P(q[b],y,1)],.016,ch)
            for j in range(1,6):
                k=j/6;c=lerp(q[a],q[b],k);rod([P(c,.95,k),P(c,-.95,k)],.016,ch)
            rod([P(q[a],.95,0),P(q[a],-.95,0)],.062,yel)
        for i in range(17):
            c=lerp(q[3],q[2],i/16);rod([P(c,.95,1),P(c,-.95,1)],.016,ch)
        rod([(X(44),.95,Z(48)),(X(44),-.95,Z(48))],.1,yel)
    ys=y0*.92
    rod([(X(44),y0,Z(48)),(X(92),y0,Z(56)),(X(112),y0,Z(80)),(X(150),y0*.97,Z(215)),(X(181),ys,Z(330)),(X(204),ys,Z(405)),(X(222),ys,Z(424)),(X(505),ys,Z(424))],.048,ch)
    rod([(X(500),ys,Z(330)),(X(500),ys,Z(424))],.04,ch)
    for x in(236,484):
        rod([(X(x),ys,Z(424)),(X(x),ys,Z(448))],.05,blk)
        for s in(-1,1):rod([(X(x),ys+s*.1,Z(446)),(X(x)+.05,ys+s*.1,Z(486))],.028,ch)
        for a in((-.075,.075,.27,.05,blk),(-.085,.085,.12,.02,yel)):
            w=cyl(*a);w.rotation_euler=(pi/2,0,0);w.location=(X(x)+.05,ys,Z(488))
isC=what.startswith('cart');cz=0 if isC else 1.55;k=2.4 if isC else 1
wd=bpy.data.worlds.new('w');sc.world=wd
try:wd.use_nodes=True
except Exception:pass
bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.93,.93,.91,1);bg.inputs[1].default_value=.36 if what=='tube' else .5
def area(loc,sx,sy,e,col=(1,1,1)):
    l=bpy.data.lights.new('L','AREA');l.shape='RECTANGLE';l.size=sx*k;l.size_y=sy*k;l.energy=e*k*k;l.color=col;o=bpy.data.objects.new('L',l);sc.collection.objects.link(o);o.location=Vector(loc)*k
    o.rotation_euler=(Vector((0,0,cz))-o.location).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
def card(x,y,sx,sz):
    x,y,sx,sz=[v*k for v in(x,y,sx,sz)]
    me=bpy.data.meshes.new('k');me.from_pydata([(-sx,0,-sz),(sx,0,-sz),(sx,0,sz),(-sx,0,sz)],[],[(0,1,2,3)]);o=link(bpy.data.objects.new('kard',me),mat('k',(12,12,12),1));o.location=(x,y,cz)
    o.rotation_euler=(0,0,math.atan2(y,x)+pi/2);o.visible_camera=False;o.visible_shadow=False;o.visible_diffuse=False
{'tube':tube,'serum':serum,'mas':mas,'szam':szam}.get(what,lambda:cart(what[-1]))()
area((-4.6,-2.6,3.4),1.6,5,330);area((4.6,-2,2.6),1,5,170,(1,.97,.92));area((0,1,6.5),4,3,190);area((.5,5,2.5),5,3,120)
card(1.9,-6,.5,4);card(-6,.6,1,4);
if what=='tube':card(-.9,-6,.35,4)
card(6,1.2,1,4)
W,H=(6.2,5.6) if isC else (2.0,3.2);d=26 if isC else 15;el=math.radians(9 if isC else 5)
cm=bpy.data.cameras.new('c');co=bpy.data.objects.new('cam',cm);sc.collection.objects.link(co);sc.camera=co;cm.sensor_fit='VERTICAL';cm.sensor_height=24;cm.lens=24*d/H
co.location=(0,-d*cos(el),cz+d*sin(el));co.rotation_euler=(pi/2-el,0,0)
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=SM;cy.use_denoising=True;cy.max_bounces=10;cy.transmission_bounces=8;cy.sample_clamp_indirect=6
r=sc.render;r.film_transparent=True;r.resolution_x=round(W*100*RES);r.resolution_y=round(H*100*RES);r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA'
try:sc.view_settings.view_transform='Khronos PBR Neutral'
except Exception:sc.view_settings.view_transform='Standard'
r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'));r.use_persistent_data=True
piv=bpy.data.objects.new('p',None);sc.collection.objects.link(piv)
for o in sc.objects:
    if o.type in('MESH','CURVE') and not o.name.startswith('kard'):o.parent=piv
for a in(extra or['0']):
    piv.rotation_euler[2]=math.radians(float(a));r.filepath=f'{D}/{what}_{int(float(a))}.png';bpy.ops.render.render(write_still=True)
