from lib import *; import json
TM=json.load(open(B+'timing2.json')); S=lambda k:TM[k]['s']; E=lambda k:TM[k]['e']
def W(k,w,end=0):
  for x in TM[k]['w']:
    if x[0].lower().strip('-.,').startswith(w): return x[1+end]
  raise KeyError((k,w))
FG,FN=('as/fx/fogo',120) if os.path.exists(B+'as/fx/fogo/0119.png') else ('as/fx/fogo_p',60); BG='as/fx/bola' if os.path.exists(B+'as/fx/bola/0104.png') else 'as/fx/bola_p'
IGN=E('k2')+1.05
CUT=dict(A=0,C=S('c')-.25,D=S('d')-.25,E=S('e')-.25,P=W('e','até')-.12,F=S('f')-.22,G=S('g')-.2,H=S('h')-.25,I=S('i')-.3,J=S('j')-.25,J2=W('j','passar',1)+.12,K=S('k')-.25,B=IGN,X=IGN+3.0,L=S('l')-.1,M=S('m')-.3,N=S('n')-.2,O=S('o')-.25,S=S('p')-.3,T=S('p2')-.3,Q=S('q')-.3,R=S('r')-.3,Z=TM['dur'])
O_=list(CUT); N_=lambda k:int(round((CUT[O_[O_.index(k)+1]]-CUT[k])*30))+14   # 14 quadros de sobra para fusão
rel=lambda k,t:t-CUT[k]
def sun(az,el,e=4.,col=(1,.78,.55),ang=.012): d=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el))); return light('SUN',d*100,(0,0,0),e,col,ang)
def seamat(col=(.006,.016,.03),sc=.5,rough=.22): return mat('mar',lambda n,m:n('ShaderNodeBsdfPrincipled',{'Base Color':(*col,1),'Roughness':rough,'Normal':n('ShaderNodeBump',{'Height':n('ShaderNodeTexNoise',{'Vector':(n('ShaderNodeTexCoord'),'Object'),'Scale':sc,'Detail':9.,'Roughness':.62}),'Strength':.5,'Distance':.5})}))
def setburn(R,t,x,bits=True):
  f=t
  for o in [R['hull'],*R['fins']]: o['burn']=x; o.keyframe_insert('["burn"]',frame=f)
def hidebits(R,xf,n):
  """esconde letras/janelas/motores quando a frente de fogo passa"""
  for o in list(R['root'].children_recursive):
    if o.name.split('.')[0] in('letra','box','gondola','motor','pa','bico','t','helice') and o.type in('MESH','CURVE'):
      me=o; wx=(R['root'].matrix_world.inverted()@o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8)).x; on=None
      for f in range(-1,n+2):
        v=xf(f/30)>wx-.5
        if v!=on: o.hide_render=v; o.keyframe_insert('hide_render',frame=f); on=v
