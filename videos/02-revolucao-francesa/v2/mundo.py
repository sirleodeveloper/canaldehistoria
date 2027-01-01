# mundo.py cena ini fim pasta [passo] : cenas 3D da Revolução Francesa. Tempos em quadros, a partir do começo de cada cena.
import sys,os,json; A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(A,'../../../motor')); from mundo3d import *; import cv2,numpy as np
ARTE=os.path.join(A,'../arte/'); cena,ini,fim,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; passo=int(sys.argv[5]) if len(sys.argv)>5 else 1; K=json.load(open(A+'/tempos.json')); RG=random.Random(4); AM=int(os.environ.get('AM','14'))
def disco(esp=.1,n=96,verso=True):
    """moeda com borda serrilhada; frente = luís de ouro, verso = retrato do rei"""
    fr=decalque(ARTE+'moeda.png',metal=.92,rug=.22,relevo=.007,gama=.85); ve=decalque(ARTE+'medalhao.png',metal=.15,rug=.35,relevo=.006) if verso else fr; bo=mat('borda',(.95,.66,.26),1.,.28); V=[];F=[];uv=[];MI=[]
    R=[(1.,-esp/2+.02),(1.,esp/2-.02),(.985,esp/2),(.985,-esp/2)]
    for r,z in R:
        for i in range(n): a=i/n*2*math.pi; q=r*(1+(.006 if i%2 and r==1. else 0)); V.append((q*math.cos(a),z,q*math.sin(a))); uv.append((.5+.5*r*math.cos(a),.5+.5*r*math.sin(a)))
    for a,b in((0,1),(1,2),(3,0)):
        for i in range(n): j=(i+1)%n; F.append((a*n+i,a*n+j,b*n+j,b*n+i)); MI.append(0)
    F.append(tuple(3*n+i for i in range(n))); MI.append(1); F.append(tuple(2*n+i for i in range(n))[::-1]); MI.append(2)
    o=malha('moeda',V,F,uv); [o.data.materials.append(m) for m in(bo,fr,ve)]
    for p,i in zip(o.data.polygons,MI): p.material_index=i; p.use_smooth=i==0
    l=o.data.uv_layers[0]
    for p in o.data.polygons:
        if p.material_index==2:
            for i in p.loop_indices: u=l.data[i].uv; l.data[i].uv=(1-u[0],u[1])
    return o
def c_moeda():
    """cai, gira, vem até encher a tela, recua e vira o retrato"""
    nova(alfa=True,amostras=AM,expo=-.35); ceu('mirrored_hall',0.75,2.2); luz('AREA',(-4,-9,5),170,(1,.80,.55),2.5,(0,0,0)); luz('AREA',(5,-3,-3),90,(1,.55,.25),3,(0,0,0)); luz('AREA',(2,4,5),90,(.75,.85,1),3,(0,0,0)); c=camera(50); olha(c,(0,-10,0),(0,0,0)); o=disco(); o2=disco(verso=False); k=K['moeda']
    def q(f):
        t=f/30; a=k['enche']; b=k['vira']; u=min(1,t/a)
        if t<=a: y=-9.12*ss(.45,1,u)**2.2; z=lerp(4.9,0,1-(1-min(1,u/.42))**2)+(.55*math.sin(min(1,max(0,(u-.34)/.4))*math.pi) if u>.34 else 0)-.25*ss(.3,.5,u)*(1-ss(.6,1,u)); g=math.pi*2*2.5*(1-ss(0,.93,u)); x=.35*(1-ss(.3,.9,u)); tl=.5*(1-ss(.4,.95,u))
        else: r=1-(1-min(1,(t-a)/1.15))**2.6; y=lerp(-9.12,-3.55,r); z=lerp(0,.62,ss(0,1.1,t-a)); g=math.pi*ss(b-.2,b+.85,t)+(.10*math.sin((t-b)*1.9)*ss(b+.6,b+1.4,t)); x=0; tl=0
        o.location=(x,y,z); o.rotation_euler=(.12*math.sin(t*2)*(1 if t>a else 0)*.5,tl,g); o2.location=o.location; o2.rotation_euler=o.rotation_euler; o.hide_render=t<=a; o2.hide_render=t>a; [(chave(z,f),z.keyframe_insert('hide_render',frame=f)) for z in(o,o2)]
    rodar(q,ini,fim,out,passo)
