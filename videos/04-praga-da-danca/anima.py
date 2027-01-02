"""Vídeo 4, a praga da dança: as colagens aprovadas em movimento. Uso: ver motor/animacao.py
A mulher é um boneco articulado e dança na batida da música (120 por minuto; depois de "só piorou", 90)."""
import quadros; from quadros import *; from animacao import *; from mulher import peca
S0=33.55                                                                     # aqui a música e a dança ficam lentas
bt=lambda t:(t-.05)/.5 if t<S0 else (S0-.05)/.5+(t-S0)*1.5                   # batidas contadas desde o começo
# ---------------------------------------------------------------- boneco
@guarda(None)
def partes():
    o={}
    for n,j in(('corpo',(480,700)),('braco',(360,390)),('perna',(330,1060))):
        i=peca(n); ys,xs=np.where(i[...,3]>.02); y0,x0=ys.min(),xs.min(); c=i[y0:ys.max()+1,x0:xs.max()+1]; r=recorte(c,13,3); pv=(j[0]-x0,j[1]-y0)
        for q,a,d in(('',c,0),('b',r,19)):
            o[n+q]=Cam(a,q=='b',(pv[0]+d,pv[1]+d)); w=a.shape[1]
            if n!='corpo': o[n+q+'d']=Cam(a[:,::-1].copy(),q=='b',(w-1-pv[0]-d,pv[1]+d))
    return o
JU=dict(pd=(590,1050),pe=(330,1060),bd=(655,392),be=(360,390))
def junta_(x,y,k,rot,inc,sx,j,d=(0,0),th=0):
    """posição na tela de um ponto do boneco (d: deslocamento no membro girado th)"""
    a=math.radians(-rot); b=math.radians(inc); vx,vy=JU[j][0]-480,JU[j][1]-700
    if j[0]=='b': vx,vy=vx*math.cos(b)-vy*math.sin(b),vx*math.sin(b)+vy*math.cos(b)
    q=math.radians(th); vx+=d[0]*math.cos(q)-d[1]*math.sin(q); vy+=d[0]*math.sin(q)+d[1]*math.cos(q); vx*=sx; return x+k*(vx*math.cos(a)-vy*math.sin(a)),y+k*(vx*math.sin(a)+vy*math.cos(a))
def boneca(F,x,y,k,rot,pose,sx=1,al=1.,alt=1.6):
    """pose=(braço esq, braço dir, perna esq, perna dir, tronco); x,y = cintura"""
    if al<1: return F*(1-al)+boneca(F.copy(),x,y,k,rot,pose,sx,1.,alt)*al if al>0 else F
    be,bd,pe,pd,inc=pose; P=partes(); o=[('perna','d','pd',pd),('perna','','pe',pe),('braco','d','bd',bd),('corpo','',None,inc),('braco','','be',be)]
    for bo in('b',''):
        for n,l,j,th in o:
            X,Y=(x,y) if j is None else junta_(x,y,k,rot,inc,sx,j); poe(F,P[n+bo+l],X,Y,k,rot-sx*th,sx,alt=alt)
    return F
POS=[(8,-128,-24,-12,-3),(78,-100,8,-56,4),(28,-142,-28,-16,-4),(98,-112,4,-52,3),(52,-88,-22,-18,-3),(88,-138,12,-58,5)]
def danca(b,f=1.):
    """pose e salto na batida b; f amansa o movimento. devolve pose, subida, giro"""
    i=int(math.floor(b)); q=b-i; e=ease(0,.62,q); o=.10*math.sin(math.pi*cl((q-.45)/.55)); A_,B_=POS[i%6],POS[(i+1)%6]; c=(0,-15,-4,-14,0); p_=tuple(m+(lp(u,v,e+o)-m)*f for u,v,m in zip(A_,B_,c)); return p_,-52*f*math.sin(math.pi*q)**.8,f*lp((-5,5)[i%2],(5,-5)[i%2],e)
def ela_(F,t,x,y,k,f=1.,rot=0,sx=1,al=1.,rastro=0.,alt=1.6):
    if rastro>0:
        for d,a in((.26,.20),(.13,.34)): p_,h,r=danca(bt(t-d),f); F=boneca(F,x+d*190*(-1)**int(bt(t)),y+h*k,k,rot+r,p_,sx,a*rastro)
    p_,h,r=danca(bt(t),f); return boneca(F,x,y+h*k,k,rot+r,p_,sx,al,alt-h/40)
# ---------------------------------------------------------------- os outros dançarinos
NO=['par1','par2','par9','par6','par10','par11','homem5','durer','par8','par5']
@guarda(None)
def gente(n,h=620,b=9): i=recorte(fig(n,h=h),b,3); return Cam(i,True,(i.shape[1]/2,i.shape[0]*.96))
def pula(F,c,x,y,t,ph=0,k=1.,sx=1,f=1.,rot=0,al=1.,am=34):
    b=bt(t)+ph; q=b%1; s=(-1)**int(b); return poe(F,c,x,y-am*k*f*math.sin(math.pi*q)**.8,k,rot+f*5*s*math.cos(math.pi*q),sx,al,alt=1+1.3*f*math.sin(math.pi*q))