# ------------------------------------------------------------ A: três Jumbos e o fogo
def s_A(pct,spp):
  n=N_('A'); s=reset(pct=pct,spp=spp or 14,exp=-.1); hdri('belfast_sunset_puresky',.28,tint=(.62,.82,1.35)); R=ship(burn=True,frame=True,lit=.0); r=R['root']; sea=grid(2,2,lambda U,V:((U-.5)*900,(V-.5)*900,-60+0*U),'mar',seamat()); sun(.55,.62,5.2,(1,.80,.60))
  c0=card(74,140,cardmat('c0','as/cl/top0.png',.62,diff=.55),(0,0,-17)); c1=card(74,140,cardmat('c1','as/cl/top0.png',.62,diff=.55),(0,140,-17)); c1.scale.y=-1; c0.visible_diffuse=c1.visible_diffuse=True; w1=card(34,20,cardmat('w1','as/cl/side1.png',.9),(0,0,22)); w2=card(40,24,cardmat('w2','as/cl/side4.png',.9),(0,0,25)); 
  J=[jumbo() for _ in range(3)]; tj=[W('a','três')-.55,W('a','aviões')-.35,W('a','jumbo')-.15]; bb=W('b','desap')-.25; be=W('b','segundos',1)-.1
  xf=lambda t: lerp(-15.5,13.2,ss(0,1,(t-bb)/(be-bb))*.35+.65*cl((t-bb)/(be-bb))) if t>bb else -18.
  c=camera(50); fl=[card(8.2,11.5,cardmat(f'f{i}',f'{FG}/0000.png',1.5,(FN,i*29,True),fade=True),(0,0,2.4),.06) for i in range(5)]; lg=[light('POINT',(0,0,4),None,0,(1,.42,.12),.8) for _ in range(3)]
  def fn(t,f):
    out=[]; r.rotation_euler=(.10*sin(t*.7)-.42,.0,pi/2+.012*sin(t*.9)); r.location=(-3.7+.10*sin(t*.8),.9+.25*sin(t*.5),.15*sin(t*1.1)); out.append((r,'location','rotation_euler'))
    for i,j in enumerate(J):
      k=back((t-tj[i])/1.15,1.1); z=cl((t-tj[i])/1.15); ou=eio((t-bb+.15-i*.07)/1.15); y=8.55-8.15*i; j.location=(3.7+(1-k)*5+ou*13+.08*sin(t*1.3+i*2),y-26*(1-k)+ou*5+.12*sin(t*.9+i),.3+.12*sin(t*1.7+i)-ou*3+(1-k)*2); j.rotation_euler=(.35*(1-k)+.03*sin(t*1.4+i)+ou*.75,-.06*(1-k),pi/2+.18*(1-k)-ou*.5); out.append((j,'location','rotation_euler'))
    if t<.0: pass
    d=t*7.5
    for q,b in((c0,0),(c1,140)): q.location.y=b-d-8; out.append((q,'location'))
    w1.location=(-7-3*t,9-46*t,20); w2.location=(24,72-22*t,23); out+=[(w1,'location'),(w2,'location')]
    p=eo(t/3.2); q=ss(bb,be,t); cam=Vector((lerp(-11,-6,p)+q*3,lerp(-15,-11,p),lerp(44,49.5,p)-q*5))+shake(t,.05+.10*q,1.2); look(c,cam,(lerp(-.6,-.1,p)-q*2.1,0,0),lerp(.05,0,p)); out.append((c,'location','rotation_quaternion'))
    x=xf(t); setburn(R,f,x); M=r.matrix_basis; on=ss(bb,bb+.25,t)*(1-ss(be-.1,be+.5,t))
    for i,q in enumerate(fl):
      g=x+(.3 if i%2 else -1.2)-.9*(i//2); u=cl((12.25*.84-g)/24.5); rad=float(prof(u)); q.location=M@Vector((g,(i-2)*.52*rad,1.05*rad+.2)); q.scale=(1+.15*(i%3),)*3; q['fade']=float(on*(1 if i<3 else .75)); face(q,cam,(.12*(i-2),-1,.25)); out.append((q,'location','rotation_quaternion','scale','["fade"]'))
    for i,l in enumerate(lg): l.location=M@Vector((x-i*1.5,(i-1)*3.2,3.4)); l.data.energy=on*5200*(.8+.25*sin(t*31+i*2)+.15*sin(t*53+i)); l.data.keyframe_insert('energy',frame=f); out.append((l,'location'))
    return out
  bpy.context.view_layer.update(); hidebits(R,xf,n); bake(fn,n)
  def src(g,N,tb,cy): a=g.uniform(0,6.28,N); x=np.array([xf(v) for v in tb]); rad=prof(np.clip((10.29-x)/24.5,0,1)); return np.stack([-3.7-rad*np.cos(a)*.9,x+.9+g.normal(0,.7,N),rad*np.sin(a)*.9+.3],1)
  embers(900,src,((0,-7,2.),(1.5,2.5,1.5)),(.4,1.5),(.018,.055),2.2,1,bb,be,90.); return s,n
# ------------------------------------------------------------ C: revelação ao pôr do sol
def clouds(defs,k=1.,tint=(1,1,1),tag='side'):
  o=[]
  for i,(j,x,y,z,w,fl) in enumerate(defs): o.append(card(w,w*.6,cardmat(f'cl{i}',f'as/cl/{tag}{j}.png',k,tint=tint),(x,y,z),flip=fl))
  return o
def s_C(pct,spp):
  n=N_('C'); s=reset(pct=pct,spp=spp or 14,exp=-.35); H='belfast_sunset_puresky'; az,el=sunaz(H); hdri(H,.62,rot=0,tint=(1.15,.86,.72),sat=1.35); R=ship(lit=1.2); r=R['root']; spin(R,-2,n+2,26); sun(az,max(el,.06)+.05,6.5,(1,.52,.24),.02)
  # câmera olha para perto do sol: contraluz
  f=Vector((cos(az),sin(az),0)); rt=Vector((f.y,-f.x,0)); P=lambda a,b,z:f*a+rt*b+Vector((0,0,z)); c=camera(36); light('AREA',P(-34,-16,-6),(0,0,0),5200,(.55,.66,1.),26)
  cs=clouds([(0,*P(120,-46,-14),95,0),(3,*P(150,40,-4),120,0),(4,*P(90,22,-19),70,1),(5,*P(70,-24,-17),62,0),(1,*P(48,16,-15),44,0),(2,*P(-9,-12,-9),22,1),(0,*P(-16,12,-8),17,0),(5,*P(-2,15,-12),26,1)],.95,(1.0,.66,.50)); base=[q.location.copy() for q in cs]
  def fn(t,fr):
    k=t/(n/30); out=[]; r.location=P(6+1.0*sin(t*.5),lerp(-9.5,3.6,eo(k*.9)*.72+k*.28),lerp(-1.0,1.3,ss(0,1,k))+.12*sin(t*1.2)); ang=math.atan2(rt.y,rt.x); r.rotation_euler=(.03*sin(t*.8),-.045+.012*sin(t*.7),ang-.62+.16*k); cam=P(lerp(-21,-25.5,eo(k)),lerp(6.5,2.5,ss(0,1,k)),lerp(-4.2,-2.6,k))+shake(t,.05); look(c,cam,P(6,lerp(.5,.6,k),lerp(.6,1.9,k)),.02*sin(t*.6)); out+=[(r,'location','rotation_euler'),(c,'location','rotation_quaternion')]
    for i,q in enumerate(cs): sp=(.25,.2,.4,.6,1.,3.4,5.2,2.6)[i]; q.location=base[i]-rt*(sp*t*1.0); face(q,cam); out.append((q,'location','rotation_quaternion'))
    return out
  bake(fn,n); return s,n
# ------------------------------------------------------------ D: globo
def s_D(pct,spp):
  n=N_('D'); s=reset(pct=pct,spp=spp or 14,exp=.1); world((.002,.003,.006),1.); im=lambda f,cs='sRGB':img('as/npm/package/example/img/'+f,cs)
  def em(n_,m):
    u=(n_('ShaderNodeTexCoord'),'UV'); d=n_('ShaderNodeTexImage',{'Vector':u},image=im('earth-blue-marble.jpg')); w=n_('ShaderNodeTexImage',{'Vector':u},image=im('earth-water.png','Non-Color')); h=n_('ShaderNodeTexImage',{'Vector':u},image=im('earth-topology.png','Non-Color')); ni=n_('ShaderNodeTexImage',{'Vector':u},image=im('earth-night.jpg'))
    hs=n_('ShaderNodeHueSaturation',{'Color':d,'Saturation':.95,'Value':1.5}); p=n_('ShaderNodeBsdfPrincipled',{'Base Color':hs,'Roughness':n_.mr(w,0,1,.85,.30),'Normal':n_('ShaderNodeBump',{'Height':h,'Strength':.9,'Distance':.06})}); return n_('ShaderNodeAddShader',{0:p,1:n_('ShaderNodeEmission',{'Color':ni,'Strength':.55})}) if 0 else p
  Rr=5.; X=empty('terra')
  def sp(U,V,r=Rr): la=(V-.5)*pi; lo=(U-.5)*2*pi; return r*np.cos(la)*np.cos(lo),r*np.cos(la)*np.sin(lo),r*np.sin(la)
  grid(193,97,sp,'terra',mat('terra',em),X)
  grid(193,97,lambda U,V:sp(U,V,5.045),'nuvens',mat('nuv',lambda q,m:q('ShaderNodeMixShader',{0:q.m('MULTIPLY',q.ramp(q('ShaderNodeTexNoise',{'Vector':q('ShaderNodeMapping',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':(1,1,2.1)}),'Scale':.75,'Detail':12.,'Roughness':.66,'Distortion':.5}),[(.50,0.),(.72,1.)]),.8),1:q('ShaderNodeBsdfTransparent'),2:q('ShaderNodeBsdfDiffuse',{'Color':(.9,.9,.92,1)})})),X)
  at=grid(129,65,lambda U,V:sp(U,V,5.32),'atm',mat('atm',lambda q,m:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfTransparent'),1:q('ShaderNodeEmission',{'Color':(.22,.46,1,1),'Strength':q.m('MULTIPLY',q.ramp(q.m('ABSOLUTE',(lambda g:q('ShaderNodeVectorMath',{0:(g,'Normal'),1:(g,'Incoming')},operation='DOT_PRODUCT'))(q('ShaderNodeNewGeometry'))),[(0,0.),(.20,.30),(.36,1.),(.40,.0)]) if 0 else q.ramp(q('ShaderNodeLayerWeight',{'Blend':.5}).outputs and (q('ShaderNodeLayerWeight',{'Blend':.5}),'Facing'),[(0,0.),(.55,.02),(.66,.35),(.80,.10),(1,0.)]),1.7)})})),X); at.visible_shadow=False
  L_=lambda la,lo,r=Rr:Vector((r*cos(la)*cos(lo),r*cos(la)*sin(lo),r*sin(la))); ra=pi/180; A=L_(50*ra,8.6*ra).normalized(); Q=L_(-22.9*ra,-43.2*ra).normalized(); om=A.angle(Q); sl=lambda k:(A*sin((1-k)*om)+Q*sin(k*om))/sin(om); side=A.cross(Q).normalized()
  arcp=lambda k:sl(k)*(Rr*(1.012+.17*sin(pi*k)))+side*(-.42*sin(pi*k))*Rr*.3
  gold=emis('ouro',(1,.55,.18),26); tb=tube([arcp(k) for k in np.linspace(0,1,120)],.022,gold); tb.visible_shadow=False; t0,t1=rel('D',W('d','europa')-.1),rel('D',W('d','janeiro')+.45)
  def ring(P,m): e=empty('p',None,P*Rr*1.008); e.rotation_euler=P.to_track_quat('Z','Y').to_euler(); q=lathe([(.085,0),(.105,.0)],40,'an',m,e); lathe([(0,.0),(.036,.001)],24,'pt',m,e); return e
  r1=ring(A,gold); r2=ring(Q,gold); hd=lathe([(0,.07),(.05,.05),(.07,0),(.05,-.05),(0,-.07)],16,'cab',emis('cab',(1,.8,.5),90)); pl=light('POINT',(0,0,0),None,160,(1,.6,.25),.1); K=sun(-.95,.30,4.8,(1,.93,.85),.02); sun(-2.4,.1,.9,(.35,.5,1.),.1); sh=ship(lit=.0,letter=False)['root']; sh.scale=(.034,)*3; c=camera(40,3.2)
  def fn(t,f):
    k=eio((t-t0)/(t1-t0)); h=arcp(k); hd.location=h; pl.location=h*1.02; tb.data.bevel_factor_end=max(.0005,k); tb.data.keyframe_insert('bevel_factor_end',frame=f); g=arcp(min(1,k+.01))-arcp(max(0,k-.01)); sh.location=h*1.035; x=g.normalized(); z=h.normalized(); y=z.cross(x).normalized(); z=x.cross(y); sh.rotation_mode='QUATERNION'; sh.rotation_quaternion=Matrix((x,y,z)).transposed().to_quaternion(); hd.scale=(.01,)*3 if 0 else (.6+.1*sin(t*9),)*3
    for e,t_ in((r1,t0),(r2,t1-.1)): e.scale=(max(.001,back((t-t_)/.5,2.2)),)*3
    q=eio((t-t0+.35)/(t1-t0+.55)); d=(sl(lerp(.02,.93,q))+side*lerp(.35,-.18,q)).normalized(); cam=d*lerp(15.,10.2,q)+shake(t,.012); up=l3((0,0,1),-(Q-A).normalized(),0); z=-(Vector(d)*lerp(1.2,3.6,q)-cam).normalized(); x_=Vector((0,0,1)).cross(z).normalized(); c.location=cam; c.rotation_mode='QUATERNION'; c.rotation_quaternion=Matrix((x_,z.cross(x_),z)).transposed().to_quaternion()@Euler((0,0,lerp(-.25,.12,q))).to_quaternion(); c.data.dof.focus_distance=(cam-h).length; c.data.dof.keyframe_insert('focus_distance',frame=f); return [(c,'location','rotation_quaternion'),(hd,'location','scale'),(pl,'location'),(sh,'location','rotation_quaternion'),(r1,'scale'),(r2,'scale')]
  bake(fn,n); g=np.random.default_rng(1); st=g.standard_normal((1400,3)); st=st/np.linalg.norm(st,axis=1,keepdims=True)*300; parts(lambda t:(st,st*0,np.full(1400,.0)+g.uniform(.1,.1)*np.random.default_rng(2).uniform(1,4,1400),np.ones(1400)),emis('est',(.8,.88,1),1.3),'estrelas'); return s,n
# ------------------------------------------------------------ E: salão de jantar
def cena_salao():
  wal=tex('nogueira','european_walnut_veneer_05',.5,tint=(.9,.72,.58),rough=(.25,.6),coat=.25,bump=.2); flo=tex('piso','wood_floor',.5,tint=(.5,.36,.28),rough=(.15,.5),coat=.3); cream=pbr('creme',(.62,.55,.44),.7); alu=pbr('alum',(.72,.73,.75),.28,1.); lin=tex('linho','rough_linen',1.4,tint=(1.25,1.2,1.1),rough=(.7,1),obj=True); gl=mat('vidro',lambda n,m:n('ShaderNodeMixShader',{0:n.m('ADD',.04,n.m('MULTIPLY',(n('ShaderNodeLayerWeight',{'Blend':.3}),'Fresnel'),.6)),1:n('ShaderNodeBsdfTransparent',{'Color':(.97,.98,1,1)}),2:n('ShaderNodeBsdfGlossy',{'Roughness':.03})}))
  box(6,18,.1,(0,4,-.05),flo); box(6,18,.1,(0,4,2.75),cream); box(.12,18,3,(-2.9,4,1.3),wal); box(6,.12,3,(0,8.6,1.3),wal); [box(.06,.05,2.6,(-2.6+i*.75,8.5,1.35),alu) for i in range(7)]; [light('POINT',(-2.55,y_,1.9),None,16,(1,.56,.26),.08) for y_ in(1,4,7)]
  box(.14,18,.95,(2.15,4,.42),wal,rot=(0,.5*0,0)); box(.3,18,.05,(2.05,4,.92),alu)   # parapeito
  for i in range(13): o=box(.07,.09,2.2,(2.62,-4+i*1.45,1.85),alu); o.rotation_euler=(0,.52,0)
  box(.12,18,.12,(3.08,4,2.68),alu); box(.6,18,.14,(2.0,4,2.66),wal)
  tc=model('round_wooden_table_01'); ch=model('GreenChair_01'); va=model('ceramic_vase_02'); wi=model('wine_bottles_01')
  for o in(tc,ch,va,wi): o.location=(0,-60,0)
  def cloth(x,y):
    n=121; 
    def F(U,V): r=U*.98; a=V*2*pi; rr=np.minimum(r,.56); dr=np.clip(r-.56,0,1); w=.055*np.sin(a*9+.6*np.sin(a*3))*np.clip(dr/.3,0,1); R=rr+.05*np.sin(np.clip(dr/.06,0,1)*pi/2)+w+dr*.10; return x+R*np.cos(a),y+R*np.sin(a),.775-np.clip(dr-.03,0,1)
    grid(50,361,F,'toalha',lin)
  glass=[(0,0),(.035,.0),(.036,.003),(.006,.008),(.005,.085),(.02,.10),(.038,.135),(.036,.19),(.034,.19),(.036,.136),(.018,.103),(0,.098)]; wine=pbr('vinho',(.16,.005,.012),.05,0.,Transmission_Weight=.6)
  por=pbr('porcelana',(.85,.83,.79),.12,0.,Coat_Weight=1.); gold=pbr('dour',(.9,.62,.25),.2,1.); shade=mat('cupula',lambda n,m:n('ShaderNodeAddShader',{0:n('ShaderNodeBsdfTranslucent',{'Color':(.9,.7,.45,1)}),1:n('ShaderNodeEmission',{'Color':(1,.55,.22,1),'Strength':2.6})}))
  for i,(x,y) in enumerate(((.75,.2),(.75,3.4),(.75,6.6),(-1.5,1.9),(-1.5,5.1))):
    cloth(x,y); g=np.random.default_rng(i)
    for a in(.1,pi+.1) if i!=0 else (pi/2+.5,-pi/2-.25): dup(ch,None,(x+1.02*cos(a),y+1.02*sin(a),0),a+pi/2+pi*0)
    for a in(0.,pi):
      px,py=x+.36*cos(a+1.4),y+.36*sin(a+1.4); p=lathe([(0,.0),(.09,.002),(.135,.018),(.132,.022),(.088,.008),(0,.007)],48,'prato',por); p.location=(px,py,.778); q=lathe([(.126,.0205),(.131,.0225)],48,'fio',gold); q.location=p.location
      for k_,w_ in((.16,gl),(.24,gl)): h=lathe(glass,32,'taca',w_); h.location=(px+.17*cos(a+k_*6),py+.12*sin(a+k_*9)*(1 if a else -1),.778); v=lathe([(0,.101),(.018,.104),(.0355,.136),(.0352,.150),(0,.150)],28,'vin',wine); v.location=h.location
      for d_ in(-.17,.17): o=box(.012,.19,.004,(px+d_,py,.781),alu,bev=.002)
    st=lathe([(0,0),(.055,.0),(.05,.012),(.01,.02),(.008,.2),(0,.2)],28,'pe',gold); st.location=(x,y+.05,.778); sh=lathe([(.085,.17),(.05,.29)],32,'cup',shade); sh.location=(x,y+.05,.778); light('POINT',(x,y+.05,1.02),None,5.5,(1,.55,.25),.03)
  return dict(gl=gl,alu=alu,wal=wal)
def s_E(pct,spp):
  n=N_('E'); s=reset(pct=pct,spp=spp or 20,exp=.75); H='belfast_sunset_puresky'; az,el=sunaz(H); hdri(H,.9,rot=-az+.55,tint=(1.1,.9,.8)); cena_salao(); d=Vector((cos(-.55+.0),sin(.55)*1.0,.30)); light('SUN',d*50,(0,0,0),9.,(1,.58,.30),.012); light('AREA',(5,4,3.2),(0,4,1),160,(1,.78,.62),9); c=camera(24,4.)
  for i in range(3): o=card(60,36,cardmat(f'c{i}',f'as/cl/side{(0,3,5)[i]}.png',1.1,tint=(1,.72,.58)),(70,-10+i*34,-22)); face(o,(0,0,0))
  def fn(t,f): k=t/(n/30); look(c,l3((-.55,-2.1,1.42),(-.30,-.75,1.32),eo(k)*.6+k*.4)+shake(t,.006),l3((1.35,3,.86),(1.05,3.2,.86),k),.01*sin(t)); c.data.dof.focus_distance=lerp(2.7,1.75,k); c.data.dof.keyframe_insert('focus_distance',frame=f); return [(c,'location','rotation_quaternion')]
  bake(fn,n); g=np.random.default_rng(0); P0=g.uniform((-1.5,-1,.4),(2.,6,2.5),(260,3)); parts(lambda t:(P0+.05*np.sin(P0*9+t*.6),P0*0,np.full(260,.0022),np.ones(260)),pbr('po',(1,.9,.75),.6),'poeira'); return s,n
# ------------------------------------------------------------ P: piano de alumínio
def s_P(pct,spp):
  n=N_('P'); s=reset(pct=pct,spp=spp or 18,exp=.15); H='belfast_sunset_puresky'; az,_=sunaz(H); hdri(H,.5,rot=-az+2.2,tint=(1.1,.85,.7)); brush=mat('escov',lambda n_,m:n_('ShaderNodeBsdfPrincipled',{'Base Color':(.80,.80,.82,1),'Metallic':1.,'Roughness':n_.mr(n_('ShaderNodeTexNoise',{'Vector':n_('ShaderNodeMapping',{'Vector':(n_('ShaderNodeTexCoord'),'Object'),'Scale':(3.,260.,260.)}),'Detail':3.}),.3,.7,.20,.38),'Anisotropic':.5})); iv=pbr('marfim',(.86,.83,.76),.16,0.,Coat_Weight=.8,Subsurface_Weight=.1); eb=pbr('ebano',(.012,.011,.011),.14,0.,Coat_Weight=1.); felt=pbr('feltro',(.25,.01,.015),.95)
  W_=.235; wk=[]; 
  for i in range(-12,17): wk.append(box(W_*.96,1.5,.22,(i*W_,0,0),iv,bev=.018))
  bk=[box(W_*.56,.95,.24,((i+.5)*W_,.30,.17),eb,bev=.03) for i in range(-12,16) if (i%7) in(0,1,3,4,5)]
  box(8,.06,.1,(0,.80,.14),felt); box(8,.3,1.5,(0,1.0,.72),brush,bev=.06); box(8,1.3,.1,(0,1.5,1.5),brush,bev=.05); box(8,.35,.34,(0,-.98,-.12),brush,bev=.08); box(8,3,.1,(0,0,-.4),pbr('e',(.02,.02,.02),.5)); text('BLÜTHNER',.16,.004,pbr('pr',(.05,.04,.03),.4),None,'as/fig.ttf',(1.1,.845,.78),(pi/2,0,0))
  light('AREA',(-4,-1.5,3.2),(0,.2,0),240,(1,.60,.32),1.1); light('AREA',(5,2.5,4),(0,0,0),120,(.5,.65,1),2.5); c=camera(50,2.2)
  seq=[(-1,0.),(1,.13),(3,.26),(6,.40),(8,.56),(10,.74)]
  def fn(t,f):
    k=t/(n/30); out=[(c,'location','rotation_quaternion')]; look(c,l3((-2.7,-3.4,1.9),(-.5,-3.3,1.5),k)+shake(t,.008),l3((-.2,.1,.2),(1.1,.15,.25),k),-.06); c.data.dof.focus_distance=lerp(3.9,3.7,k); c.data.dof.keyframe_insert('focus_distance',frame=f)
    for i,t0 in seq: u=t-.12-t0; p=ss(0,.05,u)*(1-.75*ss(.35,.6,u)); o=wk[i+12]; o.rotation_euler=(.055*p,0,0); o.location.z=-.045*p; out.append((o,'location','rotation_euler'))
    return out
  bake(fn,n); return s,n
# ------------------------------------------------------------ F: sala de fumantes
def s_F(pct,spp):
  n=N_('F'); s=reset(pct=pct,spp=spp or 20,exp=.1); world((.01,.008,.007),1.); wal=tex('nog','european_walnut_veneer_05',.35,tint=(.55,.42,.34),rough=(.1,.35),coat=.6); brs=pbr('latao',(.85,.58,.25),.22,1.)
  box(12,12,.3,(0,0,-.15),wal); lathe([(0,.02),(.95,.03),(1.15,.10),(1.42,.42),(1.50,.44),(1.52,.38),(1.25,.05),(1.0,0),(0,0)],96,'cinzeiro',brs); ash=mat('cinza',lambda q,m:q('ShaderNodeBsdfPrincipled',{'Base Color':q.ramp(q('ShaderNodeTexNoise',{'Scale':30.,'Detail':6.}),[(.3,.06),(.7,.5)]),'Roughness':1.,'Normal':q('ShaderNodeBump',{'Height':q('ShaderNodeTexNoise',{'Scale':38.,'Detail':8.}),'Distance':.05})}))
  pap=mat('papel',lambda q,m:q('ShaderNodeBsdfPrincipled',{'Base Color':(.82,.80,.76,1),'Roughness':.8,'Subsurface Weight':.2,'Subsurface Scale':.05,'Normal':q('ShaderNodeBump',{'Height':q('ShaderNodeTexWave',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':9.,'Distortion':.4},bands_direction='X'),'Strength':.12,'Distance':.01})})); flt=tex('filtro','rough_linen',1.,tint=(1.0,.55,.22),obj=True)
  e=empty('cig'); e.location=(.15,0,.62); e.rotation_euler=(0,.20,.35); lathe([(0,-1.25),(.125,-1.25),(.125,.75)],40,'papel',pap,e,'X'); lathe([(0,-1.95),(.118,-1.95),(.127,-1.9),(.127,-1.24)],40,'filtro',flt,e,'X'); g=fbm(64,6,4,1)
  def A(U,V): r=.122*(1-.25*U**3)+.010*g[(U*40).astype(int),(V*63).astype(int)%63]; r=np.where(U>.97,0,r); return .74+U*.34,r*np.cos(V*2*pi),r*np.sin(V*2*pi)
  hot=mat('ponta',lambda q,m:(lambda nz,x:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfDiffuse',{'Color':q.ramp(nz,[(.35,.03),(.7,.42)])}),1:q('ShaderNodeEmission',{'Color':(1,.16,.02,1),'Strength':q.m('MULTIPLY',q.m('MULTIPLY',q.ramp(nz,[(.42,0.),(.68,1.)]),q.ramp(x,[(0,.4),(.12,1.),(.5,0.)])),(q('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='puxa'),'Fac'))})}))(q('ShaderNodeTexNoise',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':17.,'Detail':6.}),(q('ShaderNodeSeparateXYZ',{0:(q('ShaderNodeTexCoord'),'UV')}),'X')))
  tip=grid(41,64,A,'ponta',hot,e); tip['puxa']=20.; lt=light('POINT',(.86,0,.02),None,14,(1,.22,.04),.1,e); sm=card(3.2,8.53,cardmat('fumo','as/fx/fumo/0000.png',1.0,(90,0,False),tint=(.50,.46,.44),albk=.25),(1.16,.36,.70),.03); light('AREA',(-5,3.5,5),(0,0,.5),420,(1,.56,.26),1.2); light('AREA',(4.5,3.,3.4),(0.6,0,1.6),300,(.45,.62,1),1.); c=camera(50,2.4)
  def fn(t,f): k=t/(n/30); look(c,l3((.9,-7.6,2.5),(1.25,-6.4,2.15),eo(k))+shake(t,.012),(.62,0,1.55)); face(sm,c.location); v=5+6*ss(.3,1.2,t)+1.2*sin(t*7); tip['puxa']=v*1.6; tip.keyframe_insert('["puxa"]',frame=f); lt.data.energy=v*3.2; lt.data.keyframe_insert('energy',frame=f); c.data.dof.focus_distance=(c.location-Vector((1.1,.35,.7))).length; c.data.dof.keyframe_insert('focus_distance',frame=f); return [(c,'location','rotation_quaternion'),(sm,'rotation_quaternion')]
  bake(fn,n); return s,n
# ------------------------------------------------------------ G/H: raio-x, hidrogênio e hélio
def raiox(R):
  sk=mat('pele',lambda q,m:q('ShaderNodeMixShader',{0:q.ramp((q('ShaderNodeLayerWeight',{'Blend':.42}),'Facing'),[(.35,.02),(.8,.16),(1,.65)]),1:q('ShaderNodeBsdfTransparent',{'Color':(.97,.97,1,1)}),2:q('ShaderNodeBsdfPrincipled',{'Base Color':(.6,.65,.75,1),'Metallic':.6,'Roughness':.25})}))
  for o in [R['hull'],*R['fins']]: o.data.materials.clear(); o.data.materials.append(sk); o.visible_shadow=False
  cm=mat('gas',lambda q,m:(lambda on,hu,fc,nz:q('ShaderNodeAddShader',{0:q('ShaderNodeMixShader',{0:q.m('ADD',.03,q.m('MULTIPLY',fc,.10)),1:q('ShaderNodeBsdfTransparent',{'Color':(.93,.93,.95,1)}),2:q('ShaderNodeBsdfGlossy',{'Roughness':.3,'Color':(.7,.7,.75,1)})}),1:q('ShaderNodeEmission',{'Color':(q('ShaderNodeMix',{'Factor':hu,6:(1,.17,.018,1),7:(.06,.30,1,1)},data_type='RGBA'),2),'Strength':q.m('MULTIPLY',on,q.m('MULTIPLY',q.m('ADD',.22,q.m('MULTIPLY',q.m('POWER',fc,1.5),1.5)),q.mr(nz,.3,.7,.25,1.7)))})}))((q('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='on'),'Fac'),(q('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='az'),'Fac'),(q('ShaderNodeLayerWeight',{'Blend':.45}),'Facing'),q('ShaderNodeTexNoise',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':1.3,'Detail':5.,'Distortion':1.2})))
  for o in R['cells']: o.data.materials.append(cm); o['on']=0.; o['az']=0.; o.visible_shadow=False
def ck(o,f,**k):
  for a,b in k.items(): o[a]=float(b); o.keyframe_insert(f'["{a}"]',frame=f)
def piso(z,col=(.012,.012,.014),rough=.22): return grid(2,2,lambda U,V:((U-.5)*400,(V-.5)*400,z+0*U),'piso',mat('piso',lambda q,m:q('ShaderNodeBsdfPrincipled',{'Base Color':(*col,1),'Roughness':q.mr(q('ShaderNodeTexNoise',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':.35,'Detail':7.}),.3,.7,rough*.6,rough*1.7)})))
def s_G(pct,spp):
  n=N_('G'); s=reset(pct=pct,spp=spp or 14,exp=.25); world((.004,.004,.006),1.); R=ship(frame=True,cells=True,lit=0.,letter=False); raiox(R); r=R['root']; r.rotation_euler=(0,-.10,0); piso(-4.6); [setattr(light('AREA',*a_),'visible_glossy',False) for a_ in (((10,16,13),(0,0,0),2600,(.55,.68,1),9),((-16,-10,10),(-6,0,0),900,(1,.72,.5),6))]; light('AREA',(0,14,9),(0,0,1),900,(.5,.65,1),16,None,.8); c=camera(38,1.1); t0,t1=rel('G',W('g','havia')-.25),rel('G',W('g','milhões',1)+.1); th=rel('G',W('g','hidrog')); pl=[light('POINT',(XU((i+.5)/5),0,0),None,0,(1,.25,.05),1.4,r) for i in range(5)]
  def fn(t,f):
    k=t/(n/30)
    for i,o in enumerate(R['cells']): u=t-lerp(t0,t1,(15-i)/15); v=ss(0,.16,u)*(1+1.6*math.exp(-max(0,u)*5))*(1+.12*sin(t*3+i*.8)); v*=1+.9*ss(0,.12,t-th)*math.exp(-max(0,t-th)*2.2); ck(o,f,on=v)
    for i,l in enumerate(pl): l.data.energy=900*ss(0,.3,t-lerp(t0,t1,(4-i)/4)); l.data.keyframe_insert('energy',frame=f)
    a=lerp(-2.25,-1.02,eio(k*.55+.22)); d=lerp(23,29,ss(0,1,k)); look(c,Vector((cos(a)*d,sin(a)*d,lerp(3.2,7.0,k)))+shake(t,.03),(lerp(-2.5,-.3,k),0,.6),lerp(.62,.86,ss(0,1,k))); c.data.dof.focus_distance=d-1.5; c.data.dof.keyframe_insert('focus_distance',frame=f); return [(c,'location','rotation_quaternion')]
  bake(fn,n); embers(240,lambda g,N,tb,c_:g.uniform((-13,-7,-4.5),(13,7,6),(N,3)),((0,0,.25),(.1,.1,.1)),(3,6),(.008,.022),1.,2,k=5.); return s,n
def cubo(sym,nome,num,col,gcol):
  e=empty('cubo'); gm=pbr('vid'+sym,col,.10,0.,Coat_Weight=1.,Transmission_Weight=.0,Specular_IOR_Level=.7); edge=pbr('bord'+sym,(.75,.76,.8),.18,1.); box(2.3,.42,2.3,(0,0,0),gm,e,.10,5); fr=pbr('q'+sym,(.7,.7,.72),.2,1.); w=emis('let'+sym,gcol,5.5)
  for a in range(4): o=box(2.36,.46,.055,(0,0,1.16),edge,empty('a',e),.02); o.parent.rotation_euler=(0,a*pi/2,0)
  for t_,z_,p_ in((sym,1.25,(0,-.222,.10)),(nome,.27,(0,-.222,-.78)),(num,.30,(-.86,-.222,.84))): text(t_,z_,.014,w,e,'as/fig.ttf',p_,(pi/2,0,0))
  return e
def s_H(pct,spp):
  n=N_('H'); s=reset(pct=pct,spp=spp or 14,exp=.3); world((.003,.004,.008),1.); R=ship(frame=True,cells=True,lit=0.,letter=False); raiox(R); r=R['root']; r.location=(1.5,24,2.2); r.rotation_euler=(0,-.12,-.32); piso(-2.15,rough=.16); He=cubo('He','hélio','2',(.01,.035,.12),(.55,.78,1)); H1=cubo('H','hidrogênio','1',(.10,.012,.006),(1,.42,.14)); P=empty('pivo'); He.parent=P; H1.parent=P; He.location=(0,-.24,0); H1.location=(0,.24,0); H1.rotation_euler=(0,0,pi)
  kl=light('AREA',(-4.5,-4,5.5),(0,0,0),620,(.75,.86,1),2.2); kl.visible_glossy=False; rm=light('AREA',(5,4.5,3),(0,0,.3),700,(.35,.55,1),1.4); up=light('POINT',(0,-1.2,-1.5),None,90,(.2,.45,1),.5); up.visible_glossy=False; rm.visible_glossy=False; c=camera(46,1.7); ts=rel('H',W('h2','se')-.12); tr=rel('H',W('h2','recus')+.1); tus=rel('H',W('h2','estados')); pl=[light('POINT',(XU((i+.5)/4),0,0),None,1500,(.08,.3,1),1.4,r) for i in range(4)]
  def fn(t,f):
    k=t/(n/30); u=cl((t-ts)/.75); fl=back(u,1.0); dz=-1.5*(1-back(t/.8,1.1)); P.location=(0,0,.25+dz*1.0+.07*sin(t*1.3)); P.rotation_mode='XYZ'; P.rotation_euler=(.05*sin(t*.9)+.35*sin(u*pi),.03*sin(t*.7),lerp(.42,-.30,ss(0,1,t/max(.1,ts)))+(.30+.08*sin(t))*u+pi*fl)
    b=ss(.1,1.1,t)*(1-ss(tr,tr+.35,t))
    for i,o in enumerate(R['cells']): ck(o,f,on=(.9+.25*sin(t*2+i*.7))*(1+.9*ss(0,.1,t-tr)*math.exp(-max(0,t-tr)*3)),az=b)
    ho=1-b; cw=(1,.30,.07); cb=(.35,.55,1)
    for l,e in((rm,700),(up,90)): l.data.color=[lerp(cb[i],cw[i],ho) for i in range(3)]; l.data.keyframe_insert('color',frame=f)
    for l in pl: l.data.color=[lerp((.08,.3,1)[i],(1,.22,.04)[i],ho) for i in range(3)]; l.data.keyframe_insert('color',frame=f)
    a=lerp(-.30,.20,ss(0,1,k)); d=lerp(8.9,8.2,k)-.5*math.exp(-max(0,t-tr)*4)*(t>tr); look(c,Vector((sin(a)*d,-cos(a)*d,lerp(.25,.9,k)))+shake(t,.012+.06*math.exp(-abs(t-tr)*6)*(t>=tr)),(0,0,lerp(.55,.5,k))); c.data.dof.focus_distance=d-.3; c.data.dof.keyframe_insert('focus_distance',frame=f); return [(P,'location','rotation_euler'),(c,'location','rotation_quaternion')]
  bake(fn,n); embers(160,lambda g,N,tb,c_:g.uniform((-4,-3,-2),(4,10,4),(N,3)),((0,0,.12),(.06,.06,.06)),(4,7),(.004,.011),.6,2,k=3.); return s,n
# ------------------------------------------------------------ tempestade
def flash(t,ts): return max([0]+[math.exp(-max(0,t-z)*7)*(.55+.45*sin((t-z)*70))*(t>=z) for z in ts])
CH3D=False
def chuva(n,box_,cam,seed=0,v=(6,2,-78),r=(.006,.011),a=.34,k=1.):
  if not CH3D: return None
  m=mat('chuva',lambda q,m:q('ShaderNodeMixShader',{0:a*.6,1:q('ShaderNodeBsdfTransparent'),2:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfDiffuse',{'Color':(.8,.85,1,1)}),1:q('ShaderNodeEmission',{'Color':(.45,.55,.75,1),'Strength':.16*k})})})); g=np.random.default_rng(seed); P0=g.uniform(0,1,(n,3)); rr=g.uniform(*r,n); V=np.repeat(np.array([v],float),n,0)*g.uniform(.85,1.1,(n,1)); S_=np.array(box_,float)
  def g_(t):
    P=(((P0*S_+V*t)%S_)-S_/2)+np.array(cam(t)); cm=bpy.context.scene.camera; d=np.linalg.norm(P-np.array(cm.matrix_world.translation),axis=1); return P,V*1.5,rr*np.clip((d-1.6)/3.,0,1)*(d>1.7),np.ones(n)
  return parts(g_,m,'chuva')
def s_I(pct,spp):
  n=N_('I'); s=reset(pct=pct,spp=spp or 12,exp=.1); H='overcast_soil_puresky'; hdri(H,.085,tint=(.62,.78,1.15)); R=ship(wet=.8,lit=1.); r=R['root']; spin(R,-2,n+2,24); cs=clouds([(0,-60,120,-6,120,0),(3,50,150,26,150,0),(5,10,110,-34,120,1),(3,-40,90,34,110,1),(0,26,46,-15,52,1),(5,-28,36,-11,46,0),(3,10,-14,-9,34,0),(0,-22,-20,8,26,1)],.32,(.72,.86,1.15),'st'); base=[q.location.copy() for q in cs]; ts=[.18,rel('I',W('i','1937'))+.25,rel('I',W('i','nova'))+.3]; bl=light('AREA',(-10,60,26),(0,0,0),0,(.72,.84,1),34); c=camera(40); light('AREA',(30,-10,22),(0,0,0),2600,(.55,.7,1),18); gl_=card(160,160,mat('clar',lambda q,m:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfTransparent'),1:q('ShaderNodeEmission',{'Color':(.62,.76,1,1),'Strength':q.m('MULTIPLY',q.ramp(q('ShaderNodeTexGradient',{'Vector':q('ShaderNodeMapping',{'Vector':(q('ShaderNodeTexCoord'),'UV'),'Location':(-1,-1,0),'Scale':(2,2,2)})},gradient_type='SPHERICAL'),[(0,0.),(1,1.)]),(q('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='fade'),'Fac'))})})),(-18,135,20)); ln=[light('SPOT',(0,0,0),None,0,(1,.9,.75),.1,r)]
  def fn(t,f):
    k=t/(n/30); F=flash(t,ts); r.location=(lerp(5.5,-1.5,k),lerp(16,5,eo(k)*.5+k*.5),lerp(1.2,2.0,k)+.25*sin(t*1.7)); r.rotation_euler=(.05*sin(t*1.3),-.03+.03*sin(t*1.1),pi+.66-.12*k); cam=Vector((lerp(1,-1.5,k),lerp(-27,-24,k),lerp(-3.5,-2.2,k)))+shake(t,.14,1.3); look(c,cam,(-.2,0,1.5+.2*k),.015*sin(t*1.9)); bl.data.energy=150000*F; bl.data.keyframe_insert('energy',frame=f); gl_['fade']=float(1.5*F); gl_.keyframe_insert('["fade"]',frame=f); face(gl_,cam); out=[(r,'location','rotation_euler'),(c,'location','rotation_quaternion'),(gl_,'rotation_quaternion')]
    for i,q in enumerate(cs): q.location=base[i]+Vector((t*(.5,.4,.7,.6,1.6,2.0,6.5,7.5)[i]*(-1 if i%2 else 1),0,0)); face(q,cam); out.append((q,'location','rotation_quaternion'))
    return out
  bake(fn,n); chuva(1500,(26,26,34),lambda t:(0,-16,0),k=1.); return s,n
def campo():
  def bm(n,m):
    ob=(n('ShaderNodeTexCoord'),'Object'); d=n('ShaderNodeTexImage',{'Vector':n('ShaderNodeMapping',{'Vector':ob,'Scale':(.55,)*3})},image=img('as/tex/brown_mud_03_Diffuse.jpg')); g=n('ShaderNodeTexImage',{'Vector':n('ShaderNodeMapping',{'Vector':ob,'Scale':(.4,)*3})},image=img('as/tex/sparse_grass_Diffuse.jpg')); nz=n('ShaderNodeTexNoise',{'Vector':ob,'Scale':.22,'Detail':6.,'Roughness':.6}); nn=n('ShaderNodeTexNoise',{'Vector':ob,'Scale':.5,'Detail':4.}); pud=n.ramp(nz,[(.50,0.),(.56,1.)]); cm=n('ShaderNodeMix',{'Factor':n.ramp(nn,[(.42,0.),(.58,1.)]),6:d,7:g},data_type='RGBA'); col=n('ShaderNodeVectorMath',{0:(cm,2),1:(.34,.34,.34)},operation='MULTIPLY'); rip=n('ShaderNodeTexVoronoi',{'Vector':ob,'Scale':5.}); bw=n('ShaderNodeBump',{'Height':n('ShaderNodeTexWave',{'Vector':(rip,'Position'),'Scale':.0001}) if 0 else (rip,'Distance'),'Strength':.05,'Distance':.02}); bd=n('ShaderNodeBump',{'Height':(cm,2),'Strength':.9,'Distance':.06})
    dry=n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.42,'Normal':bd}); wet=n('ShaderNodeBsdfPrincipled',{'Base Color':(.008,.009,.010,1),'Roughness':.035,'Normal':bw}); return n('ShaderNodeMixShader',{0:pud,1:dry,2:wet})
  h=fbm(200,8,5,4); return grid(200,200,lambda U,V:((U-.5)*260,(V-.5)*260,.05*h),'campo',mat('campo',bm))
def mastro(x,y,m):
  for a in range(4): tube([(x+.75*cos(a*pi/2+.78),y+.75*sin(a*pi/2+.78),0),(x+.1*cos(a*pi/2+.78),y+.1*sin(a*pi/2+.78),5.2)],.035,m)
  for k in range(8):
    z0,z1=k*.62,(k+1)*.62; q=lambda a,z:(x+lerp(.75,.1,z/5.2)*cos(a*pi/2+.78),y+lerp(.75,.1,z/5.2)*sin(a*pi/2+.78),z); tube([[q(a,z0),q(a+1,z1)] for a in range(4)]+[[q(a,z1),q(a+1,z1)] for a in range(4)],.014,m)
  box(.3,.3,.3,(x,y,5.3),m)
def s_J2(pct,spp):
  n=N_('J2'); s=reset(pct=pct,spp=spp or 12,exp=.55); hdri('overcast_soil_puresky',.10,tint=(.62,.78,1.15)); campo(); ste=pbr('aco',(.05,.05,.055),.4,.8); mastro(7.5,26,ste); R=ship(wet=1.,lit=1.5); r=R['root']; spin(R,-2,n+2,16); c=camera(30); ts=[.15]; bl=light('AREA',(-30,70,40),(0,0,8),0,(.72,.84,1),40); tr=rel('J2',W('j','as'))-.15; tl_=rel('J2',W('j','tocam'))+.1
  sp=[light('SPOT',p,(0,8,10),95000,(1,.90,.74),.12,None,None,None,.34,.35) for p in((-9,3,.3),(12,6,.3))]; light('AREA',(18,-20,26),(0,8,8),3800,(.55,.7,1),16)
  for l in sp: o=lathe([(0,0),(.35,0),(.42,.5),(.38,.5),(.3,.05)],24,'farol',ste); o.location=l.location; o.rotation_euler=l.rotation_euler; o.rotation_euler.x+=pi; lathe([(0,.35),(.33,.36)],24,'lente',emis('lente',(1,.9,.75),60),o)
  fx=mat('facho',lambda q,m:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfTransparent'),1:q('ShaderNodeEmission',{'Color':(.9,.88,.8,1),'Strength':q.m('MULTIPLY',q.m('MULTIPLY',q.m('POWER',q.m('SUBTRACT',1.,(q('ShaderNodeLayerWeight',{'Blend':.5}),'Facing')),2.),q.ramp((q('ShaderNodeSeparateXYZ',{0:(q('ShaderNodeTexCoord'),'UV')}),'X'),[(0,1.),(.5,.25),(1,0.)])),.05)})}))
  for l in sp: o=grid(20,40,lambda U,V:(.3*np.cos(V*2*pi)*(1+U*8),.3*np.sin(V*2*pi)*(1+U*8),-U*24.),'facho',fx); o.location=l.location; o.rotation_euler=l.rotation_euler; o.visible_shadow=False
  rope=pbr('corda',(.55,.48,.36),.8); cs_=[]
  for i in range(3): q=D.curves.new('cordas','CURVE'); q.dimensions='3D'; q.bevel_depth=.028; q.materials.append(rope); q.splines.new('POLY').points.add(31); link(D.objects.new('cordas',q)); cs_.append(q)
  def pos(t): k=t/(n/30); return Vector((lerp(-1.2,0,k),lerp(13,9.5,eo(k)),lerp(13.2,9.6,ss(0,1,k*.95))+.12*sin(t*1.5))),(.03*sin(t*1.4),lerp(.02,-.035,k),-pi/2-.42+.07*k)
  def fn(t,f):
    k=t/(n/30); r.location,r.rotation_euler=pos(t); F=flash(t,ts); bl.data.energy=120000*F; bl.data.keyframe_insert('energy',frame=f); look(c,l3((-3.6,-11.5,1.0),(-2.6,-9.6,.8),k)+shake(t,.05,1.4),(lerp(-.9,-1.2,k),8,lerp(8.9,6.6,ss(0,1,k))),.02); return [(r,'location','rotation_euler'),(c,'location','rotation_quaternion')]
  bake(fn,n)
  def ropes(t):
    p,e=pos(t); M=Matrix.Translation(p)@Euler(e).to_matrix().to_4x4()
    for i,q in enumerate(cs_):
      A=M@Vector((9.2-i*1.1,(-.5,.55,0)[i],-1.15-.2*i)); u=cl((t-tr-i*.13)/max(.3,tl_-tr)); fall=u*u; ln=A.z-.03; sw=(1-.55*u)*(.9*sin(t*2.3+i*2)); 
      for j,pt in enumerate(q.splines[0].points): v=j/31; z=A.z-ln*fall*v*1.0; coil=(1-u)*.5*sin(v*16+i); ex=max(0,v-.9)/.1*ss(.95,1.,u); pt.co=(A.x+sw*v*v*.9+coil*v+ex*.5,A.y+.35*sin(v*3+t*2+i)*v+coil*.6*v-ex*.9,max(.04,z),1)
  onframe(ropes); ropes(0.); chuva(1900,(24,22,18),lambda t:(-2,1,8.8),k=1.3,r=(.006,.012)); g=np.random.default_rng(5); SP=g.uniform((-10,-13,0),(9,8,0),(500,3)); ph=g.uniform(0,1,500); parts(lambda t:(lambda u:(SP+np.stack([0*u,0*u,.06+1.1*u*(1-u)*.5],1),np.stack([0*u,0*u,2*(1-2*u)],1),.007*np.ones(500),u))((t*3.1+ph)%1),pbr('resp',(.6,.68,.8),.1,0.,Alpha=.6),'respingo'); return s,n
# ------------------------------------------------------------ K: a faísca
def s_K(pct,spp):
  n=N_('K'); s=reset(pct=pct,spp=spp or 16,exp=.15); hdri('overcast_soil_puresky',.05,tint=(.55,.74,1.2)); R=ship(wet=1.,lit=0.,letter=False); r=R['root']; cs=clouds([(0,-30,90,-4,110,0),(3,40,100,26,120,1),(5,-20,80,36,100,0)],.20,(.68,.84,1.15),'st'); [face(q,(-8,-16,3)) for q in cs]; light('AREA',(-26,18,14),(-9,0,0),5200,(.55,.72,1),9); light('AREA',(6,-16,9),(-9,0,1),1300,(.5,.66,1),6)
  tz=rel('K',W('k2','uma'))-.1; zs=[tz,tz+.42,tz+.95,tz+1.35,tz+1.62,tz+1.80]; c=camera(40,1.6); hot=emis('raio',(.50,.70,1),300); x0=-9.55; z0=float(prof((.42*24.5-x0)/24.5)); A=Vector((x0+.25,-.05,z0+.55)); Bp=Vector((x0-.05,-.62,z0-.20)); arc,setp=wirearc(hot,.010,4,30); pl=light('POINT',(A+Bp)/2+Vector((.15,-.35,.25)),None,0,(.45,.66,1),.03); core=lathe([(0,.045),(.03,.03),(.045,0),(.03,-.03),(0,-.045)],16,'nuc',hot); core.location=(A+Bp)/2
  def I(t): return flash(t,zs)*(.7+.5*ss(tz,zs[-1],t))+ (.05 if t>tz else 0)*(1+sin(t*90))
  def fn(t,f):
    k=ss(-.3,tz+.35,t)*.86+.14*ss(tz,zs[-1]+.8,t); k0=t/(n/30); look(c,l3((-3.6,-12.6,5.8),(-8.1,-4.1,4.0),k)+shake(t,.02+.02*k,1.5),l3((-9.6,0,1.6),(x0+.05,-.25,z0+.25),eo(k)),.03); c.data.dof.focus_distance=max(.5,(c.location-Vector(A)).length-.1); c.data.dof.keyframe_insert('focus_distance',frame=f); v=I(t); pl.data.energy=420*v; pl.data.keyframe_insert('energy',frame=f); core.scale=(max(.001,.9*min(1.3,v)),)*3; r.rotation_euler=(.006*sin(t*1.1),0,0); return [(c,'location','rotation_quaternion'),(core,'scale'),(r,'rotation_euler')]
  bake(fn,n); up=lambda t:setp(t,A,Bp,.16,min(1.5,I(t)*1.3) if I(t)>.08 else 0.,3,(.1,-.15,.05)); onframe(up); up(0.)
  def src(g,N,tb,cy): return np.array((A+Bp)/2)[None]+g.normal(0,.02,(N,3))
  o=embers(150,src,((.1,-.5,.9),(.9,.8,.9)),(.25,.7),(.004,.010),.3,4,tz,zs[-1]+.3,160.,acc=(0,0,-3.)); o.data.materials[0]=mat('fag',lambda q,m:q('ShaderNodeEmission',{'Color':(.6,.78,1,1),'Strength':q.m('MULTIPLY',(q('ShaderNodeAttribute',attribute_name='heat'),'Fac'),120.)})); chuva(700,(9,9,9),lambda t:(-8.3,-3.5,3.5),v=(3,1,-40),r=(.003,.006),a=.3,k=.7); return s,n
# ------------------------------------------------------------ B: a explosão
def s_B(pct,spp):
  n=N_('B'); s=reset(pct=pct,spp=spp or 14,exp=.05); hdri('overcast_soil_puresky',.07,tint=(.62,.78,1.15)); campo(); ste=pbr('aco',(.04,.04,.045),.4,.8); mastro(10.5,24,ste); R=ship(wet=.7,burn=True,frame=True,lit=1.); r=R['root']; c=camera(32); BN=105 if BG.endswith('bola') else 62
  xf=lambda t:-14.3+1.0*ss(0,.35,t)+9.5*ss(.25,3.3,t)
  def pos(t): u=ss(.25,3.2,t); return Vector((0,12,lerp(9.6,8.2,u)+.1*sin(t*1.5))),(.03*sin(t),-.05-.30*u*u,.52)
  f1=card(27,31.3,cardmat('bola',f'{BG}/0000.png',1.9,(BN,0,False)),(0,0,0),.19); f2=card(15,23,cardmat('fo2',f'{FG}/0000.png',1.7,(FN,10,True),fade=True),(0,0,0),.08); f3=card(13,20,cardmat('fo3',f'{FG}/0000.png',1.7,(FN,47,True),fade=True),(0,0,0),.08); L1=light('POINT',(0,0,0),None,0,(1,.45,.13),2.2); L2=light('POINT',(0,0,0),None,0,(1,.40,.10),1.5)
  def fn(t,f):
    r.location,r.rotation_euler=pos(t); setburn(R,f,xf(t)); M=Matrix.Translation(r.location)@Euler(r.rotation_euler).to_matrix().to_4x4(); k=t/3.; cam=l3((1.5,-25,1.5),(-1.0,-22.5,1.2),eo(k))+shake(t,.10+.45*math.exp(-t*2.2),2.2); look(c,cam,(lerp(-3.8,-3.9,k),10,lerp(10.2,12.,ss(0,1,k))),.02+.02*sin(t*9)*math.exp(-t*2)); T_=M@Vector((-9.6,0,1.2)); f1.location=T_+Vector((0,-1.9,-.3)); face(f1,cam)
    for q,x,a in((f2,xf(t)+1.2,.9),(f3,xf(t)-2.6,1.2)): q.location=M@Vector((x,-1.6,.6)); q['fade']=float(ss(a,a+.7,t)); face(q,cam,(-.12,0,1))
    e=(ss(0,.10,t)*(1.9*math.exp(-t*1.5)+.85))*(.86+.14*sin(t*37)+.08*sin(t*61)); L1.location=T_+Vector((0,-3.5,3.2)); L1.data.energy=52000*e; L2.location=M@Vector((xf(t),-1,-3.4)); L2.data.energy=26000*e*ss(.1,.8,t)
    for l in(L1,L2): l.data.keyframe_insert('energy',frame=f)
    return [(r,'location','rotation_euler'),(c,'location','rotation_quaternion'),(f1,'location','rotation_quaternion'),(f2,'location','rotation_quaternion','["fade"]'),(f3,'location','rotation_quaternion','["fade"]'),(L1,'location'),(L2,'location')]
  bpy.context.view_layer.update(); hidebits(R,xf,n); bake(fn,n)
  def src(g,N,tb,cy): return np.stack([-8+g.normal(0,1.8,N),9+g.normal(0,1.2,N),10+g.normal(0,1.6,N)],1)
  embers(700,src,((-.5,-1.,3.5),(3.2,2.5,3.)),(.8,2.6),(.02,.065),2.,3,0.,9.,110.,acc=(0,0,-1.6)); return s,n
# ------------------------------------------------------------ M/N: as 97 velas
CERA=None
def chama():
  def F(U,V): z=U; r=.030*np.sin(np.clip(z,0,1)**.62*pi)**.9*(1-.35*z); return r*np.cos(V*2*pi),r*np.sin(V*2*pi),z*.155
  return F
def velas(np_=97,seed=2):
  wax=mat('cera',lambda q,m:q('ShaderNodeBsdfPrincipled',{'Base Color':(.80,.66,.46,1),'Roughness':.42,'Subsurface Weight':.75,'Subsurface Radius':(1.,.35,.12),'Subsurface Scale':.07})); wk=pbr('pavio',(.02,.015,.01),.9); fl=mat('chama',lambda q,m:(lambda z,fa:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfTransparent',{'Color':(.98,.98,.98,1)}),1:q('ShaderNodeEmission',{'Color':q.ramp(z,[(0,(.10,.18,1.)),(.16,(1,.28,.06)),(.45,(1,.55,.20)),(1,(1,.33,.07))]),'Strength':q.m('MULTIPLY',q.m('MULTIPLY',q.ramp(z,[(0,.10),(.2,.55),(.45,1.),(1,.55)]),fa),15.)})}))((q('ShaderNodeSeparateXYZ',{0:(q('ShaderNodeTexCoord'),'UV')}),'X'),(q('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='fogo'),'Fac')))
  g=np.random.default_rng(seed); P=[]
  for j in range(14):
    for i in range(7): P.append(((i-3)*.50+(.25 if j%2 else 0)-.12+g.normal(0,.035),(j-4)*.56+g.normal(0,.035)))
  P=P[:np_]; V=[]; base=[]
  for k in range(4):
    h=(.34,.42,.28,.50)[k]; n_=fbm(64,6,3,k); q=grid(30,64,lambda U,Vv,h=h:(lambda a,pr,z:(pr*np.cos(a),pr*np.sin(a),z))(Vv*2*pi,np.where(U<.72,.062,.062*(1-(U-.72)/.28))*(1+.06*n_[(Vv*63).astype(int)%63,(U*40).astype(int)]*(U<.72)),np.where(U<.72,U/.72*h,h-.012*np.sin((U-.72)/.28*pi/2))),'vela',wax); q.location=(0,-90,0); base.append((q.data,h))
  me=grid(18,20,chama(),'fl',fl); me.location=(0,-90,0)
  for i,(x,y) in enumerate(P):
    d,h=base[int(g.integers(0,4))]; h_=h; o=link(D.objects.new('vela',d)); o.location=(x,y,0); o.rotation_euler=(0,0,g.uniform(0,6)); tube([(x,y,h-.01),(x+.004,y,h+.035)],.0045,wk); f=link(D.objects.new('chama',me.data)); f.location=(x,y,h+.012); f['fogo']=1.; f.visible_shadow=False; V.append(dict(p=(x,y),h=h,f=f,s=g.uniform(0,9)))
  return V
def s_M(pct,spp):
  n=N_('M'); s=reset(pct=pct,spp=spp or 16,exp=.2); world((.004,.006,.012),1.); piso(0,(.022,.018,.016),.24); V=velas(); g=np.random.default_rng(7); hero=min(range(97),key=lambda i:abs(V[i]['p'][0]-.13)+abs(V[i]['p'][1]-.05)); off=g.permutation([i for i in range(97) if i!=hero])[:35]; a,b=rel('M',W('m2','e')),rel('M',W('m2','62',1)-.1); to={int(i):a+.5+(b-a-.5)*k/35 for k,i in enumerate(off)}; c=camera(36,1.4); tl0=-.2
  def fn(t,f):
    k=t/(n/30); out=[(c,'location','rotation_quaternion')]; look(c,l3((-.9,-3.3,.75),(.5,-5.4,3.9),eio(k*.88+.03))+shake(t,.010),l3((.1,.6,.42),(.05,1.35,.15),ss(0,1,k)),.02*sin(t*.5)); c.data.dof.focus_distance=lerp(3.1,6.0,eio(k)); c.data.dof.keyframe_insert('focus_distance',frame=f)
    for i,v in enumerate(V):
      o=v['f']; z=t*6+v['s']; d=(Vector(v['p'])-Vector((0,-1))).length; on=ss(0,.22,t-.05-d*.11); 
      if i in to: on*=1-ss(to[i],to[i]+.18,t)
      fk=on*(.93+.10*sin(z*2.1)+.05*sin(z*5.3)); o.scale=(max(.001,on*(.95+.08*sin(z*1.7))),max(.001,on),max(.001,fk*1.05)); o.rotation_euler=(.07*sin(z*.6+1),.07*sin(z*.8),0); o['fogo']=float(fk); out.append((o,'scale','rotation_euler','["fogo"]'))
    return out
  bake(fn,n); ks=sorted(to); SP=np.array([(*V[i]['p'],V[i]['h']+.05) for i in ks]); T0=np.array([to[i] for i in ks]); m_=26; sd=np.random.default_rng(1).uniform(0,6.28,(35*m_,2)); PP=np.repeat(SP,m_,0); TT=np.repeat(T0,m_)+np.tile(np.arange(m_)*.035,35)
  sm=parts(lambda t:(lambda u:(PP+np.stack([.05*np.sin(u*3.2+PP[:,0]*9)*u,.04*np.cos(u*2.7+PP[:,1]*7)*u,.52*u],1),np.repeat([[.0,0,1.9]],len(PP),0),np.where((u>0)&(u<1.5),(.006+.016*np.clip(u,0,2)),0),np.clip(1-u/1.5,0,1)))(t-TT),mat('fio',lambda q,m:q('ShaderNodeMixShader',{0:q.m('MULTIPLY',(q('ShaderNodeAttribute',attribute_name='heat'),'Fac'),.16),1:q('ShaderNodeBsdfTransparent'),2:q('ShaderNodeEmission',{'Color':(.5,.48,.5,1),'Strength':.5})})),'fumacinha'); return s,n
def s_N(pct,spp):
  n=N_('N'); s=reset(pct=pct,spp=spp or 16,exp=.15); w=world((.004,.006,.012),1.); piso(0,(.022,.018,.016),.20); V=velas(); g=np.random.default_rng(7); hero=min(range(97),key=lambda i:abs(V[i]['p'][0]-.13)+abs(V[i]['p'][1]-.05)); off=set(int(i) for i in g.permutation([i for i in range(97) if i!=hero])[:35]); h=V[hero]; C=Vector((*h['p'],h['h'])); tf=rel('N',W('n2','cercado'))-.15; ta=rel('N',W('n2','estourou'))-.02; c=camera(45,1.3); fc=[]
  for i in range(11): a=i/11*2*pi+.2; rr=(1.15,1.45,1.3)[i%3]; q=card(1.55,2.41,cardmat(f'fn{i}',f'{FG}/0000.png',1.15,(FN,i*37%FN,True),fade=True),(C.x+rr*cos(a),C.y+rr*sin(a)*1.05,0),.045,flip=bool(i%2)); fc.append((q,g.uniform(.85,1.25),i*.05))
  lg=[light('POINT',(C.x+1.1*cos(a),C.y+1.1*sin(a),.55),None,0,(1,.40,.10),.28) for a in(.6,2.2,3.9,5.4)]; bl=light('AREA',(C.x,C.y+1.2,3.4),C,0,(.50,.72,1),1.2); lf=light('POINT',(C.x,C.y-.02,C.z+.11),None,2.2,(1,.52,.20),.02); st=[card(3.6,2.2,cardmat(f'vap{i}',f'as/cl/side{(0,3,5)[i]}.png',.22,tint=(.62,.74,1),fade=True),(C.x+(-.9,.9,0)[i],C.y+.8+.3*i,.5)) for i in range(3)]
  def fn(t,f):
    k0=eio(t/max(.5,rel('N',W('n','werner')))*.9+.0); u=ss(tf-.1,ta,t); aa=ss(ta,ta+3.,t); out=[(c,'location','rotation_quaternion')]; p0=Vector((.5,-5.4,3.9)); p1=C+Vector((-.30,-1.55,.34)); p2=C+Vector((.28,-2.25,.32)); p3=C+Vector((.05,-1.75,.24)); cam=l3(l3(l3(p0,p1,k0),p2,u),p3,aa)+shake(t,.005+.012*u*(1-aa),1.5); look(c,cam,l3(l3((.05,1.35,.15),C+Vector((0,0,.10)),k0),C+Vector((0,0,.22)),u*(1-aa*.5)),.03*sin(t*.4)*k0); c.data.dof.focus_distance=(cam-C).length; c.data.dof.keyframe_insert('focus_distance',frame=f)
    hit=ss(ta,ta+.05,t)*math.exp(-max(0,t-ta)*2.1)
    for i,v in enumerate(V):
      o=v['f']; z=t*6+v['s']; on=0. if i in off else 1.; 
      if i!=hero: on*=1-ss(tf-.3,tf+.5,t)
      fk=on*(.93+.10*sin(z*2.1)+.05*sin(z*5.3)); be=0
      if i==hero: fk=(.95+.08*sin(z*2.1)+.05*sin(z*5.3)+.10*u*sin(t*23))*(1-.62*hit)+.12*aa; be=.35*u*(1-aa)*sin(t*9)+.9*hit*sin(t*31); lf.data.energy=2.6*fk*(1+1.2*aa); lf.data.keyframe_insert('energy',frame=f)
      o.scale=(max(.001,on),max(.001,on),max(.001,fk*1.05)); o.rotation_euler=(.07*sin(z*.6+1),.07*sin(z*.8)+be,0); o['fogo']=float(fk); out.append((o,'scale','rotation_euler','["fogo"]'))
    F=ss(tf,tf+.9,t)*(1-ss(ta+.02,ta+.34,t))
    for q,sc,dl in fc: a=ss(tf+dl,tf+dl+.7,t)*(1-ss(ta+.02,ta+.34,t)); q['fade']=float(a); q.scale=(sc*(.8+.2*a),sc*(.35+.65*a)*(1+.15*ss(tf+1,ta,t)),1); face(q,cam); out.append((q,'rotation_quaternion','scale','["fade"]'))
    for i,l in enumerate(lg): l.data.energy=F*42*(.8+.2*sin(t*29+i*2)+.14*sin(t*47+i)); l.data.keyframe_insert('energy',frame=f)
    bl.data.energy=260*ss(ta-.02,ta+.06,t)*(.30+.70*math.exp(-max(0,t-ta)*1.3)); bl.data.keyframe_insert('energy',frame=f)
    for i,q in enumerate(st): v=t-ta-.10; q['fade']=float(.55*ss(0,.5,v)*(1-ss(1.2,3.2,v))); q.location.z=.35+.35*max(0,v); q.scale=(1+.25*max(0,v),)*3; face(q,cam); out.append((q,'location','scale','rotation_quaternion','["fade"]'))
    return out
  bake(fn,n)
  embers(330,lambda q,N,tb,cy:(lambda a,r:np.stack([C.x+r*np.cos(a),C.y+r*np.sin(a),q.uniform(0,.5,N)],1))(q.uniform(0,6.28,N),q.uniform(.8,1.5,N)),((0,0,1.1),(.25,.25,.4)),(.7,1.7),(.0025,.0075),.55,5,tf+.1,ta,90.)
  # água: cortina que despenca, respinga e escorre
  wm=mat('agua',lambda q,m:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfPrincipled',{'Base Color':(.75,.86,1,1),'Roughness':.05,'Alpha':.55}),1:q('ShaderNodeEmission',{'Color':(.30,.50,1,1),'Strength':.10})})); g=np.random.default_rng(3); M_=5200; a=g.uniform(0,6.28,M_); rr=1.75*np.sqrt(g.uniform(.012,1,M_)); X0=np.stack([C.x+rr*np.cos(a),C.y+rr*np.sin(a),np.full(M_,2.6)],1); td=ta-.42+g.exponential(.42,M_)*(.35+.65*g.uniform(0,1,M_)); rz=g.uniform(.0035,.0125,M_)*g.uniform(.5,1.1,M_); v0=g.uniform(-4.6,-2.6,M_); bv=np.stack([g.normal(0,.75,M_),g.normal(0,.75,M_),g.uniform(.6,2.3,M_)],1); G=9.8
  tc=(v0+np.sqrt(v0*v0+2*G*2.6)); tc=(-( -v0)+np.sqrt(v0**2+2*G*2.6))/G
  def agua(t):
    u=t-td; fall=(u>=0)&(u<tc); w=u-tc; bo=(w>=0)&(w<.75); P=X0.copy(); Vv=np.zeros((M_,3)); P[:,2]+=np.where(fall,v0*u-.5*G*u*u,0); Vv[:,2]=np.where(fall,v0-G*u,0); Q=np.stack([X0[:,0],X0[:,1],np.zeros(M_)],1)+bv*w[:,None]-np.stack([0*w,0*w,.5*G*w*w],1); P=np.where(bo[:,None],Q,P); Vv=np.where(bo[:,None],bv-np.stack([0*w,0*w,G*w],1),Vv); ok=(fall|bo)&(P[:,2]>-.01); return P,Vv,np.where(ok,np.where(bo,rz*.55,rz),0),np.ones(M_)
  parts(agua,wm,'agua'); return s,n
# ------------------------------------------------------------ O: a fuga por dentro da estrutura
def s_O(pct,spp):
  n=N_('O'); s=reset(pct=pct,spp=spp or 16,exp=.1); world((.02,.014,.010),1.); R=ship(hull=False,frame=True); al=D.materials['duralum']; D.objects.remove(R['spokes']); D.objects.remove(R['axis']); skin=mat('lona',lambda q,m:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfDiffuse',{'Color':(.16,.13,.11,1)}),1:q('ShaderNodeBsdfTranslucent',{'Color':(.28,.17,.09,1)})})); grid(160,145,lambda U,V:(XU(.06+.90*U),prof(.06+.9*U)*.995*np.cos(V*2*pi),prof(.06+.9*U)*.995*np.sin(V*2*pi)),'lona',skin); wood=tex('tab','wood_floor',1.2,tint=(.6,.5,.42),obj=True); box(22,.42,.05,(0,0,-1.25),wood,bev=.01)
  for s_ in(-1,1): tube([(-12,s_*.42,-.86),(8.6,s_*.42,-.86)],.016,al); [tube([(x,s_*.42,-1.25),(x,s_*.42,-.86)],.011,al) for x in np.arange(-9,8.5,.8)]
  sun_=light('AREA',(9.4,0,-.35),(-5,0,-.6),800,(.72,.86,1),2.3); pl=emis('luz',(.78,.90,1),7); q=lathe([(0,0),(1.15,.01)],48,'saida',pl,None,'X'); q.location=(8.75,0,-.45); c=camera(20,2.8); hot=embermat(200); bb=lathe([(0,.022),(.016,.016),(.022,0),(.016,-.016),(0,-.022)],16,'cent',emis('cent',(1,.62,.25),240)); bl=light('POINT',(0,0,0),None,26,(1,.55,.20),.04); fire=light('POINT',(-9,0,-.2),None,3800,(1,.38,.10),.8)
  px=lambda t:-6.2+14.2*(ss(0,1,t/(n/30-.2))*.55+.45*(t/(n/30)))
  P_=lambda t:Vector((px(t)+1.7+.5*ss(1.2,2.6,t),.12*sin(t*5.5),-.93+.085*abs(sin(t*8.6))+.10*ss(1.5,2.8,t)))
  def fn(t,f): x=px(t); bb.location=P_(t); bl.location=bb.location+Vector((0,0,.05)); fire.data.energy=3800*(.8+.2*sin(t*27)+.15*sin(t*43))*(1-.5*ss(0,2.5,t)); fire.data.keyframe_insert('energy',frame=f); look(c,Vector((x,.05*sin(t*4.3),-.72+.055*abs(sin(t*8.6+.4)))),(x+4,.10*sin(t*3.1),-.66),.035*sin(t*4.3)); c.data.dof.focus_distance=2.; return [(c,'location','rotation_quaternion'),(bb,'location'),(bl,'location')]
  bake(fn,n); g=np.random.default_rng(2); N1=420; P0=g.uniform((-7,-1.6,-1.2),(9,1.6,1.5),(N1,3)); hh=g.uniform(.2,1,N1); parts(lambda t:(P0+.12*np.sin(P0[:,::-1]*3+t*1.3)+np.array([.5*t,0,.1*t]),np.zeros((N1,3))+[1.5,0,.3],np.full(N1,.0055),hh*(.6+.4*np.sin(t*19+P0[:,0]*50))),embermat(60),'brasas')
  embers(160,lambda q,N,tb,cy:np.array([P_(max(0,v)) for v in tb])+q.normal(0,.012,(N,3)),((-.5,0,.25),(.25,.2,.2)),(.25,.6),(.002,.005),.18,8,0.,9.,160.); return s,n
# ------------------------------------------------------------ S: eletricidade estática no tecido
def s_S(pct,spp):
  n=N_('S'); s=reset(pct=pct,spp=spp or 16,exp=.15); hdri('overcast_soil_puresky',.035,tint=(.5,.7,1.25)); R=ship(wet=.9,lit=0.,letter=False); light('AREA',(2,11,9),(1,1.2,1.5),4200,(.45,.66,1),4); light('AREA',(-9,-6,7),(0,-1,1.5),420,(1,.62,.36),3); c=camera(45,1.1); hot=emis('raio',(.42,.62,1),170); te=rel('S',W('p','eletric'))-.1; tt=rel('S',W('p','teoria'))-.2; g=np.random.default_rng(9); arcs=[]
  def pt(u,a,h=.0): r=float(prof(u))+h; return Vector((float(XU(u)),-r*sin(a),r*cos(a)))
  T_=[]; t=.35
  while t<n/30: T_.append(t); t+=g.uniform(.10,.20) if t>te else (g.uniform(.22,.42) if t>tt else g.uniform(.5,.9))
  ev=[]
  for z in T_: k_=t/(n/30) if 0 else z/(n/30); u=.418-.055*k_+g.uniform(-.022,.016); a=g.uniform(.38,.78); ev.append((z,g.uniform(.12,.30),pt(u,a,.01),pt(u+g.uniform(-.018,.018),a+g.uniform(-.22,.22),.01)))
  for j in range(4): o,sp=wirearc(hot,.0095,3,26); arcs.append((sp,light('POINT',(0,0,9),None,0,(.42,.64,1),.02)))
  def act(t,j): L_=[e for i,e in enumerate(ev) if i%4==j and e[0]<=t<e[0]+e[1]]; return L_[0] if L_ else None
  def fn(t,f):
    k=t/(n/30); q0=pt(.445-.05*k,.62-.10*k,.0); cam=pt(.470-.07*k,lerp(1.02,.78,k),lerp(1.15,1.7,ss(0,1,k)))+shake(t,.006); look(c,cam,pt(.416-.055*k,.60,0.),-.35+.1*k); c.data.dof.focus_distance=(cam-pt(.415-.055*k,.60)).length; c.data.dof.keyframe_insert('focus_distance',frame=f); out=[(c,'location','rotation_quaternion')]
    for j,(sp,l) in enumerate(arcs):
      e=act(t,j); l.data.energy=70*(.6+.4*sin(t*120)) if e else 0.; l.data.keyframe_insert('energy',frame=f)
      if e: l.location=(e[2]+e[3])/2*1.0+((e[2]+e[3])/2*Vector((0,1,1))).normalized()*.10; out.append((l,'location'))
    return out
  bake(fn,n)
  def up(t):
    for j,(sp,l) in enumerate(arcs):
      e=act(t,j)
      if e: nrm=((e[2]+e[3])/2*Vector((0,1,1))).normalized()*.07; sp(t,e[2],e[3],.05,1.,j*5,nrm)
      else: sp(t,(0,0,-50),(0,0,-50),0,0.)
  onframe(up); up(0.); N1=700; U=g.uniform(.30,.50,N1); A=g.uniform(0,1.2,N1); H=g.uniform(.01,.22,N1); ph=g.uniform(0,6.28,N1)
  parts(lambda t:(np.array([pt(U[i]+.002*sin(t*1.3+ph[i]),A[i]+.02*sin(t*1.1+ph[i]),H[i]+.02*sin(t*3+ph[i])) for i in range(N1)]),np.zeros((N1,3)),np.full(N1,.0013),(.35+.65*np.abs(np.sin(t*4+ph)))*ss(tt-.3,tt+.6,t)),mat('ion',lambda q,m:q('ShaderNodeEmission',{'Color':(.35,.58,1,1),'Strength':q.m('MULTIPLY',(q('ShaderNodeAttribute',attribute_name='heat'),'Fac'),14.)})),'ions'); return s,n
# ------------------------------------------------------------ T: a maçaneta
def mao(m,manga):
  V=[];F=[];g=None
  for l in open(B+'as/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f' and g=='body': F.append([int(x.split('/')[0])-1 for x in p[1:]])
  V=np.array(V); return V,F
def s_T(pct,spp):
  n=N_('T'); s=reset(pct=pct,spp=spp or 20,exp=.2); hdri('belfast_sunset_puresky',.10,rot=1.,tint=(.9,.85,.95)); wo=tex('porta','european_walnut_veneer_05',.16,rot=pi/2,tint=(.62,.36,.22),rough=(.22,.5),coat=.35,bump=.5); brs=mat('latao',lambda q,m:q('ShaderNodeBsdfPrincipled',{'Base Color':(.88,.60,.26,1),'Metallic':1.,'Roughness':q.mr(q('ShaderNodeTexNoise',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':3.,'Detail':8.,'Roughness':.7}),.35,.7,.10,.34)})); dk=pbr('esc',(.01,.01,.01),.7)
  box(16,.5,26,(3,.25,2),wo,bev=.05)
  for z,h in((-7.5,9.),(7.4,13.)): box(8.6,.16,h,(3.4,-.06,z),wo,bev=.07); box(7.4,.16,h-1.2,(3.4,-.13,z),wo,bev=.14)
  box(1.9,.14,5.6,(-1.6,-.07,-.35),brs,bev=.07,seg=5); k_=lathe([(0,2.02),(.55,1.98),(.98,1.74),(1.12,1.38),(1.02,1.02),(.66,.78),(.36,.62),(.33,.35),(.40,.22),(.72,.14),(.76,.0)],80,'maca',brs); k_.location=(-1.6,-.12,.55); k_.rotation_euler=(pi/2,0,0); o=lathe([(0,.0),(.16,.001)],32,'fech',dk); o.location=(-1.6,-.145,-1.9); o.rotation_euler=(pi/2,0,0); box(.13,.02,.5,(-1.6,-.145,-2.2),dk,bev=.01)
  for z in(-2.75,2.05): q=lathe([(0,.07),(.10,.05),(.14,0)],24,'paraf',brs); q.location=(-1.6,-.14,z); q.rotation_euler=(pi/2,0,0); box(.2,.02,.03,(-1.6,-.21,z),dk,bev=0,rot=(0,.6,0))
  V,F=mao(None,None); skin=mat('pele_h',lambda q,m:q('ShaderNodeBsdfPrincipled',{'Base Color':q.ramp(q('ShaderNodeTexNoise',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':3.,'Detail':6.}),[(.3,(.40,.20,.12)),(.7,(.55,.30,.20))]),'Roughness':.48,'Subsurface Weight':.28,'Subsurface Radius':(1.,.3,.12),'Subsurface Scale':.25,'Normal':q('ShaderNodeBump',{'Height':q('ShaderNodeTexVoronoi',{'Vector':(q('ShaderNodeTexCoord'),'Object'),'Scale':16.}),'Strength':.10,'Distance':.03})}))
  # mão esquerda do modelo: recorta do antebraço para a frente; +x = dedos
  J=mao.__globals__; bi=np.array(sorted({v for f in F for v in f})); tp=V[bi[V[bi][:,0].argmax()]]; dd=np.linalg.norm(V-tp,axis=1); use=set(int(i) for i in bi[(dd[bi]<4.2)&(V[bi][:,0]>2.6)]); fs=[f for f in F if all(v in use for v in f)]; mp={v:i for i,v in enumerate(sorted({v for f in fs for v in f}))}; P=V[sorted(mp,key=mp.get)]; np.save(B+'pv/mao.npy',P); tipx=tp; dp=np.linalg.norm(P-tipx,axis=1); d=(tipx-P[(dp>2.4)&(dp<3.3)].mean(0)); d/=np.linalg.norm(d); print('mao',len(P),P.min(0),P.max(0),tipx,d)
  hm=mesh('mao',(P-tipx)*1.95,[[mp[v] for v in f] for f in fs],skin,True); sb=hm.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=2; H_=empty('H'); hm.parent=H_; q0=Vector(d).rotation_difference(Vector((1,0,0))); hm.rotation_mode='QUATERNION'; hm.rotation_quaternion=q0
  sl=tex('manga','rough_linen',.8,tint=(.10,.13,.20),obj=True); ln=(P-tipx)@np.array(Matrix.Identity(3))*1.95; qn=np.array(q0.to_matrix()); Lp=ln@qn.T; x0=Lp[:,0].min(); ce=Lp[Lp[:,0]<x0+1.2].mean(0); wr=np.abs(Lp[Lp[:,0]<x0+1.2]-ce)[:,1:].max(); z_=fbm(64,5,4,3); grid(40,65,lambda U,VV:(x0-3.5+U*5.6,ce[1]+(wr*1.33+.10*z_[(U*50).astype(int),(VV*63).astype(int)%63]*(1-U*.6))*np.cos(VV*2*pi),ce[2]+(wr*1.33+.10*z_[(U*50).astype(int),(VV*63).astype(int)%63]*(1-U*.6))*np.sin(VV*2*pi)),'manga',sl,H_).modifiers.new('e','SOLIDIFY').thickness=.10
  ky=light('AREA',(-7,-9,7),(-1,-1.5,.5),620,(1,.70,.44),2.2); light('AREA',(8,-6,3),(-1,-1.5,0),300,(.42,.58,1),2.5); hot=emis('raio',(.55,.74,1),260); arc,setp=wirearc(hot,.014,4,28); pl=light('POINT',(0,0,0),None,0,(.5,.7,1),.05); ts=rel('T',W('p2','choque'))-.05; tc=rel('T',W('p2','tocar'))-.05; tm=rel('T',W('p2','maçaneta')); kn=Vector((-2.42,-1.72,.86)); c=camera(50,2.2); zs=[ts,ts+.13,tc,tc+.11,tc+.25,tm+.12]
  def tip(t): a=eo((t-.1)/1.25); b=ss(tc-.55,tc,t); rec=.55*ss(0,.10,t-tm-.16)*math.exp(-max(0,t-tm-.16)*1.5)*(t>tm+.16); g=lerp(4.6,1.15,a)-.72*b+rec*1.3; dr=Vector((-.86,-.42,.28)).normalized(); return kn+dr*g+Vector((0,.03*sin(t*3),.03*sin(t*2.3)))
  I=lambda t:flash(t,zs)
  def fn(t,f):
    k=t/(n/30); p=tip(t); H_.location=p; H_.rotation_mode='QUATERNION'; dr=(kn-p).normalized(); H_.rotation_quaternion=(Vector((1,0,0)).rotation_difference(Vector((.90,.30,-.30)).normalized())).to_quaternion() if 0 else Vector((1,0,0)).rotation_difference(Vector((.90,.30,-.30)).normalized()); look(c,l3((-5.0,-12.2,2.6),(-4.3,-9.6,1.9),ss(0,1,k))+shake(t,.02),l3((-1.9,-1.,.45),(-2.35,-1.4,.72),k),.03); v=I(t); m_=(p+kn)/2; pl.location=m_+Vector((-.1,-.45,.3)); pl.data.energy=150*v; pl.data.keyframe_insert('energy',frame=f); c.data.dof.focus_distance=(c.location-kn).length-.1; c.data.dof.keyframe_insert('focus_distance',frame=f); return [(c,'location','rotation_quaternion'),(H_,'location','rotation_quaternion'),(pl,'location')]
  bake(fn,n); up=lambda t:setp(t,tip(t)+Vector((.03,0,-.03)),kn,.10*max(.3,(tip(t)-kn).length),1.1*min(1.3,I(t)*1.4) if I(t)>.10 else 0.,2); onframe(up); up(0.); return s,n
# ------------------------------------------------------------ Q: despedida
def s_Q(pct,spp):
  n=N_('Q'); s=reset(pct=pct,spp=spp or 14,exp=-.35); H='qwantani_sunset_puresky'; az,el=sunaz(H); hdri(H,.55,tint=(1.25,.80,.66),sat=1.3); R=ship(lit=.9,burn=True,frame=True); r=R['root']; spin(R,-2,n+2,20); sun(az,max(el,.05)+.03,5.5,(1,.46,.20),.02); f=Vector((cos(az),sin(az),0)); rt=Vector((f.y,-f.x,0)); P=lambda a,b,z:f*a+rt*b+Vector((0,0,z)); c=camera(42); light('AREA',P(-30,20,-4),(0,0,0),2200,(.5,.6,1.),24)
  cs=clouds([(4,*P(140,-60,-22),120,1),(0,*P(150,46,-14),120,0),(5,*P(90,-16,-24),90,0),(3,*P(80,34,-21),84,1),(1,*P(46,-20,-17),52,0),(2,*P(40,20,-18),46,1),(0,*P(-6,13,-11),24,0)],.85,(1.05,.58,.42)); base=[q.location.copy() for q in cs]; t0=rel('Q',W('q','gigantes')); t1=rel('Q',W('q','voltaram',1)); xf=lambda t:lerp(-16.5,14.5,cl((t-t0)/(t1-t0+.35))) if t>t0-.1 else -19.
  rm=D.materials['duralum']; rm.node_tree.nodes.clear(); q=N(rm.node_tree); fo=(q('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='fade'),'Fac'); ob=q('ShaderNodeSeparateXYZ',{0:(q('ShaderNodeTexCoord'),'Object')}); ou=q('ShaderNodeOutputMaterial'); mx=q('ShaderNodeMixShader',{0:fo,1:q('ShaderNodeBsdfTransparent'),2:q('ShaderNodeBsdfPrincipled',{'Base Color':(.5,.4,.34,1),'Metallic':1.,'Roughness':.35})}); rm.node_tree.links.new(mx.outputs[0],ou.inputs[0]); fr=[o for o in r.children_recursive if o.name.split('.')[0] in('aneis','longarinas','raios','t','gondola','motor','bico')]
  def pos(t): k=t/(n/30); return P(lerp(6,26,k),lerp(-1.5,1.2,k),lerp(1.2,3.4,k)+.1*sin(t)),(.02*sin(t),-.05,math.atan2(f.y,f.x)+.62-.15*k)
  def fn(t,fr_):
    k=t/(n/30); r.location,r.rotation_euler=pos(t); setburn(R,fr_,xf(t)); cam=P(-27,lerp(-1,.5,k),lerp(-3.5,-2.,k))+shake(t,.05); look(c,cam,P(20,.3,lerp(2.2,4.0,k))); out=[(r,'location','rotation_euler'),(c,'location','rotation_quaternion')]; fa=1-ss(t1-.7,t1+.25,t)
    for o in fr: o['fade']=float(fa); out.append((o,'["fade"]'))
    for i,q in enumerate(cs): q.location=base[i]+rt*((.2,.25,.4,.5,.9,1.,3.)[i]*t); face(q,cam); out.append((q,'location','rotation_quaternion'))
    return out
  bpy.context.view_layer.update(); hidebits(R,xf,n); bake(fn,n)
  def src(g,N_2,tb,cy):
    o=[]; a=g.uniform(0,6.28,N_2); j=g.normal(0,.5,N_2)
    for i,v in enumerate(tb): p,e=pos(max(0,v)); x=min(10.2,xf(max(0,v))+1+j[i]); rd=float(prof((10.29-x)/24.5)); o.append((Matrix.Translation(p)@Euler(e).to_matrix().to_4x4())@Vector((x,rd*cos(a[i]),rd*sin(a[i]))))
    return np.array(o)
  embers(1100,src,((*(-rt*1.2+f*.5)[:2],1.0),(.5,.5,.6)),(.9,2.6),(.02,.05),1.8,4,t0,t1+.5,70.); return s,n
# ------------------------------------------------------------ R: um pontinho de luz
def s_R(pct,spp):
  n=N_('R'); s=reset(pct=pct,spp=spp or 12,exp=.15); world((.003,.004,.008),1.); piso(0,(.014,.014,.018),.16); C=Vector((0,0,.85)); col=(1,.60,.26); nuc=lathe([(0,.030),(.021,.021),(.030,0),(.021,-.021),(0,-.030)],24,'nuc',emis('nuc',col,90)); pl=light('POINT',C,None,0,col,.05); c=camera(50,1.6); tp=rel('R',W('r','pontinho'))-.15; te=rel('R',TM['dur'])-.55; gl_=card(1.5,1.5,mat('halo',lambda q,m:q('ShaderNodeAddShader',{0:q('ShaderNodeBsdfTransparent'),1:q('ShaderNodeEmission',{'Color':(1,.42,.12,1),'Strength':q.m('MULTIPLY',q.m('POWER',q.ramp(q('ShaderNodeTexGradient',{'Vector':q('ShaderNodeMapping',{'Vector':(q('ShaderNodeTexCoord'),'UV'),'Location':(-1,-1,0),'Scale':(2,2,2)})},gradient_type='SPHERICAL'),[(0,0.),(1,1.)]),3.2),(q('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='fade'),'Fac'))})})),C)
  ps=lambda t:C+Vector((.16*sin(t*.9)*(1-ss(tp-1,tp,t)),.1*sin(t*1.3),.05*sin(t*1.7)+.5*(1-eo(t/1.6))))
  def fn(t,f):
    a=ss(0,.9,t)*(.55+.45*ss(tp,tp+.9,t))*(1+.08*sin(t*13)+.05*sin(t*31))+5*ss(te,te+.45,t)**2; p=ps(t); nuc.location=p; pl.location=p; pl.data.energy=26*a; pl.data.keyframe_insert('energy',frame=f); nuc.scale=(max(.01,.6+.5*a),)*3; gl_.location=p; gl_['fade']=float(.6*a); k=t/(n/30); cam=l3((-1.3,-5.6,1.55),(.25,-3.6,1.05),eio(k*.9+.05))+shake(t,.008); look(c,cam,p*.6+C*.4); face(gl_,cam); c.data.dof.focus_distance=(cam-p).length; c.data.dof.keyframe_insert('focus_distance',frame=f); return [(c,'location','rotation_quaternion'),(nuc,'location','scale'),(pl,'location'),(gl_,'location','rotation_quaternion','["fade"]')]
  bake(fn,n); g=np.random.default_rng(4); N1=900; P0=g.uniform((-2.4,-3.2,.02),(2.4,2.6,2.6),(N1,3)); ph=g.uniform(0,6.28,N1); um=pbr('po',(.9,.85,.8),.6)
  parts(lambda t:(P0+np.stack([.10*np.sin(t*.5+ph),.08*np.cos(t*.4+ph*2),.06*np.sin(t*.7+ph*3)],1),np.zeros((N1,3)),np.full(N1,.0032)*(.5+.9*(ph/6.28)),np.ones(N1)),um,'poeira')
  embers(150,lambda q,N,tb,cy:np.array([ps(max(0,v)) for v in tb])+q.normal(0,.02,(N,3)),((0,0,.10),(.22,.22,.22)),(.8,2.),(.0025,.006),.18,5,.2,9.,70.,acc=(0,0,-.12)); return s,n
