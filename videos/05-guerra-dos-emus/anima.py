"""Vídeo 5, a guerra dos emus: as colagens aprovadas em movimento. Uso: ver motor/animacao.py
O emu é um boneco: as poses de andar e correr ficam guardadas em 12 fases (E_), presas pelo quadril."""
import quadros; from quadros import *; from animacao import *; from emu import OX,OY,Q as QD,N as NU
# ---------------------------------------------------------------- o emu
JAN=(250,560,2640,2560)
@guarda(None)
def E_(h,pesc=0,cab=0,a=(0,0),b=(-14,10),corpo=0,q=0,bo=0):
    k=h/1730.; bo=bo or max(4,min(13,h//55)); i=emu(h,pesc,cab,a,b,quepe() if q else None,corpo,1.,JAN); ys,xs=np.where(i[...,3]>.02); y0,x0=ys.min(),xs.min(); P=bo+6
    return Cam(recorte(i[y0:ys.max()+1,x0:xs.max()+1],bo,3),True,((OX+QD[0]-JAN[0])*k-x0+P,(OY+QD[1]-JAN[1])*k-y0+P))
def corre(h,ph,q=0):
    f=int(ph%1*12)/12*2*math.pi; l=lambda f:(round(42*math.sin(f)),round(8-66*max(0,math.cos(f)))); return E_(h,round(36+4*math.sin(2*f)),-28,l(f),l(f+math.pi),round(3*math.sin(2*f)),q)
def anda(h,ph,q=0):
    f=int(ph%1*12)/12*2*math.pi; l=lambda f:(round(21*math.sin(f)),round(5-34*max(0,math.cos(f)))); return E_(h,round(5+8*math.sin(2*f)),round(-4-6*math.sin(2*f)),l(f),l(f+math.pi),0,q)
def ave_(F,x,yg,h,t,modo='anda',sx=1,ph=0.,q=0,f=None,cam=None,rot=0.,al=1.,alt=1.):
    """emu com os pés na altura yg"""
    f=f or (2.7 if modo=='corre' else 1.35); c=(corre if modo=='corre' else anda)(h,t*f+ph,q); s=abs(math.sin(2*math.pi*(t*f+ph))); y=yg-.477*h-(.05*h*s if modo=='corre' else .012*h*s); return W(F,c,x,y,cam or (540,960,1,0),rot=rot,sx=sx,al=al,alt=alt+(1.2*s if modo=='corre' else 0))
def olha(h,t,q=0,a=5,b=9,s=0.): return E_(h,round(a*math.sin(t*1.3+s)),round(b*math.sin(t*2.1+1+s)),q=q)
def brota(t,t0,d=.28): q=cl((t-t0)/d); return 0 if q<=0 else 1+2.2*(q-1)**3+1.2*(q-1)**2
def faixa(w,h,cor,s=5): return Cam(guache(w,h,cor,s))
def cai_(F,c,x,y,t,t0,rot=0.,k=1.,alt=700,d=.34,sd=1):
    """recorte que cai de cima, encosta no chão e dá um pulinho"""
    if t<t0: return F
    q=entra(t0,t0+d,t,2); u=max(0,t-t0-d); pu=26*math.exp(-7*u)*abs(math.sin(u*13)); return poe(F,c,x,y-alt*(1-q)-pu,k,rot+5*(1-q)*(-1)**sd,alt=1.5+5*(1-q)+pu/14)
BT=.5
def marcha(t,b=BT): return -9*abs(math.sin(math.pi*t/b)),1.6*math.sin(math.pi*t/b)
@guarda(None)
def _fogo(s):
    r=np.random.default_rng(s); n=300; c=n/2; P=[(c-(1 if j%2 else .42)*c*.93*r.uniform(.75,1)*math.cos(a)*(1.0),c+(1 if j%2 else .42)*c*.6*r.uniform(.75,1)*math.sin(a)) for j,a in enumerate(np.linspace(0,2*math.pi,18,endpoint=False))]; m=np.zeros((n,n),'u1'); cv2.fillPoly(m,[np.int32(P)],255,cv2.LINE_AA); P2=[(c+(x-c)*.5,c+(y-c)*.5) for x,y in P]; m2=np.zeros((n,n),'u1'); cv2.fillPoly(m2,[np.int32(P2)],255,cv2.LINE_AA); a=m2[...,None]/255.
    return Cam(recorte(np.dstack([np.array([.93,.42,.10])*(1-a)+np.array([1.,.86,.35])*a,m/255.]).astype('f4'),7,2),False)
def rajada(F,x,y,t,a,b,k=1.,cad=11.):
    """clarões da metralhadora entre a e b"""
    if a<=t<b and (t-a)*cad%1<.6: i=int((t-a)*cad); poe(F,_fogo(i%4),x-60*k,y,k*(.8+.3*(i%3)/2),(i*37)%40-20)
    return F
@guarda(None)
def _pó(s): h=180; m=np.zeros((h,h),'u1'); r=np.random.default_rng(s); [cv2.circle(m,(int(90+r.normal(0,26)),int(96+r.normal(0,16))),int(r.uniform(20,40)),255,-1,cv2.LINE_AA) for _ in range(9)]; return Cam(np.dstack([np.ones((h,h,3),'f4')*np.array([.93,.80,.60],'f4')*(.9+.2*ruido(h,h,9,s,3))[...,None],m/255.]).astype('f4'),False)
def poeira(F,x,y,t,k=1.,dx=90,n=5,sd=0,f=1.7):
    for j in range(n): u=(t*f+j/n+sd*.37)%1; poe(F,_pó((j+sd)%4),x+dx*u*(1+.3*j/n),y-46*k*u,k*(.35+.8*u),u*60*(-1)**j,al=.75*(1-u)**1.3)
    return F
def rolo(F,c,x,y,t,v): return poe(F,c,x+((t*v)%120 if v else 0)-60,y)
# ---------------------------------------------------------------- 1 a Austrália manda o exército
T1=dict(aus=p('a','austrália'),man=p('a','mandou')-.16,exe=p('a','exército'),gue=p('a','guerra'),ini=p('a','inimigo')-.30,pas=p('a','pássaros'),fim=J['b']['s']-.30)
@guarda(None)
def pegada():
    m=np.zeros((120,100),'u1'); [cv2.line(m,(50,100),q,255,13,cv2.LINE_AA) for q in((50,8),(20,50),(80,50))]; cv2.circle(m,(50,104),13,255,-1,cv2.LINE_AA); return Cam(np.dstack([np.ones((120,100,3),'f4')*np.array([.20,.10,.06],'f4'),m/255.*np.clip(.7+.5*ruido(120,100,7,3,2),0,1)]).astype('f4'),False)
@guarda(None)
def g1():
    h=dict(soldado1=980,soldado2=960,major=1080); q=quepe(); q=tam(q,w=int(345*2500/1730))
    return dict(bg=fundo(11,.5,'ab',-1.5),c=faixa(1000,1180,CEU),m=Cam(mapa(900)),a=T_('1932',250,CREME,VM,0,mx=72),b=T_('Austrália',140,ang=0,mx=56),b2=fundo(12,.5,'ba',1.5),te=faixa(1000,1500,TERRA,9),ch=Cam(chapada(1300,620,OLIVA)),**{n:Cam(rc(n,h=x),True) for n,x in h.items()},at=Cam(rc('atirador',w=980)),g=T_('GUERRA',230,CREME,VM,0,mx=72),b3=fundo(13,.55,'ab',-2),c2=faixa(980,1500,CEU),q=Cam(recorte(q,13,3)),ps=T_('Pássaros!',210,CREME,PRETO,0,mx=70))
def s1a(t):
    g=g1(); z=1+.02*t+.55*entra(T1['man']-.5,T1['man']+.45,t,2.4); F=chao(g['bg'],0,-8*t,1.05+.2*(z-1)); cam=(lp(540,420,cl((z-1)/.5)),lp(960,900,cl((z-1)/.5)),z,0); W(F,g['c'],540,880,cam); a=sai(.12,.5,t); u=.5*math.exp(-5*max(0,t-.5))*math.sin(max(0,t-.5)*20); W(F,g['m'],540,900,cam,k=1+.5*(1-a)+.02*u,rot=-3+10*(1-a),alt=1.6+5*(1-a),al=ss(.1,.2,t))
    for j in range(13):                                         # pegadas de emu cruzam o mapa
        t0=.85+j*.125; a=sai(t0,t0+.09,t)
        if a>0: W(F,pegada(),265+j*46,985-34*math.sin(j*.42)*2.2+(-1)**j*17,cam,k=.62*(1.5-.5*a),rot=-(72-22*math.cos(j*.42)),al=a*.92)
    bate(F,g['a'],540,330,t,.42,rot=-4,sd=3); bate(F,g['b'],560,1560,t,T1['aus']-.06,rot=2,sd=4); return F
def s1b(t):
    g=g1(); u=t-T1['man']; z=1+.02*u; cam=(540,1100,z,0); F=chao(g['b2'],0,-8*u,1.05+.01*u); poe(F,g['te'],540,900,z); poe(F,g['ch'],540,1690)
    for j,(n,x,h) in enumerate((('soldado1',215,980),('soldado2',860,960),('major',540,1080))): b,r=marcha(t); cai_(F,g[n],x,1480-h*.5+b,t,T1['man']+(.22,.42,.62)[j],rot=r*(-1)**j,sd=j)
    t0=T1['gue']-.42
    if t>t0: a=sai(t0,t0+.36,t); poe(F,g['at'],570+1100*(1-a),1510,1,0,alt=1.6+2*(1-a))
    bate(F,g['g'],540,290,t,T1['gue']-.04,rot=-4,sd=5,d=.2); return treme(F,t,T1['gue']+.14,1.3)
@guarda(None)
def cara(cab,q):
    """cabeça e pescoço do emu de perto"""
    i=emu(2500,6,cab,quepe=quepe() if q else None,jan=(1500,560,2250,1960)); i=i[:int(1750)]; return Cam(recorte(i,14,3),True,(540,1400))
def s1c(t):
    g=g1(); u=t-T1['ini']; F=chao(g['b3'],0,-8*u,1.05+.01*u); poe(F,g['c2'],540,930,1+.02*u); sb=sai(T1['ini']+.1,T1['ini']+.65,t,3); tq=T1['pas']+.10; lev=(t>=tq); am=14*math.exp(-6*max(0,t-tq))*(t>=tq); cb=round(lp(-16,2,ease(T1['ini']+.3,T1['ini']+.75,t))+9*math.sin(max(0,t-tq)*5)*math.exp(-1.2*max(0,t-tq))*lev)
    x,y=520,1700+1350*(1-sb)+am; poe(F,cara(cb,lev),x,y,1,alt=2)
    if T1['pas']-.22<t<tq: q=entra(T1['pas']-.22,tq,t,2); poe(F,g['q'],x+54,y-1152-900*(1-q),1,lp(-38,-4,q),alt=6-4*q)
    bate(F,g['ps'],540,1640,t,T1['pas']-.02,rot=-4,sd=6); return treme(F,t,T1['pas']+.14,.9)
# ---------------------------------------------------------------- 2 os emus
T2=dict(ini=T1['fim'],emu=p('b','emus'),ave=p('b','aves'),alt=p('b','altura'),hom=p('b','homem'),vin=p('b','vinte')-.22,mil=p('b','mil'),inv=p('b','invadiram'),dev=p('b','devoraram')-.34,tri=p('b','trigo'),fim=J['c']['s']-.30)
@guarda(None)
def g2():
    r=regua(1060); return dict(bg=fundo(21,.5,'ba',2),tr=faixa(1000,1380,TRIGO),ch=Cam(chapada(1300,620)),r=r,s=Cam(rc('soldado2',h=1060,esp=1)),e=T_('Emu',230,CREME,VM,0,mx=72),m=T_('Até 1,80 m',140,ang=0,mx=56),b2=fundo(22,.5,'ab',-2),ce=faixa(1060,1300,CEU),ca=Cam(campo(620,w=1400)),vm=T_('20 mil',290,CREME,VM,0,mx=80),b3=fundo(23,.5,'ba',1.5),c3=faixa(1000,1380,CEU,7),co=fig('colono',h=1180),ad=T_('Adeus, trigo',150,ang=0,mx=60))
def s2a(t):
    g=g2(); u=t-T2['ini']; F=chao(g['bg'],0,-8*u,1.05+.01*u); poe(F,g['tr'],540,900); poe(F,g['ch'],540,1710); tc=T2['ave']+.15; x=lp(1250,520,sai(T2['ini']-.1,tc,t,1.6)); ta=T2['alt']-.15
    if t>ta: a=sai(ta,ta+.45,t); r=g['r']; h=max(40,int(r.shape[0]*a)); i=r[-h:]; poe(F,Cam(i,True,(i.shape[1]/2,h)),985,1500,1,1)
    if t<tc: ave_(F,x,1500,1120,t,sx=-1,f=1.5,ph=.4-1.5*tc)
    else: F=poe(F,olha(1120,t-tc,a=4,b=10),x,1500-.477*1120,sx=-1)
    cai_(F,g['s'],850,990,t,T2['alt']-.05,sd=2); bate(F,g['e'],700,310,t,T2['emu']-.05,rot=-4,sd=3); bate(F,g['m'],540,1670,t,T2['hom']-.06,rot=-2,sd=4); return treme(F,t,T2['alt']+.28,.5)
BA=[(520,190,120),(650,240,150),(800,300,185),(980,380,230),(1200,480,290),(1480,620,370)]
def bando_(F,t,ls,v=.55,modo='anda',s=4,cam=None,t0=None,some=None):
    """fileiras de emus que atravessam a tela sem parar"""
    r=np.random.default_rng(s)
    for l,(y,h,pa) in enumerate(ls):
        n=int(1500/pa)+3; W_=n*pa; o=r.uniform(-.14,.14,(n,3)); of=r.uniform(0,pa)
        for m in range(n):
            x=(m*pa+of+t*v*h)%W_-pa*1.2; b=1 if t0 is None else brota(t,t0+.07*l+.02*((m*5)%n),.25)
            if b<=0 or x<-.6*h or x>1080+.6*h: continue
            yy=y+o[m,1]*h*.3; ave_(F,x+o[m,0]*pa,yy+(1-b)*h*.6,h,t,modo,1,((m*5+l*3)%12)/12,cam=cam,al=min(1,b))
    return F
def s2b(t):
    g=g2(); u=t-T2['vin']; F=chao(g['b2'],0,-8*u,1.05+.01*u); e=ease(T2['vin'],T2['mil']+.45,t); z=lp(1.9,1,e); cam=(540,lp(1180,960,e),z,0); W(F,g['ce'],540,820,cam); bando_(F,t,BA,cam=cam); W(F,g['ca'],540,1740,cam)
    for j in range(4): poeira(F,120+j*280,1440,t,1.1,-70,4,j,1.1) if e>.9 else 0
    bate(F,g['vm'],540,1620,t,T2['mil']-.08,rot=-4,sd=5); return treme(F,t,T2['mil']+.1,.8)
MO=[(.06,.50),(.93,.46),(.10,.43),(.90,.39),(.17,.49),(.84,.47),(.14,.37),(.80,.40),(.24,.44),(.74,.45),(.07,.35),(.88,.33)]
def s2c(t):
    g=g2(); u=t-T2['dev']; F=chao(g['b3'],0,-8*u,1.05+.01*u); poe(F,g['c3'],540,860); poe(F,g['ca'],540,1640); i=g['co'].copy(); h,w=i.shape[:2]; rn=np.random.default_rng(5); n=int(cl((t-T2['dev']-.3)/(T2['fim']-T2['dev']-.1))*len(MO)+.99) if t>T2['dev']+.3 else 0
    m=np.zeros((h,w),'u1')
    for x,y in MO[:n]:
        for q in range(5): cv2.circle(m,(int(x*w+rn.normal(0,26)),int(y*h+rn.normal(0,22))),int(rn.uniform(26,44)),255,-1,cv2.LINE_AA)
    i[...,3]*=1-m/255.; poe(F,Cam(recorte(i,12,3)),540+5*math.sin(t*23)*(n>0),930,1,1.2*math.sin(t*19)*(n>0))
    for s,x0 in((1,110),(-1,975)):
        a=sai(T2['dev']+.05,T2['dev']+.45,t); pk=abs(math.sin(math.pi*(t*3.1+(s<0)*.5))); poe(F,E_(880,round(78+16*pk),round(-22+18*pk),(0,0) if s>0 else (12,-8),(-14,10),4),x0-s*700*(1-a)-s*40,1640-.477*880,1,sx=s)
    for j in range(26):                                         # palha voando
        t0=T2['dev']+.35+j*.055; v=t-t0
        if 0<v<.9: q=rn.uniform(-1,1); x=540+(-1)**j*220+(-1)**j*-60*v+q*380*v; y=930+rn.uniform(-60,90)-(430+200*q)*v+1100*v*v; a=j+v*11*q; cv2.line(F,(int(x-34*math.cos(a)),int(y-34*math.sin(a))),(int(x+34*math.cos(a)),int(y+34*math.sin(a))),(.93,.76,.36),7,cv2.LINE_AA)
        else: rn.uniform(0,1,2)
    bate(F,g['ad'],540,1720,t,T2['tri']-.06,rot=-3,sd=3); return F
# ---------------------------------------------------------------- 3 fazendeiros, metralhadoras, major
T3=dict(ini=T2['fim'],faz=p('c','fazendeiros'),vet=p('c','veteranos'),gue=p('c','guerra'),ped=p('c','pediram')-.22,met=p('c','metralhadoras'),gov=p('c','governo')-.30,maj=p('c','um')+.05,sol=p('c','dois'),dez=p('c','dez'),bal=p('c','balas'),fim=J['d']['s']-.32)
@guarda(None)
def g3():
    return dict(bg=fundo(31,.5,'ab',-1.5),ol=faixa(1000,1400,OLIVA),fo=Cam(foto('tropa.jpg',1000,.05,.84,.50,.915)),ca=Cam(campo(560)),f=Cam(rc('fazendeiro',h=1120)),c=Cam(rc('colono',h=900)),ex=T_('Ex-soldados',160,CREME,VM,0,mx=60),b2=fundo(32,.5,'ba',1.5),te=faixa(1000,1380,TERRA),n=Cam(noticia(930)),j=T_('Jornal de 1932',88,ang=0,mx=44),ar=Cam(arma(860)),me=T_('Metralhadoras',138,CREME,PRETO,0,mx=56),b3=fundo(33,.5,'ab',-1.5),ce=faixa(1000,1100,CEU),pl=Cam(foto('parlamento.jpg',940,.06,.84,.105,.508)),ch=Cam(chapada(1300,760)),s1=Cam(rc('soldado1',h=800)),s2=Cam(rc('soldado2',h=800)),m=Cam(rc('major',h=900)),t1=T_('1 major',110,CREME,VM,0,mx=46),t2=T_('2 soldados',92,ang=0,mx=42),bl=Cam(recorte(bala(210),5,2)),t3=T_('10 mil balas',160,CREME,PRETO,0,mx=58))
def s3a(t):
    g=g3(); u=t-T3['ini']; F=chao(g['bg'],0,-8*u,1.05+.01*u); poe(F,g['ol'],540,900); tv=T3['vet']-.14
    if t>tv: a=sai(tv,tv+.4,t); poe(F,g['fo'],540,740-900*(1-a),1+.02*(t-tv),-3+12*(1-a),alt=1.5+5*(1-a))
    poe(F,g['ca'],540,1720); a=sai(T3['ini']+.05,T3['ini']+.5,t); b=sai(T3['ini']+.22,T3['ini']+.68,t); poe(F,g['f'],270-700*(1-a),1130-8*abs(math.sin(t*5))*(a<1),1,1.2*math.sin(t*1.8)-10*(1-a),alt=1.8); poe(F,g['c'],770+700*(1-b),1260,1,1.1*math.sin(t*1.6+2)+10*(1-b),alt=1.8)
    bate(F,g['ex'],540,1730,t,T3['gue']-.10,rot=-3,sd=4); return F
def s3b(t):
    g=g3(); u=t-T3['ped']; z=1+.02*u; F=chao(g['b2'],0,-8*u,1.05+.01*u); poe(F,g['te'],540,860); poe(F,g['n'],540,700,z,0,alt=1.6); bate(F,g['j'],345,1090,t,T3['ped']+.28,rot=-3,sd=3); h=g['n'].h; w=g['n'].w; P=lambda a,b:np.stack([np.linspace(540+(a[0]-.5)*w*z,540+(b[0]-.5)*w*z,30),700+(a[1]-.5)*h*z+3*np.sin(np.linspace(0,9,30))],1); tm=T3['met']-.12
    F=risco(F,P((.855,.715),(.975,.715)),(t-tm)/.10,VM,10); F=risco(F,P((.05,.795),(.40,.795)),(t-tm-.12)/.16,VM,10,0); bate(F,g['ar'],560,1290,t,T3['met']+.10,rot=-5,sd=7,dy=-300); bate(F,g['me'],540,1610,t,T3['met']-.02,rot=-3,sd=5); return treme(F,t,T3['met']+.3,.8)
@guarda(None)
def _monte():
    r=np.random.default_rng(3); o=[]
    for l in range(7):
        q=.30+.70*(l+1)/7
        for j in range(int(30*q)): o.append((540+(r.random()-.5)*(1020*q-180),1330+l*62+r.uniform(-8,8),90+r.uniform(-34,34)+(180 if r.random()<.5 else 0),r.random()))
    return o
def s3c(t):
    g=g3(); u=t-T3['gov']; F=chao(g['b3'],0,-8*u,1.05+.01*u); poe(F,g['ce'],540,760); poe(F,g['pl'],540,760,1.0+.015*u,1.2,alt=1.5); poe(F,g['ch'],540,1560); b,r=marcha(t)
    cai_(F,g['s1'],190,830+b,t,T3['sol']-.10,rot=-r,sd=1); cai_(F,g['s2'],885,830+b,t,T3['sol']+.10,rot=r,sd=2); cai_(F,g['m'],530,780+b,t,T3['maj']-.05,rot=r*.6,sd=3); bate(F,g['t1'],540,235,t,T3['maj']+.25,rot=-4,sd=3); bate(F,g['t2'],820,385,t,p('c','soldados')-.02,rot=3,sd=4); M=_monte(); a,z=T3['dez']-.25,T3['bal']+.35
    for x,y,g_,q in sorted(M,key=lambda m:m[1]):
        t0=lp(a,z,1-(y-1330)/400*.62-.38*q)
        if t>t0: e=entra(t0,t0+.28,t,2); poe(F,g['bl'],x,y-1100*(1-e),1,g_+200*(1-e),alt=.7+3*(1-e))
    bate(F,g['t3'],540,1745,t,T3['dez']-.02,rot=-3,sd=6); return F
# ---------------------------------------------------------------- 4 os combates
T4=dict(ini=T3['fim'],ata=p('d','ataque'),esp=p('d','espalharam'),dep=p('d','depois')-.28,emb=p('d','emboscada'),mai=p('d','mais'),mira=p('d','mira'),arma=p('d','arma')-.34,tra=p('d','travou'),so=p('d','só')-.24,doz=p('d','doze'),fim=J['e']['s']-.30)
@guarda(None)
def g4():
    i=fig('atirador',w=2050); m=emu(44); m=caixa(m,.3).copy(); m[...,:3]=np.array([.35,.22,.13]); pa=papel(5,980,1440,(1.,.94,.79)).copy(); pa=cartao(pa,16,8); H,W_=pa.shape[:2]
    for l in range(40):
        for j in range(25): cola(pa[...,:3],m,W_/2+(j-12)*36.2,H/2+(l-19.5)*34,None)
    v=caixa(emu(104),.3); v[...,:3]=np.array(VM)
    return dict(bg=fundo(41,.5,'ba',2),tr=faixa(1060,1300,TRIGO),ch=Cam(chapada(1300,640)),at=Cam(rc('atirador',w=930)),cu=T_('Cada um por si',138,ang=0,mx=56),b2=fundo(42,.5,'ab',-2),co=Cam(chapada(1300,640,OLIVA)),mi=Cam(mira(330,VM,14),False),mm=T_('Mais de mil na mira',104,CREME,VM,0,mx=52),b3=fundo(43,.5,'ba',1.5),ol=faixa(1060,1380,OLIVA),pe=Cam(recorte(i[:,int(.085*2050):int(.085*2050)+1150],13,3)),bl=Cam(recorte(bala(200),6,2)),tv=T_('Travou!',260,CREME,VM,0,mx=76),b4=fundo(44,.5,'ab',-1.5),pa=Cam(pa),v=Cam(recorte(v,5,3)),s=T_('Só 12',280,CREME,VM,0,mx=80))
FU=[(230,300,360,1,.05),(840,290,380,-1,.16),(500,520,430,-1,.0),(180,760,500,-1,.10),(900,720,520,1,.04),(470,1010,580,1,.13),(760,960,480,1,.2),(330,560,400,-1,.22)]
def s4a(t):
    g=g4(); u=t-T4['ini']; F=chao(g['bg'],0,-8*u,1.05+.01*u); poe(F,g['tr'],540,800); ti=T4['ata']+.05
    for x,y,h,s,d in sorted(FU,key=lambda a:a[1]):
        t0=ti+d; yg=y+h*.48
        if t<t0: F=poe(F,E_(h,round(6*math.sin(t*2+x)),round(8*math.sin(t*2.6+y))),x,yg-.477*h,sx=s)
        else: v=t-t0; X=x+s*(150*v+330*v*v*(.7+d)); ave_(F,X,yg-60*math.sin(min(1,v*3)*math.pi),h,t,'corre',s,x/300,f=3.0); poeira(F,X-s*h*.3,yg,t,h/420,-s*90,4,int(x)%5,2.2) if abs(X-540)<800 else 0
    poe(F,g['ch'],540,1700); re=6*math.sin(t*70) if ti-.05<t<ti+1.0 else 0; poe(F,g['at'],590+re,1480,1,alt=1.6); rajada(F,118+re,1430,t,ti-.05,ti+1.0); bate(F,g['cu'],540,1750,t,T4['esp']-.05,rot=-3,sd=3); return treme(F,t,ti,.5,.5)
def s4b(t):
    g=g4(); u=t-T4['dep']; F=chao(g['b2'],0,-8*u,1.05+.01*u); z=1+.02*u; cam=(540,960,z,0); W(F,g['tr'],540,820,cam); bando_(F,t,[(420,180,105),(540,220,130),(680,270,160),(840,330,200),(1030,410,245),(1260,510,310)],.25,s=7,cam=cam,t0=T4['dep']-.55); poe(F,g['co'],540,1680); poe(F,g['at'],570,1460,alt=1.6)
    t0=T4['emb']-.1
    if t>t0: q=ease(T4['mai']-.2,T4['mira'],t); e=sai(t0,t0+.5,t); w=1-q; x=540+w*(260*math.sin((t-t0)*2.3)); y=760+w*(190*math.sin((t-t0)*3.4+1)); tk=math.exp(-7*max(0,t-T4['mira']))*(t>T4['mira']); poe(F,g['mi'],x,y,lp(1.8,1,e)*(1.06-.06*q+.10*tk),0,1,min(1,e*1.4))
    bate(F,g['mm'],540,1740,t,T4['mai']-.05,rot=-3,sd=4); return F
def s4c(t):
    g=g4(); u=t-T4['arma']; tt=T4['tra']+.02; fo=t<tt; z=1+.03*u; F=chao(g['b3'],0,-8*u,1.05+.01*u); poe(F,g['ol'],540,880); re=9*math.sin(t*75)*fo; am=-26*math.exp(-9*max(0,t-tt))*(not fo)
    a=sai(tt+.28,tt+.62,t)                                      # um emu vem ver o que houve
    if a>0: F=poe(F,E_(1150,round(30+4*math.sin(t*3)),round(-18+14*math.sin(t*4.2)),(0,0),(-14,10)),-170-520*(1-a),1500-.477*1150,1,alt=1.6)
    poe(F,g['pe'],lp(580,640,ss(tt,tt+.5,t))+re+am,900+am*.3,z,alt=1.8); rajada(F,70+re,838,t,T4['arma']+.12,tt,1.2)
    for j,(x,y,r) in enumerate(((330,1240,30),(560,1330,-50),(790,1250,75),(660,1190,10),(430,1370,120))):
        t0=T4['arma']+.14+j*.09; v=t-t0
        if v>0: q=min(1,v/.45); poe(F,g['bl'],lp(640,x,q),lp(820,y,q*q)-260*math.sin(math.pi*q)*.8,.8,r+500*(1-q),alt=.7+4*(1-q))
    bate(F,g['tv'],540,1610,t,T4['tra']-.02,rot=-5,sd=5,d=.2); return treme(F,t,tt+.06,1.4)
XX_=(58,120,201,279,339,452,517,590,664,739,821,916)
def s4d(t):
    g=g4(); u=t-T4['so']; z=1+.02*u; F=chao(g['b4'],0,-8*u,1.05+.01*u); poe(F,g['pa'],540,860,z)
    for j,n in enumerate(XX_):
        b=brota(t,T4['so']+.34+j*.045,.2)
        if b>0: poe(F,g['v'],540+(n%25-12)*36.2*z,860+(n//25-19.5)*34*z,b*z*(1+.05*math.sin(t*9+j)),alt=.8)
    bate(F,g['s'],540,1670,t,T4['doz']-.06,rot=-4,sd=6); return F
# ---------------------------------------------------------------- 5 o caminhão
T5=dict(ini=T4['fim'],bot=p('e','botaram'),met=p('e','metralhadora'),cam=p('e','caminhão'),mas=p('e','mas')-.26,cor=p('e','corriam'),fim=J['f']['s']-.30)
@guarda(None)
def g5():
    f=dict(bg=fundo(51,.5,'ba',-2),ce=faixa(1040,1200,CEU,9),ch=Cam(chapada(1500,700)),ca=Cam(rc('caminhao',w=1000,esp=1)),s=Cam(rc('soldado2',h=780)),a=Cam(arma(640)),pb=T_('Plano B',230,CREME,PRETO,0,mx=70),b2=fundo(53,.5,'ba',-1.5),tr=faixa(1060,1240,TRIGO,9),cm=T_('Corriam mais',160,CREME,VM,0,mx=60)); return f
def carro(F,x,y,k,t,ts=-9,ta=-9,f=1.):
    """caminhão aos solavancos, com o soldado e a metralhadora em cima"""
    g=g5(); b=f*(7*math.sin(t*17)+5*math.sin(t*29+1)); r=f*(1.3*math.sin(t*13)+.7*math.sin(t*23)); S=sai(ts,ts+.3,t); c=(x,y+b*k,1,r)
    Z=lambda c_,dx,dy,rot=0.,al=1.: W(F,c_,540+dx*k,960+dy*k,(540,960,1,0),k=k,rot=rot,al=al)
    q=math.radians(-r); G=lambda dx,dy:(x+k*(dx*math.cos(q)-dy*math.sin(q)),y+b*k+k*(dx*math.sin(q)+dy*math.cos(q)))
    if t>ts: poe(F,g['s'],*G(260,-340+620*(1-S)+f*5*math.sin(t*21)),k,r*1.6,alt=1.6)
    poe(F,g['ca'],*G(0,0),k,r,alt=1.8)
    if t>ta: a=entra(ta,ta+.24,t,2); poe(F,g['a'],*G(0,-480-700*(1-a)+f*7*math.sin(t*21+.6)),k,-7+r*1.6-24*(1-a),alt=1.8+4*(1-a))
    return F
def s5a(t):
    g=g5(); u=t-T5['ini']; F=chao(g['bg'],0,-8*u,1.05+.01*u); poe(F,g['ce'],540,800); rolo(F,g['ch'],540,1660,t,260); a=sai(T5['ini']+.1,T5['ini']+.95,t,2); poeira(F,lp(1700,960,a),1380,t,1.5,240,7); F=carro(F,lp(1500,540,a),1130,1,t,T5['met']-.25,T5['met']+.12,1); bate(F,g['pb'],540,1650,t,T5['cam']-.05,rot=-4,sd=3); return treme(F,t,T5['met']+.36,.7)
def s5b(t):
    g=g5(); u=t-T5['mas']; F=chao(g['b2'],0,-8*u,1.05+.01*u); poe(F,g['tr'],540,780)
    for j in range(7): y=300+j*120; x=((t*1900+j*433)%1700)-300; cv2.line(F,(int(x),y),(int(x+170+20*j),y),(.97,.84,.58),5,cv2.LINE_AA)
    poe(F,g['ch'],540+((t*900)%200)-100,1700); e=ease(T5['mas'],T5['fim'],t); xc=lp(620,900,e); poeira(F,xc+270,930,t,1.1,230,6); F=carro(F,xc,790,.50,t,f=2.)
    for j,(a,b,yg,h,d) in enumerate(((1250,250,860,430,0),(1500,640,1330,620,.15),(1420,330,1560,760,.05))): q=sai(T5['mas']-.05+d,T5['cor']+.5+d,t,1.7); x=lp(a,b,q)-60*(t-T5['mas']); poeira(F,x+h*.34,yg,t,h/430,200,5,j,2.4); ave_(F,x,yg,h,t,'corre',-1,j*.3,f=3.4)
    bate(F,g['cm'],540,1740,t,T5['cor']-.05,rot=-3,sd=4); return F
# ---------------------------------------------------------------- 6 tanques, retirada, placar
T6=dict(ini=T5['fim'],dis=p('f','disse'),eles=p('f','eles'),agu=p('f','aguentavam'),bal=p('f','bala'),tan=p('f','tanques'),dez=p('f','dezembro')-.42,exe=p('f','exército'),emb=p('f','embora'),mor=p('f','mortes')-.30,con=p('f','confirmadas'),men=p('f','menos'),mil=p('f','mil'),vin=p('f','vinte'),fim=J['g']['s']-.30)
@guarda(None)
def g6():
    pa=cartao(papel(9,860,1180,(1.,.94,.79)),16,8); return dict(bg=fundo(61,.5,'ab',1.5),ol=faixa(1040,1300,OLIVA),ch=Cam(chapada(1300,640)),tk=Cam(rc('tanque',w=1020)),ct=T_('Como tanques',142,CREME,PRETO,0,mx=60),bl=Cam(recorte(bala(130),5,2)),b2=fundo(62,.5,'ba',-1.5),ce=faixa(1040,1240,CEU,7),**{n:Cam(rc(n,h=h,esp=1)) for n,h in(('soldado1',820),('soldado2',820),('major',900))},df=T_('Dezembro: fim',140,CREME,VM,0,mx=56),b3=fundo(63,.5,'ab',2),te=faixa(1000,1460,TERRA),pa=Cam(pa),mc=TX('Mortes confirmadas',88),de=TX('de',100),vm=TX('20.000',250))
@guarda(None)
def busto(pesc,cab): return Cam(recorte(emu(1700,pesc,cab,quepe=quepe(),jan=(1690,560,2250,1700)),13,3),True,(275,1100))
@guarda(None)
def num(n): return TX(str(n),330,(158,28,24))
def s6a(t):
    g=g6(); u=t-T6['ini']; F=chao(g['bg'],0,-8*u,1.05+.01*u); poe(F,g['ol'],540,840); poe(F,g['ch'],540,1710); a=sai(T6['ini']+.05,T6['ini']+1.1,t,2); m=1-ss(T6['ini']+.9,T6['ini']+1.3,t)*.6; x=lp(-620,540,a); b=3*m*math.sin(t*31); s=sai(T6['eles']-.25,T6['eles']+.2,t); tb=T6['bal']-.1
    if s>0: poe(F,busto(round(3*math.sin(t*2)),round(8*math.sin(t*2.7))),x+195,1085+760*(1-s)+b,1,alt=1.5)
    poeira(F,x-420,1400,t,1.2,-160,5); poe(F,g['tk'],x,1120+b,1,.5*m*math.sin(t*19),alt=1.8)
    for j in range(9):                                          # as balas batem e voltam
        t0=tb-.28+j*.085; v=t-t0; yb=(620,760,1080,560,1180,700,990,820,1120)[j]; xb=(655,660,70,660,40,655,110,660,60)[j]
        if 0<v<.16: poe(F,g['bl'],lp(-120,xb,v/.16),yb,1,-90,alt=2)
        elif .16<=v<1.1: w=v-.16; poe(F,g['bl'],xb-(260+60*(j%3))*w,yb-(260+90*(j%4))*w+1500*w*w,1,-90+900*w,alt=3); poe(F,_fogo(j%4),xb,yb,.45,0,al=1-cl(w/.09)) if w<.09 else 0
    bate(F,g['ct'],540,1680,t,T6['tan']-.06,rot=-3,sd=3); return F
def s6b(t):
    g=g6(); u=t-T6['dez']; F=chao(g['b2'],0,-8*u,1.05+.01*u); poe(F,g['ce'],540,800); poe(F,g['ch'],540,1660); v=max(0,t-T6['dez']-.1)
    for j,(n,x,h) in enumerate((('soldado2',330,820),('major',620,900),('soldado1',900,820))): b,r=andar(t+j*.13,1.7); k=1-.12*ease(T6['dez'],T6['mor'],t); poe(F,g[n],x-150*v-40*v*v,1290-h*.5*k+b,k,-4+r*1.2,alt=1.6-b/16)
    x=lp(1300,800,sai(T6['exe']-.3,T6['emb']-.1,t,1.5)); F=ave_(F,x,1560,620,t,'anda',-1,q=1,f=1.6,ph=.4-1.6*(T6['emb']-.1)) if t<T6['emb']-.1 else poe(F,olha(620,t,1,8,14),x,1560-.477*620,sx=-1)
    bate(F,g['df'],540,1740,t,T6['dez']+.40,rot=-3,sd=4); return F
def s6c(t):
    g=g6(); u=t-T6['mor']; z=1+.015*u; F=chao(g['b3'],0,-8*u,1.05+.01*u); poe(F,g['te'],540,900); poe(F,g['pa'],540,860,z,-2); letreiro(F,g['mc'],540,430,t,T6['mor']+.24,-2); n=int(986*sai(T6['con'],T6['mil']-.05,t,2.2))
    if t>T6['con']-.05: poe(F,num(n if n<986 else 986),540,660,1+.10*math.exp(-8*max(0,t-T6['mil']))*(t>T6['mil']-.05),-2,som=False)
    tv=T6['vin']-.28; letreiro(F,g['de'],540,905,t,tv-.12,-2); letreiro(F,g['vm'],540,1090,t,T6['vin']-.05,-2); tx=T6['mil']+.2; x=lp(-300,540,sai(T6['mil']-.2,T6['vin']+.1,t,1.5)); h=560
    F=ave_(F,x,1810,h,t,'anda',1,q=1,f=1.7,ph=.4-1.7*(T6['vin']+.1)) if t<T6['vin']+.1 else poe(F,olha(h,t,1,6,12),x,1810-.477*h)
    return treme(F,t,T6['vin']+.1,.9)
# ---------------------------------------------------------------- 7 três pedidos, não, continuam lá
T7=dict(ini=T6['fim'],ped=p('g','pediram'),tres=p('g','três'),vez=p('g','vezes'),gov=p('g','governo'),nao=p('g','não'),e=J['g']['w'][[i for i,w in enumerate(J['g']['w']) if w[0]=='emus'][0]-2][1]-.34,emu=p('g','emus'),con=p('g','continuam'),hoj=p('g','hoje'))
@guarda(None)
def g7():
    L_=[]
    for j in range(3): c=cartao(papel(8+j,300,380,(1.,.94,.79)),10,8+j); H,Q_=c.shape[:2]; o=c[...,:3].copy(); cola(o,texto(f'{j+1}º',110,(158,28,24)),Q_/2,H/2-60,None); cola(o,texto('Pedido',66),Q_/2,H/2+60,None); L_.append(Cam(np.dstack([o,c[...,3]])))
    return dict(bg=fundo(71,.5,'ba',1.5),tr=faixa(1040,1400,TRIGO),pa=Cam(foto('parlamento.jpg',1000,.06,.84,.105,.508)),l=L_,tv=T_('Três vezes',170,ang=0,mx=60),n=T_('NÃO',420,CREME,VM,0,mx=90),b2=fundo(73,.5,'ab',-2),ce=faixa(1040,1500,CEU),m=Cam(mapa(960)),cl_=T_('Continuam lá',160,CREME,VM,0,mx=60))
def s7a(t):
    g=g7(); u=t-T7['ini']; z=1+.018*u; F=chao(g['bg'],0,-8*u,1.05+.01*u); poe(F,g['tr'],540,880); poe(F,g['pa'],540,720,z,1.5,alt=1.5); tn=T7['nao']+.02
    for j,(x,y,r) in enumerate(((240,1260,-8),(540,1300,3),(840,1250,9))):
        t0=(T7['ped']-.05,T7['ped']+.45,T7['tres']-.05)[j]; v=t-tn
        if v<=0: bate(F,g['l'][j],x,y,t,t0,rot=r,sd=j+2)
        elif v<1: poe(F,g['l'][j],x+(j-1)*900*v,y-500*v+1900*v*v,1,r+(j-1)*260*v+80*v,alt=3)
    bate(F,g['tv'],540,1660,t,T7['tres']+.08,tn-.05,rot=-3,sd=5); bate(F,g['n'],540,1300,t,T7['nao']-.14,rot=-6,sd=6,d=.18,tam=2.2); return treme(F,t,tn+.02,1.8,.55)
LA=[(300,1010,300,1,.1),(800,1080,330,-1,.25),(880,1420,360,-1,.4),(250,1440,340,1,.55),(560,980,240,1,.7)]
def s7b(t):
    g=g7(); u=t-T7['e']; z=1.0+.02*u; F=chao(g['b2'],0,-8*u,1.05+.01*u); poe(F,g['ce'],540,900); a=sai(T7['e']+.02,T7['e']+.45,t); poe(F,g['m'],540,1180,z,-3,alt=1.6); tc=T7['con']
    for x,y,h,s,d in sorted(LA,key=lambda a:a[1]):
        b=brota(t,tc+d)
        if b>0: poe(F,olha(h,t,0,7,14,x),x,y+(1-b)*40-.477*h*b,b,sx=s)
    ta=T7['emu']+.25; xe=lp(-500,520,sai(T7['e']+.05,ta,t,1.5)); h=1180; yg=1400
    F=ave_(F,xe,yg,h,t,'anda',1,q=1,f=1.5,ph=.4-1.5*ta) if t<ta else poe(F,E_(h,round(5*math.sin((t-ta)*1.6)),round(11*math.sin((t-ta)*2.6)),q=1),xe,yg-.477*h,alt=2)
    bate(F,g['cl_'],540,1700,t,tc-.04,rot=-3,sd=3); return F
# ---------------------------------------------------------------- filme
LI=[(s1a,T1['man'],'m',.42,(330,900)),(s1b,T1['ini'],'f',.40,1),(s1c,T2['ini'],'p',.44,dict(eixo='x')),(s2a,T2['vin'],'p',.42,{}),(s2b,T2['dev'],'p',.42,dict(eixo='x')),(s2c,T3['ini'],'f',.40,1),(s3a,T3['ped'],'p',.42,dict(eixo='x')),(s3b,T3['gov'],'p',.42,{}),(s3c,T4['ini'],'f',.42,-1),(s4a,T4['dep'],'p',.42,dict(eixo='x')),(s4b,T4['arma'],'m',.34,(540,1420)),(s4c,T4['so'],'p',.38,{}),(s4d,T5['ini'],'f',.40,1),(s5a,T5['mas'],'p',.40,dict(eixo='x',sen=-1)),(s5b,T6['ini'],'p',.42,{}),(s6a,T6['dez'],'f',.42,1),(s6b,T6['mor'],'p',.42,dict(eixo='x',sen=-1)),(s6c,T7['ini'],'p',.44,{}),(s7a,T7['e'],'f',.42,1),(s7b,1e9,'',0,{})]
def quadro(t):
    for i,(f,a,c,d,k) in enumerate(LI):
        if t<a: return f(t)
        if t<a+d:
            G=LI[i+1][0]; q=(t-a)/d
            if c=='p': return pano(f(t),G(t),q,**k)
            if c=='f': return folha(f(t),G(t),lp(-130,A+60,entra(0,1,q,2)) if k>0 else lp(A+130,-60,entra(0,1,q,2)),k,1+i%3)
            b=ss(.35,1,q); F=perto(f(t),entra(0,1,q,2),*k,2.2); return F*(1-b)+G(t)*b if b>0 else F
if __name__=='__main__': roda(quadro,dict(T1=T1,T2=T2,T3=T3,T4=T4,T5=T5,T6=T6,T7=T7,dur=DUR,trans=[(a,c,d) for _,a,c,d,_ in LI[:-1]]))