def brota(t,t0,d=.28): q=cl((t-t0)/d); return 0 if q<=0 else 1+2.2*(q-1)**3+1.2*(q-1)**2
def faixa(w,h,cor,s=5): return Cam(guache(w,h,cor,s))
# ---------------------------------------------------------------- 1 a mulher
T1=dict(mil=p('a','mil')-.12,mul=p('a','mulher'),e=p('a','e')+.0,par=p('a','parar')-.06,fim=J['b']['s']-.34)
@guarda(None)
def g1(): return dict(bg=fundo(11,.55,'ab',-1.5),oc=faixa(960,1420,OCRE),vd=faixa(960,1420,VERDE,7),ano=T_('1518',230,ang=0,mx=70),sem=T_('Sem parar',170,ang=0,mx=64))
def s1(t):
    g=g1(); z=1.95-.95*ease(.1,1.9,t)+.02*t; cam=(540,lp(640,960,ease(.1,1.9,t)),z,lp(4,0,ease(0,1.9,t))); F=chao(g['bg'],0,-5*t,1.06+.25*(z-1)); W(F,g['oc'],540,900,cam); te=T1['e']-.1
    if t>te: a=sai(te,te+.3,t); W(F,g['vd'],540+1100*(1-a),900,cam,rot=10*(1-a)-1,alt=1+4*(1-a))
    x,y=540,930; X,Y=540+(x-cam[0])*z,960+(y-cam[1])*z; F=ela_(F,t,X,Y,.92*z,rot=cam[3],rastro=ss(te+.2,te+.6,t),f=1.)
    bate(F,g['ano'],330,1610,t,T1['mil'],te,rot=-3,sd=3); bate(F,g['sem'],540,1660,t,T1['par']-.2,rot=-3,sd=4); return F
# ---------------------------------------------------------------- 2 Estrasburgo, sem música, dias e noites
T2=dict(ini=T1['fim'],est=p('b','estrasburgo'),jul=p('b','julho'),nao=p('b','não')-.24,mus=p('b','música'),nem=p('b','nem'),fes=p('b','festa'),ela=p('b','ela')-.26,dias=p('b','dias'),cai=p('b','cair')+.02,can=p('b','cansaço'),ac=p('b','acordava'),dan=p('b','dançava'),fim=J['c']['s']-.1)
BARCO=[(555,845),(680,765),(662,688),(700,742),(742,694),(880,735),(950,730),(1022,798),(1100,822),(1222,785),(1172,872),(1050,905),(850,885),(690,835),(580,856)]
@guarda(None)
def g2():
    c=est('cidade.jpg',.10,.90,.30,.86,1500); h,w=c.shape[:2]; m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[np.int32(BARCO)],255); b=np.dstack([c,cv2.GaussianBlur(m,(0,0),1).astype('f4')/255]); ag=c[905:1005,:]; ag=np.concatenate([ag,ag[::-1],ag,ag[::-1]])[:h-680]; f=c.copy(); a=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),4)[680:,:,None]/255.; f[680:]=f[680:]*(1-a)+ag[:h-680]*a
    sol=np.zeros((420,420,4),'f4'); m=np.zeros((420,420),'u1'); cv2.circle(m,(210,210),112,255,-1,cv2.LINE_AA); [cv2.fillPoly(m,[np.int32([(210+r*math.cos(a+d),210+r*math.sin(a+d)) for r,d in((122,-.14),(195,0),(122,.14))])],255,cv2.LINE_AA) for a in np.arange(0,6.28,.5236)]; sol[...,:3]=np.array([.86,.30,.14])*(.85+.3*ruido(420,420,9,2,3))[...,None]; sol[...,3]=m/255.
    lu=np.zeros((420,420,4),'f4'); m=np.zeros((420,420),'u1'); cv2.circle(m,(210,210),140,255,-1,cv2.LINE_AA); cv2.circle(m,(275,180),120,0,-1,cv2.LINE_AA); lu[...,:3]=np.array([.94,.89,.74])*(.9+.2*ruido(420,420,9,3,3))[...,None]; lu[...,3]=m/255.
    X=xis(820); pa=Cam(recorte(fig('gaita',h=1380),13,3)); return dict(bg=fundo(21,.5,'ba',2),ci=Cam(cartao(f,26,7)),ba=Cam(recorte(caixa(b),5,2)),w=w,h=h,t1=T_('Estrasburgo',160,ang=0,mx=60),t2=T_('Julho',150,CREME,VM,0,mx=54),b2=fundo(22,.55,'ab',-2),vd=faixa(900,1460,VERDE,9),gai=pa,sm=T_('Sem música',160,ang=0,mx=60),sf=T_('Sem festa',170,ang=0,mx=60),oc2=faixa(900,1460,(.34,.10,.09),8),fe=Cam(recorte(fig('par11',h=1150),13,3)),
        b3=fundo(23,.55,'ba',1.5),dia=faixa(1000,1420,OCRE),noi=faixa(1000,1420,(.17,.23,.31),6),sol=Cam(recorte(sol,9,2)),lua=Cam(recorte(lu,9,2)),ds=T_('Dias seguidos',140,ang=0,mx=56),dn=T_('De novo!',180,CREME,VM,0,mx=60))
def s2a(t):
    g=g2(); u=t-T2['ini']; z=1.02+.035*u; cam=(540,960,1,0); F=chao(g['bg'],0,-8*u,1.05+.01*u); x0=560-42*u; r=-1.2; q=math.radians(-r); W(F,g['ci'],x0,900,cam,k=z,rot=r,alt=1.6); bx,by=(890+34*u-g['w']/2)*z,(798+7*math.sin(t*2.4)-g['h']/2)*z; poe(F,g['ba'],x0+bx,900+by,z,r+1.6*math.sin(t*2.1),alt=.6)
    F=ela_(F,t,250,1560,.40,rot=0,alt=1.2); bate(F,g['t1'],500,330,t,T2['est']-.05,rot=-3,sd=3); bate(F,g['t2'],760,1560,t,T2['jul']-.06,rot=2,sd=6); return F
