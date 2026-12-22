# Ujęcia filmowe: python3 film.py UJĘCIE SAMPLE SKALA klatki...   (klatki: 0 3 5 albo 0-28)
import sys,os,random
shot=sys.argv[1];SM=int(sys.argv[2]);RES=float(sys.argv[3]);FR=[]
for a in sys.argv[4:]:
    if '-' in a:x,y=a.split('-');st=1
    else:FR.append(int(a));continue
    if ':' in y:y,st=y.split(':')
    FR+=range(int(x),int(y)+1,int(st))
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'prod.py')).read().split("isC=what")[0]
sys.argv=[__file__,'x','1','1'];exec(SRC)
R=random.Random(7);FPS=24
sc.render.fps=FPS
def nodes(m):return m.node_tree.nodes,m.node_tree.links,next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
# drobne nierówności, smugi: nic nie jest idealnie gładkie
def imperfect(m,scale=6,lo=.0,hi=.22):
    N,Lk,b=nodes(m);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=8;c=N.new('ShaderNodeTexCoord');Lk.new(c.outputs['Object'],t.inputs['Vector'])
    r=N.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=.7;v=b.inputs['Roughness'].default_value;r.inputs['To Min'].default_value=max(.02,v+lo);r.inputs['To Max'].default_value=v+hi;Lk.new(t.outputs[0],r.inputs['Value']);Lk.new(r.outputs[0],b.inputs['Roughness'])
for m in(blk,gold,yel):imperfect(m,5,-.05,.18)
water=mat('water',(255,255,255),.0,0,0,1,ior=1.33)
# światło w większości przechodzi przez kroplę, zostaje miękki cień
_n,_l,_b=nodes(water);_o=next(x for x in _n if x.type=='OUTPUT_MATERIAL');_t=_n.new('ShaderNodeBsdfTransparent');_t.inputs[0].default_value=(.9,.9,.9,1);_x=_n.new('ShaderNodeMixShader');_p=_n.new('ShaderNodeLightPath')
_l.new(_p.outputs['Is Shadow Ray'],_x.inputs[0]);_l.new(_b.outputs[0],_x.inputs[1]);_l.new(_t.outputs[0],_x.inputs[2]);_l.new(_x.outputs[0],_o.inputs['Surface'])
import mathutils
_ico=None
def ico():
    global _ico
    if _ico is None:
        import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);_ico=([v.co.copy() for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces]);bm.free()
    return _ico
def blobs(L,name,m):  # L: (macierz)
    V=[];F=[];iv,fi=ico()
    for M in L:
        k=len(V);V+=[tuple(M@v) for v in iv];F+=[[i+k for i in f] for f in fi]
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
    for p in me.polygons:p.use_smooth=True
    o=link(bpy.data.objects.new(name,me),m)
    return o
def product(fn,loc,rot=0,n=260,s=1):
    before=set(sc.objects);fn();new=[o for o in sc.objects if o not in before]
    for o in new:
        if o.data.materials[0].name.split('.')[0] in('t','lab','s','pk'):imperfect(o.data.materials[0],4,-.06,.16)
    # krople na powierzchni
    P=[]
    for o in new:
        if o.type!='MESH' or o.data.materials[0].name.startswith(('l.','l')) and o.data.materials[0].name.split('.')[0]=='l':continue
        me=o.data;big=[p for p in me.polygons if len(p.vertices)==4]
        A=sum(p.area for p in big)
        for p in R.choices(big,[p.area for p in big],k=int(n*A/12*(.3 if me.materials[0].name.split('.')[0] in('t','lab') else 1))) if big else[]:
            vs=[me.vertices[i].co for i in p.vertices];u,v=R.random(),R.random();q=vs[0].lerp(vs[1],u).lerp(vs[3].lerp(vs[2],u),v);nr=p.normal
            r=.012+.05*R.random()**3.2;dn=1+R.random()*.7
            M=mathutils.Matrix.Translation(q)@nr.to_track_quat('Z','Y').to_matrix().to_4x4()@mathutils.Matrix.Diagonal((r,r*dn,r*.55,1));P.append(M)
    if P:new.append(blobs(P,'krople',water))
    e=bpy.data.objects.new('piv',None);sc.collection.objects.link(e)
    for o in new:o.parent=e
    e.location=loc;e.rotation_euler[2]=math.radians(rot);e.scale=(s,)*3;return e