def c_chuva():
    """avalanche de moedas; ao contrário, viram os impostos subindo"""
    nova(alfa=True,amostras=AM,expo=-.3); ceu('mirrored_hall',.7,2.2); luz('AREA',(-4,-7,6),300,(1,.74,.45),3,(0,0,0)); c=camera(40,8.2,1.4); olha(c,(0,-10,0),(0,0,0)); b=disco(verso=False); P=[]
    for i in range(150):
        o=b if i==0 else b.copy(); i and bpy.context.collection.objects.link(o); y=RG.uniform(-7.6,7); s=.34; w=(y+10)*.27; o.scale=(s,)*3; P.append((o,RG.uniform(-w,w),y,RG.uniform(2.,19.)*(.6+.05*(y+8)),RG.uniform(-1.5,.5),[RG.uniform(0,6) for _ in'xyz'],[RG.uniform(-9,9) for _ in'xyz']))
    def q(f):
        t=f/30
        for o,x,y,z,v,r,w in P: o.location=(x+.15*math.sin(t*2+r[0]),y,z+v*t-5.2*t*t-1.2*t); o.rotation_euler=[a+e*t for a,e in zip(r,w)]; chave(o,f)
    rodar(q,ini,fim,out,passo)
def c_carta():
    """a carta vem voando dobrada, abre e para diante da câmera"""
    nova(alfa=True,amostras=AM); ceu('mirrored_hall',.55,2.2); luz('AREA',(-4,-6,5),420,(1,.9,.76),1.6,(0,0,0)); luz('AREA',(4,-2,2),90,(1,.62,.35),2,(0,0,0)); c=camera(50); olha(c,(0,-10,0),(0,0,0)); nx,ny=24,96; Wd,Hg=2.8,4.4; fr=decalque(ARTE+'carta.png',rug=.75); ver=mat('verso',(.72,.60,.42),0,.8); N=np.random.default_rng(2); ond=cv2.resize(N.random((7,5)).astype('f4'),(nx+1,ny+1),interpolation=cv2.INTER_CUBIC)-.5; dob=[1/3,2/3]
    def pts(ab,onda,t):
        """perfil da folha: soma dos ângulos nas duas dobras"""
        s=np.linspace(0,1,ny+1); w=.022; d=lambda p:np.clip((s-p)/w+.5,0,1); al=(1-ab)*(3.02*d(dob[0])-0.); be=(1-min(1,ab*1.25))*(3.0*d(dob[1])); a1=(1-ab)*-3.02; ang=np.pi/2*0+a1+al+be+onda*.5*np.sin(s*5+t*5); mid=np.searchsorted(s,.5); yy=np.cumsum(np.sin(ang))*Hg/ny; zz=np.cumsum(np.cos(ang))*Hg/ny; yy-=yy[mid]; zz-=zz[mid]
        x=np.linspace(-Wd/2,Wd/2,nx+1); X,Z=np.meshgrid(x,zz); Y=np.repeat(yy[:,None],nx+1,1)+ond*.16+onda*.25*np.sin(X*1.3+t*6)*np.cos(Z*.8+t*4)+.05*(X/1.4)**2; return np.stack([X,-Y,Z],-1).reshape(-1,3)
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; uv=[(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]; o=malha('carta',pts(0,0,0).tolist(),F,uv,suave=True); k=K['carta']
    m=fr; t_=m.node_tree; g=t_.nodes.new('ShaderNodeNewGeometry'); x=t_.nodes.new('ShaderNodeMixShader'); d=t_.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.66,.53,.36,1); ou=next(n for n in t_.nodes if n.type=='OUTPUT_MATERIAL'); t_.links.new(g.outputs['Backfacing'],x.inputs[0]); t_.links.new(ou.inputs[0].links[0].from_socket,x.inputs[1]); t_.links.new(d.outputs[0],x.inputs[2]); t_.links.new(x.outputs[0],ou.inputs[0]); o.data.materials.append(m)
    def antes(f): t=f/30; ab=ss(k['abre'],k['abre']+.75,t); on=.55*(1-ss(0,k['abre']+1.3,t))+.05; o.data.vertices.foreach_set('co',pts(ab,on,t).astype('f4').ravel()); o.data.update()
    def q(f):
        t=f/30; u=1-(1-min(1,t/k['abre']))**2.2; p=ss(k['abre']+.7,k['perto'],t); o.location=(lerp(-2.6,0,u)+.12*math.sin(t*2.2)*(1-p),lerp(5,-1.2,u)-3.45*p,lerp(4.2,-.35,u)+.1*math.sin(t*2.9)*(1-p)+.3*p); o.rotation_euler=(lerp(1.4,.10,u)*(1-p),lerp(-1.2,.05,u)*(1-p),lerp(2.6,-.14,u)*(1-p)); chave(o,f)
    rodar(q,ini,fim,out,passo,antes)
