# Biblioteca Blender/Cycles do canal. 1 unidade = 10 m nas cenas do dirigível.
import warnings; warnings.filterwarnings("ignore")
import bpy,math,os,sys,numpy as np
from mathutils import Vector,Matrix,Euler
from math import pi,sin,cos
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; D=bpy.data; FPS=30
cl=lambda x,a=0.,b=1.: max(a,min(b,x))
def ss(a,b,x): k=cl((x-a)/(b-a)); return k*k*(3-2*k)
def lerp(a,b,k): return a+(b-a)*k
def l3(a,b,k): return Vector(a).lerp(Vector(b),k)
eo=lambda k: 1-(1-cl(k))**3
def eio(k): k=cl(k); return 4*k**3 if k<.5 else 1-(-2*k+2)**3/2
def back(k,s=1.3): k=cl(k)-1; return 1+(s+1)*k**3+s*k*k
def reset(w=1080,h=1920,pct=67,spp=16,exp=0,look='AgX - Medium High Contrast'):
  bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,pct; r.fps=FPS; c=s.cycles
  c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
  try: c.denoising_quality='HIGH'; c.denoising_prefilter='FAST'
  except Exception as e: print(e)
  c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=6; c.transparent_max_bounces=24; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.blur_glossy=1; c.use_light_tree=True
  r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.image_settings.file_format='JPEG'; r.image_settings.quality=96; r.threads_mode='AUTO'
  s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exp; w=D.worlds.new('W'); s.world=w; w.use_nodes=True; return s
def link(o,par=None): bpy.context.scene.collection.objects.link(o); o.parent=par; return o
def empty(n='E',par=None,loc=(0,0,0)): o=D.objects.new(n,None); o.location=loc; return link(o,par)
# ---------- nós
class N:
  def __init__(s,tree): s.t=tree
  def __call__(s,typ,_in=None,**k):
    n=s.t.nodes.new(typ)
    for a,b in k.items(): setattr(n,a,b)
    for a,b in (_in or {}).items():
      i=n.inputs[a]
      if isinstance(b,tuple) and len(b)==2 and hasattr(b[0],'outputs'): s.t.links.new(b[0].outputs[b[1]],i)
      elif hasattr(b,'outputs'): s.t.links.new(b.outputs[0],i)
      else: i.default_value=b
    return n
  def m(s,op,a,b=0.,c=None,clamp=False): d={0:a,1:b}; d.update({2:c} if c is not None else {}); return s('ShaderNodeMath',d,operation=op,use_clamp=clamp)
  def ramp(s,f,pts,interp='LINEAR'):
    n=s('ShaderNodeValToRGB',{'Fac':f}); e=n.color_ramp; e.interpolation=interp
    while len(e.elements)<len(pts): e.elements.new(.5)
    for q,(p,c) in zip(e.elements,pts): q.position=p; q.color=(*c,1) if not isinstance(c,(int,float)) else (c,c,c,1)
    return n
  def mr(s,v,a,b,c=0.,d=1.): return s('ShaderNodeMapRange',{0:v,1:a,2:b,3:c,4:d})
def mat(name,build):
  m=D.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); n=N(t); o=n('ShaderNodeOutputMaterial'); r=build(n,m)
  if isinstance(r,dict):
    for k,v in r.items(): t.links.new(v.outputs[0],o.inputs[k])
  else: t.links.new(r.outputs[0],o.inputs['Surface'])
  return m
def pbr(name,col=(.5,.5,.5),rough=.5,metal=0.,**k):
  def b(n,m): return n('ShaderNodeBsdfPrincipled',{'Base Color':(*col,1),'Roughness':rough,'Metallic':metal,**{a.replace('_',' '):v for a,v in k.items()}})
  return mat(name,b)
def emis(name,col,st): return mat(name,lambda n,m: n('ShaderNodeEmission',{'Color':(*col,1),'Strength':st}))
def img(p,cs='sRGB'): i=D.images.load(B+p,check_existing=True); i.colorspace_settings.name=cs; return i
def tex(name,base,scale=1.,rot=0.,tint=None,rough=(0,1),bump=.6,metal=0.,coat=0.,obj=False,spec=.5):
  def b(n,m):
    c=n('ShaderNodeTexCoord'); v=n('ShaderNodeMapping',{'Vector':(c,'Object' if obj else 'UV'),'Scale':(scale,)*3,'Rotation':(0,0,rot)}); kw=dict(projection='BOX',projection_blend=.2) if obj else {}
    d=n('ShaderNodeTexImage',{'Vector':v},image=img(f'as/tex/{base}_Diffuse.jpg'),**kw); r=n('ShaderNodeTexImage',{'Vector':v},image=img(f'as/tex/{base}_Rough.jpg','Non-Color'),**kw); col=d
    if tint: col=n('ShaderNodeMix',{'Factor':1.,'A':d,'B':(*tint,1)},data_type='RGBA',blend_type='MULTIPLY') if 0 else n('ShaderNodeVectorMath',{0:d,1:tint},operation='MULTIPLY')
    g=n('ShaderNodeTexImage',{'Vector':v},image=img(f'as/tex/{base}_nor_gl.jpg','Non-Color'),**kw); nm=n('ShaderNodeNormalMap',{'Color':g,'Strength':bump}) if not obj else n('ShaderNodeBump',{'Height':d,'Strength':bump*.4,'Distance':.02})
    return n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':n.mr(r,0,1,*rough),'Normal':nm,'Metallic':metal,'Coat Weight':coat,'Coat Roughness':.08,'Specular IOR Level':spec})
  return mat(name,b)