def xis_(F,x,y,w,t,t0,e=42):
    h=w/2; P=lambda a,b:np.stack([np.linspace(a[0],b[0],40)+5*np.sin(np.linspace(0,7,40)),np.linspace(a[1],b[1],40)],1)
    F=risco(F,P((x-h,y-h),(x+h,y+h*.96)),(t-t0)/.14,VM,e); return risco(F,P((x+h,y-h*.97),(x-h,y+h)),(t-t0-.17)/.14,VM,e,0)
def s2b(t):
    g=g2(); u=t-T2['nao']; F=chao(g['b2'],0,-8*u,1.05+.01*u); tx=T2['mus']+.12; tn=T2['nem']-.16; v=ss(tx,tx+.05,t); z=1+.015*u
    poe(F,g['vd'],540,900,z,0); sw=(1-v)*math.sin(math.pi*bt(t)); q=0; poe(F,g['gai'],540+30*q,900-22*(1-v)*abs(sw)+1900*q,z,3.5*sw-22*q,alt=1.8+3*q)
    if t<tn+.3: F=xis_(F,540,820,760*z,t,tx)
    bate(F,g['sm'],540,1660,t,T2['mus']-.1,tn,rot=-3,sd=5)
    if t>=tn: a=sai(tn,tn+.3,t); poe(F,g['oc2'],540-1100*(1-a),900,z,2-10*(1-a),alt=1+4*(1-a)); c=sai(tn+.06,tn+.4,t); poe(F,g['fe'],540-1100*(1-c),900,z,-9*(1-c),alt=1.8+3*(1-c)); F=xis_(F,540,860,780*z,t,T2['fes']+.08); bate(F,g['sf'],540,1660,t,T2['fes']-.1,rot=3,sd=6)
    return treme(F,t,tx+.16,.5,.3)
def giro(t): return math.pi*(3*ease(T2['ela']+.1,T2['cai']+.1,t)*1.0+ease(T2['ac']-.45,T2['ac']+.35,t))
def s2c(t):
    g=g2(); u=t-T2['ela']; F=chao(g['b3'],0,-8*u,1.05+.008*u); th=giro(t); n=.5-.5*math.cos(th); poe(F,g['dia'],540,960); poe(F,g['noi'],540,960,al=n,som=False)
    for c,a in((g['sol'],th),(g['lua'],th+math.pi)):
        x,y=540+400*math.sin(a),880-500*math.cos(a); poe(F,c,x,y,.9,-math.degrees(math.sin(a))*.3+t*8,1,ss(960,800,y) if y>800 else 1.,alt=1.5)
    tc=T2['cai']; q=entra(tc,tc+.42,t,2); lev=ease(T2['ac']-.25,T2['dan']-.15,t); d=q*(1-lev); p0,h,r=danca(bt(t),1-.55*ss(T2['dias'],tc,t)*(1-lev)); p1=(70,-60,-10,-25,0); res=3*math.sin(t*3.2)*d; po=tuple(lp(a,b,d) for a,b in zip(p0,p1)); po=(po[0]+res,po[1]-res,*po[2:])
    ra=ss(T2['dan'],T2['dan']+.4,t); x,y=lp(540,560,d),lp(1060,1330,d)+h*(1-d); k=lp(.84,.82,d); ro=lp(r,82,d)+2*d*math.sin((t-tc)*18)*math.exp(-5*max(0,t-tc-.42))*(t>tc+.42)
    if ra>0: [F:=boneca(F,x+s*170*dd*4,y,k,danca(bt(t-dd))[2],danca(bt(t-dd))[0],1,a*ra) for dd,a,s in((.26,.2,-1),(.13,.34,1))]
    F=boneca(F,x,y,k,ro,po,alt=2.2-1.2*d); bate(F,g['ds'],540,1730,t,T2['dias']-.1,T2['ac']-.2,rot=-3,sd=3); bate(F,g['dn'],540,1700,t,p('b','novo')-.12,rot=-3,sd=7); return treme(F,t,tc+.42,1.)
# ---------------------------------------------------------------- 3 trinta, quatrocentos
T3=dict(ini=T2['fim'],sem=p('c','semana'),tri=p('c','trinta'),ag=p('c','agosto'),qua=p('c','quatrocentos'),fim=J['d']['s']-.34)
@guarda(None)
def g3():
    r=np.random.default_rng(8); o=[]
    for l in range(-8,9):
        for c in range(-5,6):
            x=c*330+(l%2)*165+r.uniform(-40,40); y=l*270+r.uniform(-30,30); d=math.hypot(x/1.0,y/1.5)
            if abs(x)<250 and -420<y<330: continue
            o.append((y,x,NO[(c*3+l*7)%9],r.uniform(.9,1.08),r.choice([-1,1]),r.uniform(0,1)*.25+(c+l)%2*.5,d))
    o.sort(); ps=sorted(range(len(o)),key=lambda i:o[i][6]); od={j:i for i,j in enumerate(ps)}; return dict(bg=fundo(31,.55,'ab',-1.5),oc=faixa(1000,1500,OCRE),f=[(*a,od[i]) for i,a in enumerate(o)],t30=T_('Mais de 30',170,ang=0,mx=60),t400=T_('Talvez 400',190,CREME,VM,0,mx=66))