def fuzil(m=None,comp=1.5,esp=.034):
    """mosquete em volume: contorno da peça do museu, com espessura. Em pé, coronha no chão"""
    a=cv2.imread(ARTE+'fuzil.png',-1); h,w=a.shape[:2]; al=cv2.GaussianBlur((a[...,3]>120).astype('u1')*255,(5,5),0); C,_=cv2.findContours((al>127).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=cv2.approxPolyDP(max(C,key=cv2.contourArea),2.2,True)[:,0].astype(float); n=len(c); k=comp/w; V=[];uv=[]
    for s in(-1,1):
        for x,y in c: V.append((-(y-h*.42)*k,s*esp/2*(.55 if x>w*.45 else 1.),x*k)); uv.append((x/w,1-y/h))
    F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; o=malha('fuzil',V,F,uv,m or decalque(ARTE+'fuzil.png',metal=.25,rug=.34,gama=.9)); b=o.modifiers.new('b','BEVEL'); b.width=.004; b.segments=2; b.limit_method='ANGLE'; return o
def c_fuzis():
    """trinta mil fuzis em formação: 1 voo entre eles, 2 sobe e mostra a multidão, 3 mergulha num cano"""
    nova(amostras=AM,expo=.0); k=K['fuzis']; nv=(.62,.27,.11); degrade(nv,(.20,.13,.13),(.018,.028,.055),.8); luz('SUN',(0,0,5),5.5,(1,.52,.22),1.2,None).rotation_euler=(rad(80),0,rad(163)); luz('SUN',(0,0,5),.35,(.45,.6,1),20).rotation_euler=(rad(40),0,rad(-40))
    ch=textura('cobblestone_floor_08',(.35,)*3,(.75,.78,.9),.03,brilho=.6); nevoa(ch,nv,95); bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(ch)
    m=decalque(ARTE+'fuzil.png',metal=.25,rug=.3,gama=.9); nevoa(m,nv,95); base=fuzil(m); va=[]
    # uma face pequena por fuzil dá posição, giro e leve inclinação
    nx,ny=150,200; dx,dy=.34,.52; V=[];F=[]
    for j in range(ny):
        for i in range(nx):
            if abs(i-nx/2+.5)<1.2 and j<60: continue
            x=(i-nx/2+.5)*dx+RG.gauss(0,.018); y=j*dy+RG.gauss(0,.03); g=RG.gauss(0,.16)+(math.pi if RG.random()<.0 else 0); R=Matrix.Translation((x,y,0))@Euler((RG.gauss(0,.022),RG.gauss(0,.022),g)).to_matrix().to_4x4(); b=len(V); V+=[tuple(R@Vector(p)) for p in((-.01,-.01,0),(.01,-.01,0),(.01,.01,0),(-.01,.01,0))]; F.append((b,b+1,b+2,b+3))
    G=malha('campo',V,F); G.instance_type='FACES'; G.show_instancer_for_render=False; base.parent=G; alvo=(0.,k['alvo_y'],1.505); herói=fuzil(m); herói.location=(-.012,alvo[1],0)
    # bandeirolas de névoa baixa ficam para a composição
    c=camera(26,3.,2.2); a,b,d=k['sobe'],k['mergulha'],k['fim']
    def q(f):
        t=f/30; u=ss(a-.25,b,t); v=ss(b-.15,d,t)**1.7; p0=Vector((.03,-1.4+1.9*t,1.02+.05*math.sin(t*2))); l0=p0+Vector((.06*math.sin(t*1.6),3,.10)); p1=Vector((.0,-3.8+.5*t,4.3)); l1=Vector((0,16,.2)); p=p0.lerp(p1,u); l=l0.lerp(l1,u); p2=Vector((alvo[0],alvo[1]-.0001,lerp(4.3,1.535,v))); 
        if v>0: p=p.lerp(Vector((alvo[0],alvo[1]-lerp(5.,.004,v),p2.z)),ss(0,.55,v)); l=l.lerp(Vector((alvo[0],alvo[1],1.40)),ss(0,.35,v))
        olha(c,p,l,.05*math.sin(t*1.3)*(1-v)+1.2*v*v); c.data.dof.use_dof=True; c.data.dof.focus_distance=max(.03,lerp(lerp(1.6,9,u),(Vector(alvo)-p).length,v)); chave(c,f); c.data.dof.keyframe_insert('focus_distance',frame=f)
    rodar(q,ini,fim,out,passo,pontos=dict(boca=(alvo[0],alvo[1],1.5)))
def c_canhao():
    """o canhão do povo diante da Bastilha: recua a cada disparo"""
    nova(amostras=AM,expo=.2); k=K['canhao']; degrade((.20,.14,.11),(.10,.09,.10),(.03,.04,.06),.7); luz('SUN',(0,0,5),2.6,(1,.60,.34),3).rotation_euler=(rad(70),0,rad(48)); nv=(.25,.19,.16)
    ch=textura('cobblestone_floor_08',(.45,)*3,(.8,.78,.8),.05,brilho=.7); nevoa(ch,nv,26); bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(ch)
    im=cv2.imread(ARTE+'bastilha.jpg'); h,w=im.shape[:2]; L=44.; fu=decalque(ARTE+'bastilha.jpg',rug=1,emis=.34,gama=1.25); fu.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0; H_=L*h/w; malha('fundo',[(-L/2,0,0),(L/2,0,0),(L/2,0,H_),(-L/2,0,H_)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],fu).location=(2.9,24,-8.4)
    pai,O=modelo('cannon_01'); bpy.context.view_layer.update(); P=[o.matrix_world@Vector(v) for o in O for v in o.bound_box]; mi=[min(p[i] for p in P) for i in range(3)]; ma=[max(p[i] for p in P) for i in range(3)]; print('CANHAO',mi,ma,[o.name for o in O]); pai.rotation_mode='XYZ'
    for o in O: o.hide_render=o.name.startswith('wdg')
    fl=luz('POINT',(0,0,0),0,(1,.55,.22),.25); c=camera(30,4.2,2.8)
    def q(f):
        t=f/30; rec=0; e=0
        for s in k['tiros']:
            if t>=s: u=t-s; rec=max(rec,.62*(1-math.exp(-u*22))*math.exp(-u*1.9)); e+=math.exp(-u*16)
        g=k['giro']; dx,dy=-math.sin(g),math.cos(g); pai.location=(k['x']-dx*rec,k['y']-dy*rec,0); pai.rotation_euler=(-.05*rec,0,g); fl.location=(k['x']+dx*(1.15-rec),k['y']+dy*(1.25-rec),.72); fl.data.energy=e*2600; chave(pai,f); chave(fl,f,'location'); fl.data.keyframe_insert('energy',frame=f)
        u=t/k['dur']; tr=.035*e; olha(c,(lerp(-2.1,-1.35,ss(0,1,u))+tr*math.sin(t*90),lerp(-3.9,-3.1,ss(0,1,u)),lerp(.85,1.25,ss(0,1,u))+tr*math.cos(t*77)),(lerp(.25,.5,u),2.4,lerp(1.55,1.9,u)),.02*math.sin(t*3)+.02*e); chave(c,f)
    rodar(q,ini,fim,out,passo,pontos=dict(boca=lambda:fl.location,chao=(0,0,0),torre=(2.9+44*.02,24,9)))
def arco(r,y0,n=18): return [(r*math.cos(a),y0+r*math.sin(a)) for a in [math.pi*i/n for i in range(n+1)]]
def parede(furo_r,furo_h,larg,alt,prof,m,y=0.,corte=None):
    """muro com porta em arco: contorno com recorte, extrudado"""
    A_=arco(furo_r,furo_h); E=[(furo_r,0)]+A_+[(-furo_r,0)]; X=[(larg,0),(larg,alt),(-larg,alt),(-larg,0)]; P=E+X[::-1]; n=len(P); V=[(x,y,z) for x,z in P]+[(x,y+prof,z) for x,z in P]; 
    F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]; return malha('muro',V,F,None,m)