def hdri(f,st=1.,rot=0.,cam=None,sat=1.,tint=(1,1,1)):
  t=bpy.context.scene.world.node_tree; t.nodes.clear(); n=N(t); v=n('ShaderNodeMapping',{'Vector':(n('ShaderNodeTexCoord'),'Generated'),'Rotation':(0,0,rot)}); e=n('ShaderNodeTexEnvironment',{'Vector':v}); e.image=img(f'as/hdri/{f}.hdr','Linear Rec.709')
  h=n('ShaderNodeHueSaturation',{'Color':e,'Saturation':sat}); c=n('ShaderNodeVectorMath',{0:h,1:tint},operation='MULTIPLY'); bg=n('ShaderNodeBackground',{'Color':c,'Strength':st}); o=n('ShaderNodeOutputWorld')
  if cam is not None: b2=n('ShaderNodeBackground',{'Color':c,'Strength':cam}); bg=n('ShaderNodeMixShader',{0:(n('ShaderNodeLightPath'),'Is Camera Ray'),1:bg,2:b2})
  t.links.new(bg.outputs[0],o.inputs['Surface']); return bg
def world(col,st=1.):
  t=bpy.context.scene.world.node_tree; t.nodes.clear(); n=N(t); b=n('ShaderNodeBackground',{'Color':(*col,1),'Strength':st}); o=n('ShaderNodeOutputWorld'); t.links.new(b.outputs[0],o.inputs['Surface']); return b
# ---------- malhas
def mesh(name,v,f,m=None,smooth=True,par=None,uv=None):
  me=D.meshes.new(name); me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f]); me.update()
  if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
  if uv is not None: l=me.uv_layers.new(); idx=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',np.asarray(uv)[idx].ravel())
  if m: me.materials.append(m)
  return link(D.objects.new(name,me),par)
def grid(nu,nv,fn,name='g',m=None,par=None,cu=False,smooth=True):
  """fn(u,v)->xyz com u,v em matrizes 0..1"""
  U,V=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); P=np.stack(fn(U,V),-1).reshape(-1,3); i=np.arange(nu*nv).reshape(nu,nv); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
  return mesh(name,P,f,m,smooth,par,np.stack([U,V],-1).reshape(-1,2))