def s3(t):
    g=g3(); u=t-T3['ini']; a0=T3['ag']-.35; e=ease(a0,T3['qua']+.35,t); z=math.exp(lp(0,math.log(.40),e))*(1+.012*u); F=chao(g['bg'],0,0,1.04+.45*(z-.4)); k0=(.74*z); W(F,g['oc'],540,930,(540,960,z,0)); sl=sai(0,.3,u)
    for y,x,n,k,sx,ph,d,i in g['f']:
        t0=T3['ini']+.30+i*.125 if i<14 else a0+.12+(i-14)*.0135
        b=brota(t,t0); X,Y=540+x*z,1230+y*z
        if b>0 and -350*z<X<1080+350*z and -60<Y<1920+700*z: pula(F,gente(n),X,Y,t,ph,k*z*b,sx)
    F=ela_(F,t,540,lp(1020,1060,e),.80*z**.62,alt=2.2); bate(F,g['t30'],540,1690,t,T3['tri']-.25,a0,rot=-3,sd=4); bate(F,g['t400'],540,1650,t,T3['qua']-.06,rot=-3,sd=5); return F
# ---------------------------------------------------------------- 4 médicos, receita, palco
T4=dict(ini=T3['fim'],san=p('d','sangue'),que=p('d','quente'),rec=p('d','receita')-.28,dan=p('d','dançar'),mais=p('d','mais'),cid=p('d','cidade')-.38,sal=p('d','salões'),mon=p('d','montou'),pal=p('d','palco'),con=p('d','contratou'),mus=p('d','músicos'),fim=S0-.22)
FR=[(588,560),(634,560),(648,650),(688,735),(684,785),(655,806),(582,806),(556,788),(550,740),(578,650)]
@guarda(None)
def g4():
    c=est('medico.jpg',.02,.86,.03,.70,960); h,w=c.shape[:2]; m=np.zeros((h,w),'u1'); cv2.fillPoly(m,[np.int32(FR)],255,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),1.5).astype('f4')/255; x0,x1,y0,y1=530,710,540,820; v=c[y0:y1,x0:x1]*np.array([.95,.20,.13],'f4')
    pa=papel(8,800,1120,(1.,.93,.77)); se=np.zeros((180,180,4),'f4'); mm=np.zeros((180,180),'u1'); cv2.circle(mm,(90,90),80,255,-1,cv2.LINE_AA); se[...,:3]=(.55,.08,.07); cv2.circle(se,(90,90),56,(.70,.16,.12,0),6,cv2.LINE_AA); se[...,3]=mm/255.
    return dict(bg=fundo(41,.5,'ba',2),me=Cam(cartao(c[:1430],26,7)),v=v,mv=m[y0:y1,x0:x1],vx=(x0,y0),sq=T_('Sangue quente',132,CREME,VM,0,mx=60),pa=cartao(pa,16,8),re=TX('Receita',150),da=TX('DANÇAR',190,VERM),ma=TX('MAIS!',250,VERM),se=Cam(se),b3=fundo(43,.55,'ab',-1.5),oc=faixa(1040,1240,OCRE),po=Cam(cartao(quadros.tabuas(520,1240,1,(.46,.30,.18)),8,4)),ta=Cam(tabuas(1060,470)),pm=T_('Palco e músicos',124,ang=0,mx=54),sa=T_('Salões abertos',130,ang=0,mx=54),gai=Cam(recorte(fig('gaita',h=820),11,3)),tam=Cam(recorte(fig('tambor',h=800),11,3)))
def s4a(t):
    g=g4(); u=t-T4['ini']; e=ease(T4['san']-.35,T4['que']+.2,t); z=1+.02*u+.62*e; cx,cy=lp(540,620,e),lp(960,800,e); cam=(cx,cy,z,lp(0,1.5,e)); F=chao(g['bg'],0,-8*u,1.05+.2*(z-1)); W(F,g['me'],540,900,cam,rot=0,alt=1.6)
    n=ease(T4['san']-.15,T4['que']+.35,t)                          # o frasco se enche de vermelho e borbulha
    if n>0:
        h,w=g['mv'].shape; yy,xx=np.mgrid[0:h,0:w].astype('f4'); ni=h-20-n*(h-50)+4*np.sin(xx/13+t*9); a=g['mv']*np.clip(yy-ni,0,1); r=np.random.default_rng(3); v=g['v'].copy()
        for j in range(16): f=(t*r.uniform(.5,1.1)+r.random())%1; cv2.circle(v,(int((r.uniform(40,140)+6*math.sin(t*7+j))*8),int((h-15-f*(h-60))*8)),int(r.uniform(3,9)*8),(.97,.62,.45),2,cv2.LINE_AA,3)
        W(F,Cam(np.dstack([v,a]),False),540-480+g['vx'][0]+w/2,900-715+g['vx'][1]+h/2,cam)
    bate(F,g['sq'],540,1610,t,T4['que']-.08,rot=-3,sd=3); return F
def s4b(t):
    g=g4(); u=t-T4['rec']; F=chao(g['bg'],0,40-8*u,1.05+.01*u); a=sai(T4['rec']+.05,T4['rec']+.55,t); i=g['pa']; h,w=i.shape[:2]; c=max(40,int(h*a)); q=i[:c].copy(); z=1+.02*u; poe(F,Cam(q,True,(w/2,0)),540,900-h/2*z,z,0,alt=1.5)
    if a<.995: ro=np.ones((64,w+30,4),'f4'); ro[...,:3]=np.array([.93,.85,.68])*(.55+.45*np.sin(np.linspace(.25,2.9,64)))[:,None,None]; poe(F,Cam(ro),540,900-h/2*z+c*z,z,alt=2)
    letreiro(F,g['re'],540,530,t,T4['rec']+.26,0); letreiro(F,g['da'],540,790,t,T4['dan']-.05,-3); tm=T4['mais']-.03; letreiro(F,g['ma'],540,1040,t,tm,-3,1+.05*abs(math.sin(math.pi*bt(t))),.16)
    ts=tm+.45
    if t>ts-.12: s=sai(ts-.12,ts+.03,t,2); poe(F,g['se'],690,1310,1+1.2*(1-s),8,1,s,alt=.6+4*(1-s))
    return treme(F,t,tm+.1,1.3)