def c_ponte():
    """a ponte levadiça cai na nossa direção; entramos; sete lanternas acendem, uma por preso"""
    nova(amostras=AM,expo=.55); k=K['ponte']; ceu('dikhololo_night',.35,2.); pe=textura('medieval_blocks_05',(.33,)*3,(.62,.68,.80),.10,brilho=.34); pv=textura('medieval_blocks_05',(.42,)*3,(.66,.68,.74),.08,brilho=.36); ma=textura('dark_wooden_planks',(.55,)*3,(1.5,1.15,.85),.03,brilho=1.2); fe=mat('ferro',(.055,.05,.05),.9,.42); ch=textura('cobblestone_floor_08',(.5,)*3,(.7,.68,.7),.04,brilho=.5)
    R_,H_=1.55,2.5; parede(R_,H_-.35,14,16,1.6,pe); bpy.ops.mesh.primitive_plane_add(size=60,location=(0,-29.95,-.02)); bpy.context.object.data.materials.append(ch)
    for i in range(15): a=math.pi*(i+.5)/15; b=caixa(((R_+.24)*math.cos(a),-.06,H_-.35+(R_+.24)*math.sin(a)),(.5,.34,.40),pv,.03); b.rotation_euler=(0,-a,0)
    for s in(-1,1):
        for j in range(5): caixa((s*(R_+.24),-.06,.25+j*.5),(.52+.08*(j%2),.34,.48),pv,.03)
    # corredor abobadado
    n=14; prof=k['fundo']; P=[(R_,0)]+arco(R_,H_-.35,n)+[(-R_,0)]; V=[(x,y,z) for y in(1.55,prof) for x,z in P]; q_=len(P); malha('tunel',V,[(i,i+1,i+1+q_,i+q_) for i in range(q_-1)],None,pv); caixa((0,prof/2,-.05),(2*R_+.2,prof,.1),ch); caixa((0,prof+.2,2),(6,.4,6),pv)
    for y in range(4,int(prof),4):                                    # arcos de reforço
        for i in range(13): a=math.pi*(i+.5)/13; b=caixa(((R_-.08)*math.cos(a),y,H_-.35+(R_-.08)*math.sin(a)),(.2,.42,.40),pe,.02); b.rotation_euler=(0,-a,0)
        for s in(-1,1): caixa((s*(R_-.08),y,1.07),(.2,.42,2.15),pe,.02)
    # sete portas de cela com lanterna
    LU=[];brasa=[]
    for i in range(7):
        s=-1 if i%2==0 else 1; y=3.1+i*(prof-5.2)/6.4; y=y+.55 if abs(y/4-round(y/4))*4<.55 else y
        caixa((s*(R_-.03),y,.98),(.12,.92,1.96),ma,.015); [caixa((s*(R_-.10),y,z),(.03,.94,.09),fe,.005) for z in(.35,1.25)]; caixa((s*(R_-.11),y,1.55),(.04,.42,.34),mat('vao',(.01,.008,.006),0,1)); [caixa((s*(R_-.14),y-.15+.1*j,1.55),(.022,.022,.36),fe) for j in range(4)]
        e=mat(f'brasa{i}',(1,.5,.15),0,1,(1,.42,.10),0.); bpy.ops.mesh.primitive_uv_sphere_add(radius=.055,location=(s*(R_-.26),y-.62,2.02),segments=12,ring_count=8); bpy.context.object.scale=(1,1,1.5); bpy.context.object.data.materials.append(e); caixa((s*(R_-.24),y-.62,2.20),(.2,.2,.03),fe); caixa((s*(R_-.24),y-.62,1.87),(.17,.17,.03),fe); [caixa((s*(R_-.24)+a*.075,y-.62+b*.075,2.03),(.012,.012,.32),fe) for a in(-1,1) for b in(-1,1)]; brasa.append(e.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']); LU.append(luz('POINT',(s*(R_-.30),y-.62,2.02),0,(1,.50,.20),.06))
    # ponte: tábuas, ferragens e rebites presos ao eixo
    eixo=bpy.data.objects.new('eixo',None); bpy.context.collection.objects.link(eixo); eixo.location=(0,-.30,.04); LB,AB=3.5,4.75; PR=[]
    for i in range(9): PR.append(caixa((-LB/2+LB/9*(i+.5),0,AB/2),(LB/9-.018,.13,AB-RG.uniform(0,.03)),ma,.012))
    for z in(.35,1.7,3.05,4.4): PR.append(caixa((0,-.085,z),(LB,.05,.17),fe,.008)); PR+= [caixa((-LB/2+.2+j*.345,-.12,z),(.07,.05,.07),fe,.02) for j in range(10)]
    for o in PR: o.parent=eixo
    el=[]
    bpy.ops.mesh.primitive_torus_add(major_radius=.062,minor_radius=.017,major_segments=14,minor_segments=7); b0=bpy.context.object; b0.data.materials.append(fe)
    for s in(-1,1):
        for j in range(58): o=b0 if not el else b0.copy(); el and bpy.context.collection.objects.link(o); o.scale=(1,1.55,1); el.append((o,s,j))
    luz('AREA',(6,-5,12),520,(.38,.55,1),3,(0,0,3)); [luz('POINT',(s*3.05,-.75,2.5),190,(1,.44,.15),.12) for s in(-1,1)]; fr=luz('POINT',(.4,-4.5,.7),120,(1,.45,.16),.3); luz('AREA',(0,prof-.3,1.9),26,(.35,.5,1),1.6,(0,0,1.2)); luz('AREA',(0,1.,2.3),9,(.45,.55,1),1.2,(0,8,0)); c=camera(24,5,4.)
    cai=k['cai']
    def q(f):
        t=f/30; u=min(1,max(0,(t-cai)/.62)); a=rad(90)*u**2.5; x=t-cai-.62
        if x>0: a-=.075*math.exp(-x*6)*abs(math.sin(x*15))
        a=max(a,.02+.012*math.sin(t*40)*ss(cai-.5,cai,t)*(t<cai)); eixo.rotation_euler=(a,0,0); chave(eixo,f)
        for o,s,j in el:
            p0=Vector((s*1.25,-.1,4.75)); R=Euler((a,0,0)).to_matrix(); p1=eixo.location+R@Vector((s*1.25,-.16,4.35)); w=j/57; d=(p1-p0); L=d.length; fo=max(0,1-L/5.9); p=p0.lerp(p1,w)-Vector((0,0,1))*fo*1.5*4*w*(1-w); dx=d.lerp(Vector((0,0,-1)),0)-Vector((0,0,1))*fo*1.5*4*(1-2*w); o.location=p; o.rotation_euler=((dx.to_track_quat('Y','Z'))@Euler((0,math.pi/2*(j%2)+.3*math.sin(j),0)).to_quaternion()).to_euler(); o.hide_render=j>int(L/5.6*57)+14; chave(o,f); o.keyframe_insert('hide_render',frame=f)
        fr.data.energy=120*(1+.25*math.sin(t*21)+.15*math.sin(t*37)); fr.data.keyframe_insert('energy',frame=f)
        for i,(l,b) in enumerate(zip(LU,brasa)): on=ss(k['luzes'][i],k['luzes'][i]+.10,t); g=on*(1+.10*math.sin(t*17+i*2)+1.2*math.exp(-max(0,t-k['luzes'][i])*9)); l.data.energy=210*g; l.data.keyframe_insert('energy',frame=f); b.default_value=30*g; b.keyframe_insert('default_value',frame=f)
        x=max(0,t-cai-.60); tr=.10*math.exp(-x*5)*(t>cai+.6); v=ss(cai+.75,k['dentro'],t); z=ss(k['dentro']-.35,k['fim'],t); y=lerp(-10.2,-8.6,ss(0,cai+.6,t)); y=lerp(y,2.,v**1.25); y=lerp(y,prof-5.2,z*.98); h=lerp(1.35,1.62,v)+.03*math.sin(y*2.6)*ss(0,.3,v); h+=lerp(1.0,0,ss(0,cai+.3,t)); olha(c,(.10*math.sin(y*.55)+tr*math.sin(t*95),y,h+tr*math.cos(t*83)),(.06*math.sin(y*.3+1),y+6,lerp(lerp(2.9,2.3,ss(0,cai,t)),1.62,v)),.025*math.sin(t*1.7)+tr*.3); c.data.lens=lerp(27,20,v); c.data.dof.focus_distance=lerp(8.5,4,v); chave(c,f); c.data.keyframe_insert('lens',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f)
    rodar(q,ini,fim,out,passo,pontos=dict(te=(-3.05,-.6,2.5),td=(3.05,-.6,2.5),chao=(0,-5.1,0),fim=(0,prof,1.6)))
def cacos(n,imp,r=1.):
    """quebra um disco em cacos (Voronoi), menores perto do golpe"""
    S=[]
    for i in range(n): a=RG.uniform(0,6.283); d=RG.random()**1.7*1.5; S.append((imp[0]+d*math.cos(a),imp[1]+d*math.sin(a)))
    S=[p for p in S if p[0]**2+p[1]**2<1.15]; C=[]
    for i,p in enumerate(S):
        P=[(r*math.cos(a),r*math.sin(a)) for a in [j/72*2*math.pi for j in range(72)]]
        for j,q in enumerate(S):
            if i==j: continue
            m=((p[0]+q[0])/2,(p[1]+q[1])/2); n_=(q[0]-p[0],q[1]-p[1]); D=lambda w:(w[0]-m[0])*n_[0]+(w[1]-m[1])*n_[1]; N=[]
            for a,b in zip(P,P[1:]+P[:1]):
                da,db=D(a),D(b)
                if da<=0: N.append(a)
                if da*db<0: u=da/(da-db); N.append((a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1])))
            P=N
            if len(P)<3: break
        if len(P)>=3: C.append(P)
    return C