def key(o,f,loc=None,rot=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
# mokry kamień
g=mat('stone',(26,25,24),.4);N,Lk,b=nodes(g);tc=N.new('ShaderNodeTexCoord')
def noise(s,d=10):
    t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=s;t.inputs['Detail'].default_value=d;Lk.new(tc.outputs['Object'],t.inputs['Vector']);return t
pud=N.new('ShaderNodeMapRange');Lk.new(noise(.55,4).outputs[0],pud.inputs[0]);pud.inputs[1].default_value=.44;pud.inputs[2].default_value=.56;pud.inputs[3].default_value=.03;pud.inputs[4].default_value=.42;Lk.new(pud.outputs[0],b.inputs['Roughness'])
bm=N.new('ShaderNodeBump');bm.inputs['Distance'].default_value=.05;mul=N.new('ShaderNodeMath');mul.operation='MULTIPLY';Lk.new(noise(7,14).outputs[0],mul.inputs[0]);Lk.new(pud.outputs[0],mul.inputs[1]);Lk.new(mul.outputs[0],bm.inputs['Height']);Lk.new(bm.outputs[0],b.inputs['Normal'])
me=bpy.data.meshes.new('g');me.from_pydata([(-40,-20,0),(40,-20,0),(40,60,0),(-40,60,0)],[],[(0,1,2,3)]);link(bpy.data.objects.new('g',me),g)
gd=[]
for i in range(900):
    r=.012+.05*R.random()**3;gd.append(mathutils.Matrix.Translation((R.uniform(-4,4),R.uniform(-4,6),0))@mathutils.Matrix.Diagonal((r,r,r*.5,1)))
blobs(gd,'gd',water)
wd=bpy.data.worlds.new('w');sc.world=wd
try:wd.use_nodes=True
except Exception:pass
bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.10,.16,.25,1);bg.inputs[1].default_value=.10
def light(loc,tgt,sx,sy,e,c,vis=False):
    l=bpy.data.lights.new('L','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=c;o=bpy.data.objects.new('L',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=vis;return o
WARM=(1,.78,.42);COOL=(.62,.8,1)
back=light((-3.2,7,5.2),(0,0,1.4),3,5,2300,COOL);light((3.8,4.5,3.2),(0,0,1.5),1.2,4,900,WARM);key_=light((-4.5,-3.2,3.6),(0,0,1.5),1.4,4,260,(1,.95,.88));light((4,-5,1.6),(0,0,1.3),.5,3,60,WARM)
# światła miasta w nieostrości
for i in range(150):
    c=R.choice([(1,.62,.2),(1,.8,.45),(1,.3,.16),(.5,.72,1),(1,.93,.8)]);m=bpy.data.materials.new('bk')
    try:m.use_nodes=True
    except Exception:pass
    nn=m.node_tree.nodes;p=next(x for x in nn if x.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=R.uniform(2.5,8)
    blobs([mathutils.Matrix.Translation((R.uniform(-13,13),R.uniform(17,30),.4+9*R.random()**1.7))@mathutils.Matrix.Scale(R.uniform(.14,.34),4)],'bk',m)
# witryny i ulica za deszczem: duże, ciemne, rozmyte plamy światła
for x,y,z,w_,h_,c,e in((-5,26,3.2,2.2,3.4,(1,.55,.2),1.5),(4.4,29,4.6,1.5,5.2,(.35,.6,1),1.1),(8.5,25,2.6,2.6,2,(1,.72,.35),1.6),(-10,28,5,2,5,(.4,.55,1),.8),(.4,31,1.7,4.5,.9,(1,.35,.2),1.0)):
    m=bpy.data.materials.new('wit')
    try:m.use_nodes=True
    except Exception:pass
    p=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
    me=bpy.data.meshes.new('w');me.from_pydata([(x-w_/2,y,z-h_/2),(x+w_/2,y,z-h_/2),(x+w_/2,y,z+h_/2),(x-w_/2,y,z+h_/2)],[],[(0,1,2,3)]);link(bpy.data.objects.new('w',me),m)
def rain(n=420,v=16,box=(5,-3.5,7)):
    L=[]
    for i in range(n):
        r=R.uniform(.006,.014);L.append(mathutils.Matrix.Translation((R.uniform(-box[0],box[0]),R.uniform(box[1],box[2]),R.uniform(0,34)))@mathutils.Matrix.Diagonal((r,r,r*2.2,1)))
    o=blobs(L,'rain',water);key(o,-2,(0,0,2*v/FPS));key(o,90,(0,0,-90*v/FPS));linear(o);return o
def fcs(o):
    a=o.animation_data.action
    try:return list(a.fcurves)
    except AttributeError:return [f for l in a.layers for s in l.strips for b_ in s.channelbags for f in b_.fcurves]
def linear(o):
    for f in fcs(o):
        for k in f.keyframe_points:k.interpolation='LINEAR'
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.dof.use_dof=True;cam.dof.aperture_blades=7
def film(path,lens,fst,shake=.02,hit=None):
    # path: f(k) → pozycja, cel, ostrość;  drgania ręki z kilku sinusów
    cam.lens=lens;cam.dof.aperture_fstop=fst
    for f in range(-1,LEN+2):
        k=max(0,min(1,f/(LEN-1)));p,t,fo=path(k);T=f/FPS
        w=lambda a:sum(math.sin(T*q*6.283+a*7+j*2.1)/(j+1) for j,q in enumerate((.9,2.1,4.7,7.9)))
        h=0
        if hit is not None and f>=hit:h=math.exp(-(f-hit)/4)*math.sin((f-hit)*2.1)*.16
        p=Vector(p)+Vector((w(1),w(2),w(3)+0))*shake+Vector((0,0,h));t=Vector(t)+Vector((w(4),w(5),w(6)))*shake*.7+Vector((h*.3,0,h*.5))
        q=(t-p).to_track_quat('-Z','Y').to_euler();q.rotate_axis('Z',w(8)*shake*.35)
        if f>-1:q.make_compatible(film.q)
        film.q=q.copy();key(co,f,p,q);cam.dof.focus_distance=(Vector(fo)-p).length;cam.dof.keyframe_insert('focus_distance',frame=f)
film.q=None
mix=lambda a,b_,k:tuple(a[i]+(b_[i]-a[i])*k for i in range(len(a)));ease=lambda k:k*k*(3-2*k)
if shot=='a':   # makro: krople na szkle, ostrość przechodzi na etykietę
    LEN=34;product(serum,(0,0,0),6,520);rain(160)
    film(lambda k:(mix((-1.5,-4.2,1.25),(.35,-4.0,1.0),ease(k)),mix((-.25,0,1.55),(.1,0,.98),ease(k)),mix((-.55,-.2,1.6),(0,-.63,.95),ease(min(1,k*1.5)))),92,.32,.012)
elif shot=='b': # tubka uderza w mokry kamień
    LEN=32;e=product(tube,(0,0,0),-8,300);H=9
    for f in range(-1,LEN+2):
        if f<=H:z=1.0*((H-f)/FPS)*9+.5*30*((H-f)/FPS)**2;key(e,f,(0,0,z),(0,math.radians((H-f)*1.6),math.radians(-8-(H-f)*7)))
        else:d=f-H;key(e,f,(0,0,abs(math.sin(d*.62))*.16*math.exp(-d/4)),(math.sin(d*.8)*.035*math.exp(-d/6),math.cos(d*.7)*.03*math.exp(-d/6),math.radians(-8+d*.12)))
    linear(e)
    for i in range(170):   # rozbryzg
        a=R.uniform(0,6.283);sp_=R.uniform(1.2,5.2);up=R.uniform(1.6,6.4);r0=.6;r=.012+.045*R.random()**2.4
        o=blobs([mathutils.Matrix.Scale(r,4)],'sp',water)
        for f in range(-1,LEN+2):
            t=(f-H)/FPS;z=-1 if t<0 else up*t-9.8*t*t*.9;key(o,f,(math.cos(a)*(r0+sp_*max(t,0)),math.sin(a)*(r0+sp_*max(t,0)),max(z,-1) if z>-.02 else -1))
        linear(o)
    rain(260);film(lambda k:(mix((1.5,-6.6,.42),(1.0,-5.9,.55),k),(0,0,1.35),(0,-.6,1.3)),62,.42,.025,hit=H)
elif shot=='c': # objazd serum w deszczu
    LEN=40;product(serum,(0,0,0),-20,420);rain(520);rain(200,19)
    def P(k):
        a=math.radians(-68+72*k);r=6.4-.9*k;return((r*math.sin(a),-r*math.cos(a),.75+.55*k),(0,0,1.45),(.3*math.sin(a),-.62*math.cos(a),1.2))
    film(P,66,.36,.022)
elif shot=='d': # szybki przejazd wzdłuż kosmetyków
    LEN=26;product(szam,(-2.1,.2,0),10,300);product(tube,(0,0,0),-6,260);product(serum,(1.75,.15,0),4,300);product(mas,(3.05,0,0),0,150);rain(420)
    film(lambda k:(mix((-3.6,-7.4,1.35),(3.8,-6.8,1.15),ease(k)),mix((-2.3,0,1.5),(2.7,0,1.45),ease(k)),mix((-2.1,-.5,1.5),(2.8,-.4,1.4),ease(k))),62,.42,.03)
elif shot=='e': # finał: wszystkie razem, najazd z dołu
    LEN=60;product(szam,(-1.25,.75,0),14,260);product(tube,(-.15,-.35,0),-7,300);product(serum,(1.25,.25,0),-10,320);product(mas,(.62,1.15,0),0,120);rain(560);rain(200,19)
    film(lambda k:(mix((.9,-13.2,.4),(.05,-10.6,.7),1-(1-k)**2),(0,0,2.1),(0,-.9,1.4)),60,.5,.02)
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=SM;cy.use_denoising=True;cy.max_bounces=9;cy.transmission_bounces=8;cy.glossy_bounces=4;cy.sample_clamp_indirect=4;cy.sample_clamp_direct=30;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03
r=sc.render;r.use_motion_blur=True;r.motion_blur_shutter=.5;r.resolution_x=round(1080*RES);r.resolution_y=round(1920*RES);r.image_settings.file_format='PNG';r.film_transparent=False
try:sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
except Exception as x:print('look',x)
sc.view_settings.exposure=.35
r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','4'));r.use_persistent_data=True
os.makedirs(D+'/film',exist_ok=True)
print('LEN',LEN)
for f in FR:
    out=f'{D}/film/{shot}_{f:03d}.png'
    if os.environ.get('SKIP') and os.path.exists(out):continue
    sc.frame_set(f);r.filepath=out;bpy.ops.render.render(write_still=True)