def s4c(t):
    g=g4(); u=t-T4['cid']; F=chao(g['b3'],0,-8*u,1.05+.01*u); poe(F,g['oc'],540,800,1); ab=ease(T4['sal']-.18,T4['sal']+.42,t); tm=T4['mon']-.02; s=sai(tm,tm+.3,t,3)
    for n,x,y,sx,ph in(('par2',290,1180,1,0),('par11',800,1180,1,.5),('par9',545,1110,1,.25)): pula(F,gente(n,700,10),x,y,t,ph,1. if n!='par9' else .86,sx)
    if ab<1:
        for l in(-1,1): poe(F,Cam(g4p(),True,(0 if l<0 else 536,620)),540+l*528,800,1,0,max(.02,math.cos(ab*1.52)),luz=1-.35*ab,alt=2+3*ab)
    if t>tm: poe(F,g['ta'],540,1480+900*(1-s),1,3*(1-s),alt=1.5+3*(1-s))
    for c,x,y,t0,ph in((g['gai'],250,1190,T4['con']-.05,0),(g['tam'],820,1200,T4['mus']-.38,.5)):
        if t>t0: a=sai(t0,t0+.32,t); q=bt(t)+ph; poe(F,c,x+(-900 if x<540 else 900)*(1-a),y-16*abs(math.sin(math.pi*q)),1,2.5*math.sin(math.pi*q)+(12 if x<540 else -12)*(1-a),alt=1.6+3*(1-a))
    tp=T4['pal']-.18
    if t>tp: a=sai(tp,tp+.35,t); F=ela_(F,t,535,1110-900*(1-a),.56,alt=2+2*(1-a))
    bate(F,g['sa'],540,330,t,T4['sal']-.1,tm+.1,rot=-3,sd=4); bate(F,g['pm'],540,330,t,T4['pal']-.08,rot=-3,sd=5); return treme(F,t,tm+.22,.9)