def c_rei():
    """retrato do rei à luz de vela; na palavra revolução o golpe estilhaça tudo"""
    nova(alfa=True,amostras=AM,expo=.3); k=K['rei']; ceu('fireplace',.10,1.); fr=decalque(ARTE+'medalhao.png',metal=.12,rug=.28,relevo=.006); lado=mat('lado',(.75,.48,.18),1,.35); CC=[]; imp=(.25,.18); esp=.09
    for P in cacos(95,imp):
        n=len(P); cx=sum(p[0] for p in P)/n; cz=sum(p[1] for p in P)/n; V=[(x-cx,s*esp/2,z-cz) for s in(-1,1) for x,z in P]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]; o=malha('caco',V,F,[(.5+x/2,.5+z/2) for _ in(0,1) for x,z in P]); o.data.materials.append(fr); o.data.materials.append(lado)
        for p in o.data.polygons[1:]: p.material_index=1
        d=math.hypot(cx-imp[0],cz-imp[1])+.12; g=Vector(((cx-imp[0])/d,0,(cz-imp[1])/d)); v=g*RG.uniform(1.2,2.6)/(d+.35)+Vector((RG.uniform(-.4,.4),-RG.uniform(1.2,7.5)/(d+.5),RG.uniform(.2,1.8))); CC.append((o,cx,cz,v,Vector([RG.uniform(-7,7) for _ in'xyz']),d))
    pai,O=modelo('wooden_candlestick'); cera=mat('cera',(.85,.72,.50),0,.45); cera.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.35; cera.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(.3,.15,.06); bpy.context.view_layer.update(); al=max((o.matrix_world@Vector(v)).z for o in O for v in o.bound_box); es=1.35/al; pai.scale=(es,)*3; print('CASTIÇAL',al); VX,VY,VZ=.95,-1.5,-2.75; pai.location=(VX,VY,VZ)
    bpy.ops.mesh.primitive_cylinder_add(radius=.085,depth=.95,location=(VX,VY,VZ+1.35+.36),vertices=32); vela=bpy.context.object; vela.data.materials.append(cera); b=vela.modifiers.new('b','BEVEL'); b.width=.02; b.segments=3; bpy.ops.object.shade_smooth(); ch=(VX,VY,VZ+1.35+.36+.475); pav=caixa((ch[0],ch[1],ch[2]+.03),(.012,.012,.08),mat('pavio',(.02,.01,.01),0,1)); print('CHAMA',ch); L=luz('POINT',(ch[0],ch[1]-.05,ch[2]+.18),60,(1,.52,.22),.07)
    at=luz('AREA',(0,5,-1),0,(1,.30,.08),5,(0,0,0)); al_=luz('AREA',(-4,-5,3),0,(1,.42,.14),2,(0,0,0)); c=camera(50); G=[vela,pav]+[pai]; B0=[o.location.copy() for o in G]
    def q(f):
        t=f/30; x=t-k['quebra']; rr=.022*math.sin(t*1.5)
        for o,cx,cz,v,w,d in CC:
            e=max(0,x-d*.05); ec=e if e<.10 else .10+(e-.10)*.42; o.location=(cx*math.cos(rr)+v.x*ec*1.6,-.0+v.y*ec*1.35,.42+cz+rr*cx+v.z*ec*1.6-2.6*ec*ec); o.rotation_euler=(w.x*ec,-rr+w.y*ec,w.z*ec); chave(o,f)
        L.data.energy=75*(1+.10*math.sin(t*13)+.07*math.sin(t*29))*(1-ss(0,.25,x)); L.data.keyframe_insert('energy',frame=f); r=ss(k['clareia'],k['quebra'],t); at.data.energy=380*r+1500*(x>0)*math.exp(-max(0,x)*1.5); al_.data.energy=70*r+500*(x>0)*math.exp(-max(0,x)*3); [l.data.keyframe_insert('energy',frame=f) for l in(at,al_)]
        for o,b in zip(G,B0): e=max(0,x); o.location=b+Vector((1.2*e,-.8*e,1.5*e-4.5*e*e)); o.rotation_euler=(e*2,e*2.6,0); chave(o,f)
        olha(c,(lerp(.35,0,ss(0,k['quebra'],t)),lerp(-9.0,-6.5,ss(0,k['quebra'],t)),-.3),(.10,0,-.18)); chave(c,f)
    rodar(q,ini,fim,out,passo,pontos=dict(chama=lambda:vela.location+Vector((0,0,.55)),centro=(0,0,.42)))
globals()['c_'+cena]()