def box(sx,sy,sz,loc=(0,0,0),m=None,par=None,bev=.02,seg=3,rot=(0,0,0)):
  v=[(x*sx/2,y*sy/2,z*sz/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; o=mesh('box',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,True,par); o.location=loc; o.rotation_euler=rot
  l=o.data.uv_layers.new(); 
  for p in o.data.polygons:
    ax=max(range(3),key=lambda a:abs(p.normal[a])); a,b=[q for q in range(3) if q!=ax]
    for li in p.loop_indices: c=o.data.vertices[o.data.loops[li].vertex_index].co; l.data[li].uv=(c[a],c[b])
  if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=seg; q.harden_normals=False
  return o
def lathe(pts,seg=48,name='l',m=None,par=None,axis='Z'):
  p=np.array(pts,float); k=len(p); a=np.linspace(0,2*pi,seg,endpoint=False); x=p[:,0][:,None]*np.cos(a); y=p[:,0][:,None]*np.sin(a); z=np.repeat(p[:,1][:,None],seg,1); V=np.stack([x,y,z],-1)
  if axis=='X': V=V[...,[2,0,1]]
  i=np.arange(k*seg).reshape(k,seg); j=np.roll(i,-1,1); f=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4); return mesh(name,V.reshape(-1,3),f,m,True,par)
def tube(pts,r=.01,m=None,par=None,cyc=False,res=3,name='t',rad=None):
  c=D.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.resolution_u=1
  for P in (pts if isinstance(pts[0][0],(tuple,list,np.ndarray,Vector)) else [pts]):
    s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=cyc
    for i,q in enumerate(P): s.points[i].co=(*q,1); s.points[i].radius=1 if rad is None else rad[i]
  if m: c.materials.append(m)
  return link(D.objects.new(name,c),par)
def text(s,size=1,ext=.01,m=None,par=None,font=None,loc=(0,0,0),rot=(0,0,0),align='CENTER',bev=0):
  c=D.curves.new('T','FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x=align; c.align_y='CENTER'
  if font: c.font=D.fonts.load(B+font,check_existing=True)
  if m: c.materials.append(m)
  o=link(D.objects.new('T',c),par); o.location=loc; o.rotation_euler=rot; return o
def model(n,par=None,loc=(0,0,0),rot=0,s=1.):
  b=set(D.objects); bpy.ops.import_scene.gltf(filepath=B+f'as/mod/{n}/{n}.gltf'); new=[o for o in D.objects if o not in b]; e=empty(n,par,loc); e.rotation_euler=(0,0,rot); e.scale=(s,)*3
  for o in new:
    if o.parent not in new: o.parent=e
  return e
def dup(e,par=None,loc=(0,0,0),rot=0,s=1.):
  r=empty(e.name,par,loc); r.rotation_euler=(0,0,rot); r.scale=(s,)*3
  def rec(o,p):
    for c in o.children: q=D.objects.new(c.name,c.data); q.matrix_basis=c.matrix_basis.copy(); q.matrix_parent_inverse=c.matrix_parent_inverse.copy(); link(q,p); rec(c,q)
  rec(e,r); return r
# ---------- luz e câmera
def light(kind,loc=(0,0,0),to=None,e=100.,col=(1,1,1),size=1.,par=None,sy=None,spread=None,spot=None,blend=.5):
  l=D.lights.new(kind,kind); l.energy=e; l.color=col
  if kind=='SUN': l.angle=size
  elif kind=='AREA': l.size=size; (setattr(l,'shape','RECTANGLE'),setattr(l,'size_y',sy)) if sy else None; spread and setattr(l,'spread',spread)
  else: l.shadow_soft_size=size
  if spot: l.spot_size=spot; l.spot_blend=blend
  o=link(D.objects.new(kind,l),par); o.location=loc
  if to is not None: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
  return o
def camera(lens=50,fstop=None,clip=4000):
  c=D.cameras.new('C'); c.sensor_fit='HORIZONTAL'; c.sensor_width=24; c.lens=lens; c.clip_end=clip; c.clip_start=.01
  if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop
  o=link(D.objects.new('C',c)); bpy.context.scene.camera=o; return o
def look(o,frm,to,roll=0.): o.location=frm; q=(Vector(to)-Vector(frm)).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion()
def shake(t,a=1.,f=1.,s=0.): return Vector([a*(sin(t*f*2.1+s+i*1.7)+.6*sin(t*f*5.3+s*2+i*2.9)+.3*sin(t*f*11.7+i)) for i in range(3)])
def key(o,f,*ps):
  for p in ps: o.keyframe_insert(p,frame=f)
# ---------- ruído para malhas de nuvem/terreno
def fbm(n,base=4,octv=7,seed=0,gain=.5,billow=False):
  from scipy.ndimage import zoom,map_coordinates
  r=np.random.default_rng(seed); o=np.zeros((n,n)); a=1.; g=base; c=np.linspace(0,1,n)
  for _ in range(octv):
    q=r.standard_normal((g+3,g+3)); X,Y=np.meshgrid(c*g+1,c*g+1,indexing='ij'); z=map_coordinates(q,[X,Y],order=3,mode='nearest'); o+=a*(1-np.abs(z)*1.3 if billow else z); a*=gain; g*=2
    if g>n: break
  return (o-o.mean())/o.std()
# ---------- o dirigível (24,5 u de comprimento, nariz em +X)
L=24.5; RM=2.06
def prof(u):
  u=np.clip(u,0,1); nose=np.sqrt(np.clip(1-((.36-u)/.36)**2,0,1))**1.02; tail=np.clip(1-((u-.36)/.64)**2.35,0,1)**.92; return RM*np.where(u<.36,nose,tail)
XU=lambda u: L*(.42-u)
def hull_mat(burn=False,wet=0.,clean=1.,xray=False):
  def b(n,m):
    c=n('ShaderNodeTexCoord'); ob=(c,'Object'); uv=n('ShaderNodeSeparateXYZ',{0:(c,'UV')}); u=(uv,'X'); v=(uv,'Y')
    ln=lambda s,k,w: n.ramp(n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('MULTIPLY',s,k)),.5)),[(.5-w,0.),(.5-w*.4,1.)])
    lon=ln(v,36.,.06); rin=ln(u,15.,.02); sub=ln(u,45.,.03)
    st=n('ShaderNodeTexNoise',{'Vector':n('ShaderNodeMapping',{'Vector':ob,'Scale':(.5,3.,.25)}),'Scale':1.6,'Detail':8.,'Roughness':.62}); big=n('ShaderNodeTexNoise',{'Vector':ob,'Scale':.35,'Detail':5.}); pan=n('ShaderNodeTexWhiteNoise',{'Vector':n('ShaderNodeVectorMath',{0:n('ShaderNodeVectorMath',{0:(c,'UV'),1:(45.,36.,1.)},operation='MULTIPLY')},operation='FLOOR')})
    a=n.m('ADD',n.m('ADD',n.m('MULTIPLY',n.mr(st,.3,.7),.16),n.m('MULTIPLY',n.mr(big,.35,.65),.12)),n.m('MULTIPLY',(pan,'Value'),.07)); se=n.m('ADD',n.m('ADD',n.m('MULTIPLY',lon,.10),n.m('MULTIPLY',rin,.16)),n.m('MULTIPLY',sub,.06)); val=n.m('SUBTRACT',n.m('ADD',.46,a),se)
    col=n('ShaderNodeCombineColor',{0:n.m('MULTIPLY',val,1.0),1:n.m('MULTIPLY',val,.985),2:n.m('MULTIPLY',val,.955)}); rg=n.m('ADD',.40-.24*wet,n.m('MULTIPLY',n.mr(st,.3,.75),.18-.1*wet))
    wv=n('ShaderNodeTexNoise',{'Vector':ob,'Scale':46.,'Detail':3.}); h=n.m('ADD',n.m('ADD',n.m('MULTIPLY',lon,.55),n.m('MULTIPLY',rin,.9)),n.m('ADD',n.m('MULTIPLY',wv,.12),n.m('MULTIPLY',st,.5)))
    if wet: dr=n('ShaderNodeTexVoronoi',{'Vector':ob,'Scale':34.}); h=n.m('ADD',h,n.m('MULTIPLY',n.ramp((dr,'Distance'),[(0,1.),(.28,0.)]),.8*wet))
    bp=n('ShaderNodeBump',{'Height':h,'Strength':.55,'Distance':.022}); p=n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Metallic':.55,'Roughness':rg,'Normal':bp,'Coat Weight':.9*wet,'Coat Roughness':.06})
    tr=n('ShaderNodeBsdfTranslucent',{'Color':(.75,.55,.35,1)}); p=n('ShaderNodeMixShader',{0:.10,1:p,2:tr})
    if burn:
      # frente de fogo: atributo de objeto "burn" = coordenada x já queimada
      at=n('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='burn'); q=n('ShaderNodeSeparateXYZ',{0:ob}); nz=n('ShaderNodeTexNoise',{'Vector':ob,'Scale':.9,'Detail':9.,'Roughness':.68}); d=n.m('ADD',n.m('SUBTRACT',(q,'X'),(at,'Fac')),n.m('MULTIPLY',n.m('SUBTRACT',nz,.5),5.2))
      hot=n.ramp(n.mr(d,0,1.9),[(0,(1,.62,.22)),(.10,(1,.30,.045)),(.34,(.42,.05,.004)),(1,(0,0,0))]); ms=n.ramp(n.mr(d,0,1.9),[(0,1.),(.12,.62),(.35,.13),(.9,0.)]); em=n('ShaderNodeEmission',{'Color':hot,'Strength':n.m('MULTIPLY',ms,46.)}); ch=n('ShaderNodeBsdfDiffuse',{'Color':(.012,.009,.008,1)})
      p=n('ShaderNodeMixShader',{0:n.ramp(n.mr(d,0,2.6),[(0,1.),(.5,.75),(1,0.)]),1:p,2:ch}); p=n('ShaderNodeAddShader',{0:p,1:em}); p=n('ShaderNodeMixShader',{0:n.m('GREATER_THAN',d,0.),1:n('ShaderNodeBsdfTransparent'),2:p})
    return p
  return mat('casco',b)
def ship(par=None,burn=False,wet=0.,lit=1.,frame=False,name='Hindenburg',letter=True,hull=True,cells=False):
  S=empty('ship',par); S.rotation_mode='XYZ'; R={'root':S}; hm=hull_mat(burn,wet) if hull else None; R['hm']=hm
  al=pbr('duralum',(.62,.63,.65),.32,1.); dark=pbr('escuro',(.03,.03,.035),.45)
  nu,nv=241,36*6+1
  def P(U,V,k=1.):
    a=V*2*pi+pi/36; r=prof(U); fac=(V*36)%1; sag=1-.006*np.sin(pi*fac)-.0045*np.abs(np.sin(pi*15*U))*(U>.05); return XU(U),r*k*sag*np.cos(a),r*k*sag*np.sin(a)
  if hull: R['hull']=grid(nu,nv,lambda U,V:P(1-(1-U)**1.0 if 0 else U**1.25 if 0 else U,V),'casco',hm,S)
  if frame:
    rg=[]; 
    for i in range(1,46): u=i/46; r=float(prof(u))*.985; rg.append([(float(XU(u)),r*cos(a),r*sin(a)) for a in np.linspace(0,2*pi,37)[:-1]])
    R['rings']=tube(rg[::1],.022,al,S,True,1,'aneis'); R['long']=tube([[(float(XU(u)),float(prof(u))*.985*cos(a),float(prof(u))*.985*sin(a)) for u in np.linspace(.004,.995,90)] for a in np.linspace(0,2*pi,37)[:-1]],.017,al,S,False,1,'longarinas')
    sp=[]; 
    for i in range(1,16):
      u=i/15.5; r=float(prof(u))*.97
      for k in range(18): a=k/18*pi; sp.append([(float(XU(u)),r*cos(a),r*sin(a)),(float(XU(u)),-r*cos(a),-r*sin(a))])
    R['spokes']=tube(sp,.005,al,S,False,0,'raios'); R['axis']=tube([(float(XU(.01)),0,0),(float(XU(.99)),0,0)],.05,al,S)
  # lemes: perfil grosso com borda arredondada
  def fin(a,low=False):
    e=empty('fin',S); e.rotation_euler=(a,0,0); n=40; x0=float(XU(.80)); x1=float(XU(.945)); xs=np.linspace(0,1,n); ct=3.15
    def F(U,V):
      s=np.where(V<.5,1,-1); w=np.abs(1-2*np.abs(V-.5)*1.0); W=1-np.abs(2*V-1); ch=U; x=lerp(x0,x1,ch); lead=np.clip(ch/.52,0,1); ht=ct*np.sin(lead*pi/2)**.82*np.where(ch>.9,1-((ch-.9)/.1)**2.2*.28,1); z=1.0+(ht-1.0+.55)*W; z=np.where(ch<=0,1.,z); return x,s*(.14*(1-W**3)+.02)*np.sin(np.clip(ch*1.02,0.02,1)*pi)**.35,z
    o=grid(n,31,F,'leme',R['hm'],e); R.setdefault('fins',[]).append(o); return e
  if hull:
    for a in (0,pi/2,pi,-pi/2): fin(a)
  # janelas do passeio, gôndola, motores
  win=emis('janela',(1,.62,.28),9.*lit) if lit>.02 else pbr('janela',(.02,.03,.04),.08); fr=pbr('moldura',(.25,.25,.26),.4,.8)
  if hull:
    for s in(-1,1):
      for row,an in((0,-.70),(1,-.98)):
        for i in range(12 if row==0 else 9):
          u=.305+i*.0088+(.011 if row else 0); r=float(prof(u))*1.0; a=pi/2+s*(pi/2-an) ; y=s*r*cos(an); z=r*sin(an); q=box(.15,.02,.085,(float(XU(u)),y*1.002,z*1.002),win,S,0); q.rotation_euler=(0,0,0); q.rotation_mode='QUATERNION'; q.rotation_quaternion=Vector((0,s*cos(an),sin(an))).to_track_quat('Y','Z')
          R.setdefault('wins',[]).append(q)
    g=lathe([(0,.62),(.10,.60),(.19,.42),(.215,.1),(.2,-.25),(.11,-.55),(0,-.62)],28,'gondola',al,S,'X'); g.location=(float(XU(.20)),0,-float(prof(.20))-.10); g.scale=(1,1,.95)
    for i in range(7): box(.11,.45,.10,(float(XU(.20))-.36+i*.13,0,g.location.z+.03),win,S,0)
    for u in(.45,.66):
      for s in(-1,1):
        an=-.62 if u<.5 else -.72; r=float(prof(u)); y,z=s*(r+.42)*cos(an),(r+.42)*sin(an); x=float(XU(u)); k=lathe([(0,.52),(.10,.50),(.19,.36),(.215,.1),(.2,-.2),(.13,-.45),(.05,-.55),(0,-.56)],26,'motor',al,S,'X'); k.location=(x,y,z)
        for dx in(-.22,.22): tube([(x+dx,s*r*.98*cos(an),r*.98*sin(an)),(x+dx*.6,y,z)],.018,al,S); tube([(x+dx,s*r*.99*cos(an+.18),r*.99*sin(an+.18)),(x+dx*.6,y,z)],.012,al,S)
        p=empty('helice',S,(x-.60,y,z)); wd=pbr('madeira_h',(.18,.08,.03),.3)
        for b_ in range(4): h=grid(12,5,lambda U,V:(.03*np.sin(V*pi*2)*.3+ (V-.5)*.07*np.cos(1.1-U),(V-.5)*.11*np.sin(1.1-U*.6)*(1-.5*U**4),.02+U*.30),'pa',wd,p); h.rotation_euler=(b_*pi/2,0,0)
        R.setdefault('props',[]).append(p)
    lathe([(0,.16),(.05,.14),(.09,.05),(.16,-.02),(.3,-.1)],24,'bico',al,S,'X').location=(float(XU(0))+.02,0,0)
    if letter:
      red=pbr('vermelho',(.36,.012,.010),.45); bk=pbr('preto',(.018,.018,.02),.5)
      for s in(-1,1):
        for tx,u,sz,an,mm,fo in((name,.205,1.02,.20,red,'as/frak.ttf'),('D-LZ129',.56,.95,-.02,bk,None)):
          t=text(tx,sz,.0,mm,S,fo); t.data.offset=.006; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(t.evaluated_get(dg)); D.objects.remove(t)
          import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.15],cuts=3,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=bm.faces)
          for v in bm.verts:
            x=v.co.x*(-s)*(-1)*(-1) ; x=-s*v.co.x if 0 else (s*-1)*v.co.x; u2=u-(x)/L ; r=float(prof(u2)); aa=an+v.co.y/r; v.co=Vector((float(XU(u2)),s*(r+.012)*cos(aa),(r+.012)*sin(aa)))
          bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mm); link(D.objects.new('letra',me),S); R.setdefault('letters',[]).append(D.objects[-1] if 0 else me)
  if cells:
    R['cells']=[]
    for i in range(16):
      a,b=(i+.06)/16.2,(i+.94)/16.2
      def C(U,V,a=a,b=b): k=np.sin(np.clip(U,.0,1)*pi)**.28; u=lerp(a,b,U); r=np.minimum(prof(u)*.93,prof(np.full_like(u,(a+b)/2))*1.05)*k; return XU(u),r*np.cos(V*2*pi),r*np.sin(V*2*pi)
      R['cells'].append(grid(20,49,C,'celula',None,S))
  return R