@guarda(None)
def g4p():
    o=np.ascontiguousarray(np.rot90(tabuas(1224,520,5,(.44,.28,.17))[...,:3])).copy(); o=tam(o,w=520)[:1224]; h,w=o.shape[:2]
    for y in(200,h-200): cv2.rectangle(o,(0,y-26),(w,y+26),(.15,.12,.11),-1); [cv2.circle(o,(x,y),9,(.42,.37,.33),-1,cv2.LINE_AA) for x in range(40,w,88)]
    for x in(70,w-70): cv2.circle(o,(x,h//2),40,(.12,.10,.09),13,cv2.LINE_AA); cv2.circle(o,(x,h//2-42),13,(.35,.31,.28),-1,cv2.LINE_AA)
    return cartao(o,8,4)
# ---------------------------------------------------------------- 5 só piorou, mortes
T5=dict(ini=T4['fim'],pio=p('e','piorou'),des=p('e','desmaiava'),ex=p('e','exaustão'),fal=p('e','fala')-.34,mor=p('e','mortes'),nin=p('e','ninguém'),fim=J['f']['s']-.34)
E1=[(245,45),(292,42),(300,112),(330,62),(385,42),(432,70),(442,160),(402,200),(425,230),(442,330),(520,348),(565,362),(560,402),(500,402),(430,375),(402,300),(382,300),(372,390),(402,420),(412,530),(428,560),(402,690),(372,712),(342,702),(374,570),(362,442),(330,430),(252,442),(242,500),(330,508),(347,580),(332,602),(300,602),(288,560),(198,548),(213,420),(258,388),(288,380),(288,242),(200,244),(183,200),(238,130)]
E2=[(455,82),(468,52),(640,14),(692,48),(640,68),(520,92),(580,113),(600,88),(660,68),(712,90),(718,150),(662,192),(692,240),(706,322),(660,352),(602,390),(652,470),(642,522),(560,612),(572,682),(530,672),(508,620),(530,588),(600,490),(588,442),(560,502),(528,492),(548,440),(578,380),(540,332),(458,332),(453,290),(498,280),(498,200),(558,180),(538,132),(470,102)]
@guarda(None)
def g5():
    c=est('morte.jpg',.275,.765,.13,.84,1020)[:890]; f=c.copy(); o=[]
    for P in(E1,E2):
        m=np.zeros(c.shape[:2],'u1'); cv2.fillPoly(m,[np.int32(P)],255,cv2.LINE_AA); x0,y0=np.min(P,0); x1,y1=np.max(P,0); q=recorte(np.dstack([c,m/255.]).astype('f4')[y0:y1+1,x0:x1+1],7,2); o.append((Cam(q,True,(q.shape[1]/2,q.shape[0]*.97)),(x0+x1)/2,y1)); a=cv2.GaussianBlur(m,(0,0),2)[...,None]/255.; f=f*(1-a)+np.array([.95,.88,.73])*a
    return dict(bg=fundo(51,.55,'ba',-2),vm=faixa(1000,1300,(.34,.10,.09),9),so=T_('Só piorou',180,CREME,PRETO,0,mx=64),b2=fundo(52,.55,'ab',1.5),mo=Cam(cartao(f.astype('f4'),22,7)),es=o,q=T_('Quantas mortes?',112,ang=0,mx=54),n=T_('Ninguém sabe',130,CREME,PRETO,0,mx=54))
def s5a(t):
    g=g5(); u=t-T5['ini']; z=1+.02*u; F=chao(g['bg'],0,-6*u,1.05+.01*u,.4*u); poe(F,g['vm'],540,980,z); 
    for n,x,y,x2,y2,r,t0,sx in(('par2',540,1000,560,900,-78,T5["ex"]-.38,1),('par6',240,1160,260,1010,72,T5['des']-.05,1),('par9',850,1180,830,1160,-74,T5["des"]+.28,1)):
        q=entra(t0,t0+.45,t,2); b=.06*math.exp(-7*max(0,t-t0-.45))*math.sin((t-t0-.45)*24)*(t>t0+.45); pula(F,gente(n,660,10),lp(x,x2,q),lp(y,y2,q),t,.3*(x>500),z,sx,1-q,r*q+70*b,am=26)
    t0=T5["ex"]-.14; q=entra(t0,t0+.40,t,2); po,h,r=danca(bt(t),.8); p1=(70,-60,-10,-25,0); w=(1-q)*7*math.sin(t*5); F=boneca(F,lp(540,530,q),lp(1180,1420,q)+h*(1-q),.72*z,lp(r+w,84,q),tuple(lp(a,b,q) for a,b in zip(po,p1)),alt=2.4-1.4*q)
    bate(F,g['so'],540,330,t,T5['pio']-.08,rot=-3,sd=3); F=treme(F,t,T5['pio']+.12,1.3); return treme(F,t,t0+.40,.9)
def s5b(t):
    g=g5(); u=t-T5['fal']; F=chao(g['b2'],0,-8*u,1.05+.01*u); z=1+.03*u; r=-1.5; poe(F,g['mo'],540,800,z,r,alt=1.6); q=math.radians(-r)
    for j,(c,x,y) in enumerate(g['es']): dx,dy=(x-510)*z,(y-445)*z; pula(F,c,540+dx*math.cos(q)-dy*math.sin(q),800+dx*math.sin(q)+dy*math.cos(q),t,.5*j,z,1,1.1,am=30)
    bate(F,g['q'],540,1400,t,T5['mor']-.1,rot=-3,sd=5); bate(F,g['n'],580,1600,t,T5['nin']-.05,rot=2,sd=6); return F
# ---------------------------------------------------------------- 6 São Vito, proibição, altar, sapatos, fim
T6=dict(ini=T5['fim'],cas=p('f','castigo'),vito=p('f','são'),cid=p('f','cidade')-.40,pro=p('f','proibiu'),lev=p('f','levou')-.34,alt=p('f','altar'),sap=p('f','sapatos')-.34,ver=p('f','vermelhos'),pes=p('f','pés'),set=p('f','setembro')-.40,pra=p('f','praga'),aca=p('f','acabou'),fim=J['g']['s']-.30)
@guarda(None)
def g6():
    a=altar(980); ce=a.copy(); ce[:860,:238,3]=0; ce[180:860,712:,3]=0; ce[:180,:150,3]=0; e=a[190:845,14:240].copy(); d=a[190:845,712:962].copy(); co=lambda i:np.dstack([np.ones((*i.shape[:2],3),'f4')*np.array([.42,.09,.07],'f4')*(.75+.5*ruido(*i.shape[:2],9,4,3))[...,None],i[...,3]])
    ver=lambda i,pv:Cam(i,True,pv); c=est('epidemia.jpg',.02,.97,.36,.99,1010,g1=.95); sa=sapato(470); H=sa.shape[0]; cz=sa.copy(); cz[...,:3]=np.array([.11,.07,.05])+(np.array([.97,.90,.75])-np.array([.11,.07,.05]))*np.clip(cinza(sa)*1.5-.05,0,1)[...,None]; s0=recorte(sa,11,3); s1_=recorte(cz,11,3); pv=(s0.shape[1]/2,s0.shape[0]*.95)
    return dict(bg=fundo(62,.55,'ab',2),vd=faixa(1000,1240,VERDE,9),ce=Cam(recorte(ce,8,3)),e=ver(e,(e.shape[1],0)),d=ver(d,(0,0)),eb=ver(co(e),(e.shape[1],0)),db=ver(co(d),(0,0)),sv=T_('São Vito',160,ang=0,mx=60),b2=fundo(61,.5,'ba',-1.5),ep=Cam(cartao(c,24,7)),pr=carimbo('PROIBIDO',176),pd=T_('Dançar',150,CREME,VM,0,mx=60),b3=fundo(63,.55,'ab',-1.5),oc=faixa(1000,1180,OCRE),sv_=Cam(s0,True,pv),sc=Cam(s1_,True,pv),tv=T_('Sapatos vermelhos',102,CREME,VM,0,mx=54),b4=fundo(64,.5,'ba',1.5),pa=faixa(900,1420,(.70,.66,.52)),st=T_('Setembro',170,ang=0,mx=58),fi=T_('O fim',150,CREME,PRETO,0,mx=58))
def s6a(t,volta=False):
    """altar: as portas se abrem; na volta, os doentes chegam em procissão"""
    g=g6(); t0=T6['lev'] if volta else T6['ini']; u=t-t0; z=1+.02*u+(.10*ease(t0,t0+2.2,t) if volta else 0); cam=(540,lp(960,900,z-1),z,0); F=chao(g['bg'],0,-8*u+(30 if volta else 0),1.05+.01*u); W(F,g['vd'],540,820,cam); W(F,g['ce'],540,800,cam,alt=1.5); a=1. if volta else ease(T6['cas']-.45,T6['vito']+.05,t); c=-math.cos(math.pi*a)
    y0=800-536+190
    for i,b,x in((g['e'],g['eb'],540-490+240),(g['d'],g['db'],540-490+712)): W(F,i if c>0 else b,x,y0,cam,sx=c if abs(c)>.02 else .02,alt=1+2.5*(1-abs(c)),luz=.72+.28*abs(c))
    if volta:
        for j,(n,x,y,t1) in enumerate((('par8',180,1690,.0),('par10',900,1700,.22),('par6',340,1800,.5),('par1',760,1810,.7))): q=sai(t0+.1+t1*.5,t0+1.5+t1*.7,t,2); b,r=andar(t,1.5); m=1-.8*q; W(F,gente(n,560),x+(x-540)*.9*(1-q),y+560*(1-q)+b*m,cam,rot=r*m,alt=1.3)
        q=sai(t0+.15,t0+1.8,t,2); b,r=andar(t,1.5); m=1-q; F=boneca(F,540,1550+560*(1-q)+b*m,.46*z,r*m,(lp(20,-28,q),lp(-40,18,q),-6*math.sin(t*9)*m,-14+6*math.sin(t*9)*m,0))
    else:
        for n,x,y,ph in(('par8',190,1690,0),('par10',890,1700,.5)): W(F,gente(n,560),x,y-26*abs(math.sin(math.pi*(bt(t)+ph))),cam,rot=4*math.cos(math.pi*(bt(t)+ph)))
        F=ela_(F,t,540,1480,.46*z); bate(F,g['sv'],540,1770,t,T6['vito']-.05,rot=-3,sd=3)
    return F
def s6b(t):
    g=g6(); u=t-T6['cid']; tp=T6['pro']+.02; m=1-ss(tp-.02,tp+.06,t); F=chao(g['b2'],0,-8*u,1.05+.01*u); poe(F,g['ep'],540,850-10*m*abs(math.sin(math.pi*bt(t))),1+.03*u,1.2+1.6*m*math.sin(math.pi*bt(t)),alt=1.6)
    if t>tp-.14: q=sai(tp-.14,tp+.03,t,2); poe(F,g['pr'],540,960,1+1.4*(1-q),-10,1,q,alt=1+4*(1-q))
    t0=p('f','dança')-.1; bate(F,g['pd'],540,1610,t,t0,rot=3,sd=5)
    if t>t0+.24: F=risco(F,np.stack([np.linspace(240,850,40),1618-12*np.sin(np.linspace(0,6,40))],1),(t-t0-.24)/.2,(.16,.12,.10),20)
    return treme(F,t,tp+.03,1.5)
def s6c(t):
    g=g6(); u=t-T6['sap']; F=chao(g['b3'],0,-8*u,1.05+.01*u); poe(F,g['oc'],540,900,1); ve=T6['ver']
    for j,(x,y,r,e,k) in enumerate(((305,810,0,1,.86),(770,820,8,-1,.86),(315,1350,-8,1,.94),(775,1360,0,-1,.94))):
        t0=T6['sap']+.16+j*.13; a=sai(t0,t0+.2,t)
        if t<t0: continue
        q=(bt(t)*1.0+(j%2)*.5)%1; lv=34*math.sin(math.pi*q)*ss(ve+.2,ve+.5,t); yy=y-700*(1-a)-lv; poe(F,g['sc'],x,yy,k,r,e,alt=1+4*(1-a)+lv/30); v=sai(ve-.05+j*.07,ve+.25+j*.07,t)
        if v>0: c=g['sv_']; poe(F,c,x,yy,k,r,e,v,som=False)
    bate(F,g['tv'],540,1660,t,ve-.1,rot=-3,sd=6); return F
def s6d(t):
    g=g6(); u=t-T6['set']; F=chao(g['b4'],0,-8*u,1.05+.01*u); z=1+.015*u; poe(F,g['pa'],540,900,z); pa=T6['aca']+.12; f=(1-ss(T6['set']+.5,pa,t)); ti=bt(t); po,h,r=danca(ti,f*.9); ab=4*(1-ease(pa,pa+.5,t)); po=(po[0]-3*(1-f),po[1]+12*(1-f),*po[2:]); F=boneca(F,540,920+h+8*ease(pa,pa+.6,t),(.94)*z,r,po,alt=1.3+.6*f); bate(F,g['st'],480,1590,t,T6['set']+.30,rot=-3,sd=3); bate(F,g['fi'],740,1790,t,T6['aca']-.05,rot=2,sd=5); return F
# ---------------------------------------------------------------- 7 por quê, fome e medo, transe
T7=dict(ini=T6['fim'],cau=p('g','causa'),teo=p('g','teoria'),cav=p('g','aceita')-.12,fome=p('g','fome'),medo=p('g','medo'),de=p('g','deixaram')+.02,cid=p('g','cidade'),tr=p('g','transe'))
@guarda(None)
def g7():
    c=est('cavaleiros.jpg',.06,.93,.06,.94,1180); return dict(bg=fundo(72,.6,'ba',1.5),oc=faixa(960,1420,OCRE),pq=T_('Por quê?',190,CREME,PRETO,0,mx=64),te=T_('Uma teoria',150,ang=0,mx=58),i=TX('?',430,(128,66,22)),b2=fundo(71,.55,'ab',-2),ca=Cam(cartao(c,24,7)),fo=T_('FOME',190,CREME,PRETO,0,mx=60),me=T_('MEDO',190,CREME,VM,0,mx=60),b3=fundo(73,.6,'ab',-1.5),vd=faixa(1000,1460,VERDE,5),tr=T_('Cidade em transe',118,ang=0,mx=50))
def s7a(t):
    g=g7(); u=t-T7['ini']; F=chao(g['bg'],0,-8*u,1.05+.01*u); z=1+.018*u; poe(F,g['oc'],540,900,z); rn=np.random.default_rng(6)
    for j in range(6):
        t0=T7['ini']+.35+j*.2; x,y=(200,880,170,900,250,830)[j],(420,380,820,800,1230,1260)[j]; letreiro(F,g['i'],x,y+12*math.sin(t*1.7+j),t,t0,(-12,10,8,-8,-6,12)[j],(.9,1.,.7,.75,.6,.8)[j])
    o=ease(T7['ini']+.5,T7['cau'],t); po=(lp(-3,34,o)+3*math.sin(t*1.8),lp(-3,-44,o)-3*math.sin(t*1.8),-4,-14,1.5*math.sin(t*1.3)); F=boneca(F,540,920,.90*z,2*math.sin(t*1.1),po); bate(F,g['pq'],540,1640,t,p('g','não')-.1,T7['teo']-.1,rot=-3,sd=3); bate(F,g['te'],540,1640,t,T7['teo']-.05,rot=3,sd=4); return F
def s7b(t):
    g=g7(); u=t-T7['cav']; e=ease(T7['cav'],T7['de']+.4,t); F=chao(g['b2'],0,-8*u,1.05+.015*u); poe(F,g['ca'],lp(640,480,e),lp(850,930,e),lp(1.0,1.16,e),1.2-2*e,alt=1.6); bate(F,g['fo'],330,1480,t,T7['fome']-.06,rot=-4,sd=5); bate(F,g['me'],740,1690,t,T7['medo']-.06,rot=3,sd=6); F=treme(F,t,T7['fome']+.12,.8,.35); return treme(F,t,T7['medo']+.12,1.1)
def s7c(t):
    """a cidade inteira dança igual, como bonecos puxados por fios; para tudo na última palavra"""
    g=g7(); tf=T7['tr']+.34; tt=min(t,tf); u=t-T7['de']; z=1.12-.12*sai(T7['de'],T7['de']+1.4,t)+.01*u; cam=(540,960,z,0); F=chao(g['b3'],0,-6*u,1.06+.01*u); W(F,g['vd'],540,890,cam)
    for j,(n,x,y,k) in enumerate((('par1',170,800,.62),('par2',540,720,.6),('par11',910,800,.62),('par9',120,1180,.8),('par10',960,1180,.8),('par6',230,1560,.95),('par8',860,1570,.95))):
        b=brota(t,T7['cid']-.55+j*.05,.3)
        if b>0: q=math.sin(math.pi*bt(tt)); W(F,gente(n),x,y-26*abs(q),cam,k=k*b,rot=6*math.cos(math.pi*bt(tt)),al=1)
    po,h,r=danca(bt(tt),.8); x,y,k=540,960+(1010+h-960)*z,.80*z; fi=sai(T7['de']+.25,T7['de']+.7,t)
    for j,th,d in(('be',po[0],(-285,345)),('bd',po[1],(285,345))):
        hx,hy=junta_(x,y,k,r,po[4],1,j,d,th); n=40; yy=np.linspace(-20,-20+(hy+20)*fi,n); xx=lp(x+(hx-x)*.55,hx,np.linspace(0,1,n)); F=risco(F,np.stack([xx,yy],1),1,(.13,.09,.07),5)
    F=boneca(F,x,y,k,r,po,alt=2.4); bate(F,g['tr'],540,1700,t,T7['cid']-.02,rot=-3,sd=4); return F
# ---------------------------------------------------------------- filme
def corta_(a,f,t,t0,d,A_,B_,**k): return f(A_(t),B_(t),(t-t0)/d,**k)
LI=[(s1,T2['ini'],'p',.46,{}),(s2a,T2['nao'],'p',.40,dict(eixo='x')),(s2b,T2['ela'],'f',.42,1),(s2c,T3['ini'],'m',.42,(540,960)),(s3,T4['ini'],'f',.42,-1),(s4a,T4['rec'],'p',.42,{}),(s4b,T4['cid'],'p',.44,dict(eixo='x')),(s4c,T5['ini'],'f',.36,1),(s5a,T5['fal'],'p',.44,{}),(s5b,T6['ini'],'p',.46,dict(eixo='x')),(s6a,T6['cid'],'p',.40,dict(eixo='x',sen=-1)),(s6b,T6['lev'],'p',.42,dict(eixo='x',sen=-1)),(lambda t:s6a(t,True),T6['sap'],'m',.40,(540,1700)),(s6c,T6['set'],'p',.44,{}),(s6d,T7['ini'],'p',.46,dict(eixo='x')),(s7a,T7['cav'],'f',.40,1),(s7b,T7['de'],'p',.44,{}),(s7c,1e9,'',0,{})]
def quadro(t):
    for i,(f,a,c,d,k) in enumerate(LI):
        if t<a: return f(t)
        if t<a+d:
            G=LI[i+1][0]; q=(t-a)/d
            if c=='p': return pano(f(t),G(t),q,**k)
            if c=='f': return folha(f(t),G(t),lp(-130,A+60,entra(0,1,q,2)) if k>0 else lp(A+130,-60,entra(0,1,q,2)),k,1+i%3)
            b=ss(.35,1,q); F=perto(f(t),entra(0,1,q,2),*k,2.2); return F*(1-b)+G(t)*b if b>0 else F
if __name__=='__main__': roda(quadro,dict(T1=T1,T2=T2,T3=T3,T4=T4,T5=T5,T6=T6,T7=T7,S0=S0,dur=DUR,trans=[(a,c,d) for _,a,c,d,_ in LI[:-1]]))