def spin(R,f0,f1,w=30.):
  for i,p in enumerate(R.get('props',[])): p.rotation_euler=(i,0,0); key(p,f0,'rotation_euler'); p.rotation_euler=(i+w*(f1-f0)/FPS,0,0); key(p,f1,'rotation_euler'); linear(p)
def curves(o):
  a=o.animation_data.action
  try: return list(a.fcurves)
  except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def linear(o):
  for c in curves(o):
    for k in c.keyframe_points: k.interpolation='LINEAR'
def bake(fn,n,pad=1):
  """fn(t,f) posiciona tudo e devolve [(obj,prop...)]; grava um quadro-chave por quadro"""
  for f in range(-pad,n+pad+1):
    for it in fn(f/FPS,f): key(it[0],f,*it[1:])
def cloudsea(z=-12,size=240,n=700,amp=4.2,seed=3,col=(.86,.87,.9),base=14,loc=(0,0),sss=.35):
  """mar de nuvens: relevo de ruído 'billow' com dispersão interna; barato e com sombra de verdade"""
  a=fbm(n,base,7,seed,.52,True); b=fbm(n,max(3,base//4),3,seed+9); h=np.clip(a*.55+b*.75,-1.6,3); h=np.sign(h)*np.abs(h)**1.15
  fn=lambda U,V:((U-.5)*size+loc[0],(V-.5)*size+loc[1],z+amp*h)
  def bm(n_,m):
    ob=(n_('ShaderNodeTexCoord'),'Object'); q=n_('ShaderNodeTexNoise',{'Vector':ob,'Scale':.9,'Detail':7.,'Roughness':.66}); bp=n_('ShaderNodeBump',{'Height':q,'Strength':.75,'Distance':.9})
    p=n_('ShaderNodeBsdfPrincipled',{'Base Color':(*col,1),'Roughness':1.,'Specular IOR Level':0.,'Subsurface Weight':sss,'Subsurface Radius':(1.6,1.3,1.1),'Subsurface Scale':1.2,'Normal':bp}); t=n_('ShaderNodeBsdfTranslucent',{'Color':(*col,1)}); x=n_('ShaderNodeMixShader',{0:.28,1:p,2:t})
    lw=n_('ShaderNodeLayerWeight',{'Blend':.35,'Normal':bp}); return n_('ShaderNodeMixShader',{0:n_.m('MULTIPLY',(lw,'Facing'),.35),1:x,2:n_('ShaderNodeBsdfTransparent')}) if 0 else x
  return grid(n,n,fn,'nuvens',mat('nuvem',bm))
def cloudvol(size=(60,60,8),loc=(0,0,-12),dens=1.4,scale=.11,cover=.5,step=2.5,seed=0.,det=6.,aniso=.55,col=(1,1,1)):
  def bm(n,m):
    ob=(n('ShaderNodeTexCoord'),'Object'); v=n('ShaderNodeMapping',{'Vector':ob,'Location':(seed,seed*.7,0)}); a=n('ShaderNodeTexNoise',{'Vector':v,'Scale':scale,'Detail':det,'Roughness':.6}); z=n('ShaderNodeSeparateXYZ',{0:ob}); hz=size[2]/2; g=n.ramp(n.mr((z,'Z'),-hz,hz),[(0,.0),(.18,1.),(.55,.72),(1,0.)])
    d=n.mr(n.m('SUBTRACT',n.m('ADD',a,n.m('MULTIPLY',g,.28)),.28),1-cover-.03,1-cover+.10); d=n.m('MULTIPLY',n.m('MULTIPLY',d,dens),n.m('GREATER_THAN',g,.001)); return {'Volume':n('ShaderNodeVolumePrincipled',{'Color':(*col,1),'Density':d,'Anisotropy':aniso})}
  m=mat('vol',bm); m.cycles.volume_step_rate=step if hasattr(m.cycles,'volume_step_rate') else 1; o=box(*size,loc,m,None,0); return o
def jumbo(par=None,loc=(0,0,0),s=1.):
  """747-400 em escala (7,07 u), nariz em +X"""
  J=empty('jumbo',par,loc); J.scale=(s,)*3; w=pbr('branco',(.80,.81,.83),.28,0.,Coat_Weight=.6,Coat_Roughness=.08); gr=pbr('cinza',(.42,.44,.47),.32,.5); bl=pbr('azul',(.02,.07,.22),.3,0.,Coat_Weight=.6); dk=pbr('turb',(.03,.03,.035),.4)
  def F(U,V):
    x=3.4-6.85*U; r=.325*np.clip(1-np.clip(.13-U,0,1)**2/.13**2,0,1)**.55*np.clip(1-np.clip(U-.68,0,1)**1.7/.32**1.7,0.02,1)**.8; a=V*2*pi; hump=.20*np.exp(-((U-.15)/.085)**4)+.05*np.exp(-((U-.3)/.08)**2); z=r*np.sin(a)*(1+np.where(np.sin(a)>0,hump*1.6,0)*np.where(np.abs(np.cos(a))<.95,1,0))+.42*np.clip(U-.68,0,1)**1.5; return x,r*np.cos(a),z
  f=grid(90,49,F,'fuselagem',w,J); 
  def wing(x0,x1,c0,c1,y1,z0,z1,t,m,n=18,vert=False,y0=0.):
    for s_ in((1,) if vert else(-1,1)):
      def W(U,V):
        a=V*2*pi; c=lerp(c0,c1,U)*np.where((~np.array(vert))&(U<.34),1+.35*(1-U/.34),1); xc=.5+.5*np.cos(a); th=t*(1-.6*U)*np.sin(a)*np.sqrt(np.clip(xc,0,1))*1.3*(1.02-xc)**.5; X=lerp(x0,x1,U)-(1-xc)*0-xc*c; Y=lerp(y0,y1,U)*s_; Z=lerp(z0,z1,U); return (X,th,Z+Y*0+lerp(0,y1,U)) if vert else (X,Y,Z+th)
      grid(n,41,W,'asa',m,J)
  wing(1.25,-1.75,1.25,.36,3.22,-.16,.22,.16,gr); wing(-2.45,-3.12,.62,.24,1.10,.12,.24,.07,gr); wing(-2.25,-3.22,.95,.38,1.05,.20,.20,.09,bl,vert=True)
  for s_ in(-1,1):
    for y,x in((1.17,.62),(2.08,-.25)):
      e=lathe([(.0,.18),(.07,.2),(.125,.34),(.14,.33),(.15,.15),(.13,-.2),(.07,-.36),(0,-.42)],24,'turbina',w,J,'X'); e.location=(x,s_*y,-.27+y*.08); d=lathe([(0,.3),(.118,.31)],20,'boca',dk,J,'X'); d.location=e.location
  return J
# ---------- cartões de nuvem e de fogo (renderizados à parte), partículas
def cardmat(name,path,k=1.,seq=None,tint=(1,1,1),fade=False,diff=0.,albk=1.):
  """seq=(n,offset,ciclico). Nuvem: cor direta x alfa. Fogo: emissão pré-multiplicada (gama 2.2, /4)."""
  def b(n,m):
    im=D.images.load(B+path,check_existing=True); uvn=(n('ShaderNodeTexCoord'),'UV')
    if seq:
      im=im.copy(); im.source='SEQUENCE'; im.alpha_mode='CHANNEL_PACKED'
    if seq and 'fumo' not in path:
      w=n.t.nodes.new('ShaderNodeValue'); dv=w.outputs[0].driver_add('default_value').driver; dv.type='SCRIPTED'; dv.expression='frame/30'
      z=n('ShaderNodeTexNoise',{'Vector':n('ShaderNodeVectorMath',{0:uvn,1:n('ShaderNodeCombineXYZ',{1:n.m('MULTIPLY',w,-.55),2:n.m('MULTIPLY',w,.35)})},operation='ADD'),'Scale':9.,'Detail':5.,'Roughness':.62}); uvn=n('ShaderNodeVectorMath',{0:uvn,1:n('ShaderNodeVectorMath',{0:n('ShaderNodeVectorMath',{0:(z,'Color'),1:(.5,.5,.5)},operation='SUBTRACT'),1:(.075,.06,0)},operation='MULTIPLY')},operation='ADD')
    im.colorspace_settings.name='sRGB'; t=n('ShaderNodeTexImage',{'Vector':uvn},extension='CLIP'); t.image=im
    if seq: u=t.image_user; u.frame_duration=seq[0]; u.frame_start=1-seq[1]; u.frame_offset=-1; u.use_cyclic=seq[2]; u.use_auto_refresh=True
    f=(n('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='fade'),'Fac') if fade else 1.
    a=n.m('MULTIPLY',(t,'Alpha'),f) if fade else (t,'Alpha'); c=n('ShaderNodeVectorMath',{0:t,1:tint},operation='MULTIPLY')
    if seq and 'fumo' not in path:
      xy=n('ShaderNodeSeparateXYZ',{0:(n('ShaderNodeTexCoord'),'UV')}); ed=n.m('MULTIPLY',n.m('MULTIPLY',n.mr((xy,'X'),.0,.22 if 'bola' in path else .26),n.mr((xy,'X'),1.,.78 if 'bola' in path else .74)),n.mr((xy,'Y'),1.,.80)); a=n.m('MULTIPLY',a,ed)
      sp_=n('ShaderNodeSeparateColor',{0:t}); z2=n('ShaderNodeTexNoise',{'Vector':uvn,'Scale':26.,'Detail':6.,'Roughness':.68}); R_=n.m('MULTIPLY',(sp_,0),n.mr(z2,.28,.72,.62,1.38))
      rp=n.ramp(n.m('POWER',R_,.5),[(0,(0,0,0)),(.12,(.006,.005,.005)),(.26,(.040,.006,.002)),(.38,(.17,.026,.002)),(.50,(.42,.10,.006)),(.62,(.66,.235,.018)),(.76,(.86,.46,.06)),(.92,(1,.74,.20))]); mixc=n('ShaderNodeVectorMath',{0:rp,1:tuple(.50*q for q in tint)},operation='MULTIPLY')
      c=n('ShaderNodeVectorMath',{0:mixc,1:n('ShaderNodeCombineXYZ',{0:ed,1:ed,2:ed})},operation='MULTIPLY')
    if seq: return n('ShaderNodeAddShader',{0:n('ShaderNodeEmission',{'Color':c,'Strength':n.m('MULTIPLY',f,4*k) if fade else 4*k}),1:n('ShaderNodeBsdfTransparent',{'Color':n('ShaderNodeCombineColor',{i:n.m('SUBTRACT',1.,n.m('MULTIPLY',a,albk)) for i in range(3)})})})
    e=n('ShaderNodeEmission',{'Color':c,'Strength':2.2*k})
    if diff: e=n('ShaderNodeMixShader',{0:diff,1:e,2:n('ShaderNodeBsdfDiffuse',{'Color':c})})
    return n('ShaderNodeMixShader',{0:a,1:n('ShaderNodeBsdfTransparent'),2:e})
  m=mat(name,b); return m
def card(w,h,m,loc=(0,0,0),anchor=.5,shadow=False,flip=False,lightit=False):
  s_=-1 if flip else 1; o=mesh('cartao',[(-w/2*s_,-h*anchor,0),(w/2*s_,-h*anchor,0),(w/2*s_,h*(1-anchor),0),(-w/2*s_,h*(1-anchor),0)],[(0,1,2,3)],m,False); l=o.data.uv_layers.new()
  for i,u in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=u
  o.location=loc; o['fade']=1.; o.visible_shadow=shadow; o.visible_diffuse=lightit; o.visible_glossy=True; o.rotation_mode='QUATERNION'; return o
def face(o,cam,up=(0,0,1)):
  z=(Vector(cam)-o.location).normalized(); u=Vector(up); x=u.cross(z).normalized(); y=z.cross(x); o.rotation_quaternion=Matrix((x,y,z)).transposed().to_quaternion()
HAND=[]
def onframe(fn):
  HAND.append(fn)
  def h(sc,dg=None): fn((sc.frame_current+sc.frame_subframe)/FPS)
  bpy.app.handlers.frame_change_post.append(h)
def parts(fn,m,name='part',mn=1.):
  """fn(t)->(P[N,3],V[N,3],r[N],heat[N]). Octaedros esticados pela velocidade (rastro de movimento)."""
  P,V,r,h=fn(0.); n=len(P); base=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); F=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); o=mesh(name,np.zeros((n*6,3)),(F[None]+np.arange(n)[:,None,None]*6).reshape(-1,3),m,True); at=o.data.attributes.new('heat','FLOAT','POINT'); o.visible_shadow=False
  def up(t):
    P,V,r,h=fn(t); v=V*.5/FPS; s=np.linalg.norm(v,axis=1,keepdims=True); d=np.where(s>1e-6,v/np.maximum(s,1e-9),[0,0,1.]); a=np.cross(d,[.3,.5,.81]); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; b=np.cross(d,a); R=r[:,None]; L_=R+s*.5
    Q=np.stack([P+a*R,P-a*R,P+b*R,P-b*R,P+d*L_,P-d*L_],1).reshape(-1,3); o.data.vertices.foreach_set('co',Q.astype('f4').ravel()); at.data.foreach_set('value',np.repeat(h,6).astype('f4')); o.data.update()
  onframe(up); up(0.); return o
def embermat(k=60.): return mat('brasa',lambda n,m:n('ShaderNodeEmission',{'Color':n.ramp((n('ShaderNodeAttribute',attribute_name='heat'),'Fac'),[(0,(.25,.02,0)),(.4,(1,.16,.01)),(1,(1,.46,.09))]),'Strength':n.m('MULTIPLY',n.m('POWER',(n('ShaderNodeAttribute',attribute_name='heat'),'Fac'),1.5),k*.16)}))
def embers(n,src,vel,life=(1.,2.5),r=(.01,.03),turb=1.,seed=0,t0=0.,t1=1e9,k=60.,drag=.0,acc=(0,0,0)):
  """src(rng,N,tb)->posições iniciais; vel -> vel. médias (vetor) e dispersão"""
  g=np.random.default_rng(seed); lf=g.uniform(*life,n); ph=g.uniform(0,1,n); rr=g.uniform(*r,n); sd=g.standard_normal((n,3)); q=g.uniform(0,6.28,(n,6)); A=np.array(acc,float)
  def fn(t):
    c=np.floor(t/lf+ph); tb=(c-ph)*lf; age=t-tb; P0=src(np.random.default_rng(seed+1),n,tb,c); v=np.array(vel[0])+sd*np.array(vel[1]); W=turb*np.stack([np.sin(q[:,i]+age*(2.1+q[:,i+3]*.5)) for i in range(3)],1); W2=turb*np.stack([np.cos(q[:,i]+age*(2.1+q[:,i+3]*.5)) for i in range(3)],1)*2.4*.35; P=P0+v*age[:,None]+.5*A*age[:,None]**2+W*age[:,None]*.35; u=age/lf; on=(tb>=t0)&(tb<=t1); h=np.where(on,np.clip(1.15*(1-u),0,1)*(.6+.4*np.sin(age*23+q[:,0]*3)),0); return P,v+W2+A*age[:,None],rr*np.where(on,np.clip(1.3-u,0,1),0),h
  return parts(fn,embermat(k))
def wirearc(m,r=.01,n=3,pts=26):
  c=D.curves.new('arco','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=1; c.materials.append(m); o=link(D.objects.new('arco',c)); o.visible_shadow=False
  for _ in range(n): c.splines.new('POLY').points.add(pts-1)
  def setp(t,A,Bp,amp,on=1.,seed=0,bow=(0,0,0)):
    st=int(t*24); 
    for j,sp in enumerate(c.splines):
      g=np.random.default_rng(st*31+j*7+seed); k=np.linspace(0,1,pts); a=np.array(A,float); b=np.array(Bp,float)+(g.normal(0,amp*.9,3) if j else 0); w=np.zeros((pts,3))
      for lv in(3,6,12,24): x=np.linspace(0,1,lv+1); y=g.normal(0,amp/lv**.85*1.4,(lv+1,3)); w+=np.stack([np.interp(k,x,y[:,i]) for i in range(3)],1)
      q=a+(b-a)*k[:,None]+w*np.sin(k*pi)[:,None]**.6+np.array(bow)*np.sin(k*pi)[:,None]; rr=(1. if j==0 else .45)*on
      for i,p in enumerate(sp.points): p.co=(*q[i],1); p.radius=rr*(.6+.4*sin(i*1.7+st))
  return o,setp
def sunaz(f):
  """direção do ponto mais claro do HDRI"""
  i=img(f'as/hdri/{f}.hdr','Linear Rec.709'); w,h=i.size; a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[...,:3].sum(-1); q=np.unravel_index(a[::4,::4].argmax(),a[::4,::4].shape); v=(q[0]*4+.5)/h; u=(q[1]*4+.5)/w; ph=(.5-u)*2*pi+pi*0; el=(v-.5)*pi; return -( (u-.5)*2*pi),el
def fogmat(nfac,surf,col,d0,d1,mx=.9):
  vd=(nfac('ShaderNodeCameraData'),'View Distance'); return nfac('ShaderNodeMixShader',{0:nfac.mr(vd,d0,d1,0,mx),1:surf,2:nfac('ShaderNodeEmission',{'Color':(*col,1),'Strength':1.})})
