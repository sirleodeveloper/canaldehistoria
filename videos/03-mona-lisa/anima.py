"""Vídeo 3, o roubo da Mona Lisa: as colagens aprovadas em movimento. Uso: ver motor/animacao.py"""
import quadros; from quadros import *; from animacao import *
def W(F,c,x,y,cam=(540,960,1.,0.),k=1.,rot=0.,**a):
    """põe a camada pela câmera: (centro x, centro y, zoom, giro)"""
    cx,cy,z,r=cam; q=math.radians(-r); dx,dy=(x-cx)*z,(y-cy)*z; return poe(F,c,540+dx*math.cos(q)-dy*math.sin(q),960+dx*math.sin(q)+dy*math.cos(q),k*z,rot+r,**a)
def risco(F,P,q,cor=VM,e=11,s=1):
    """lápis vermelho: desenha o caminho P até a fração q"""
    n=int(len(P)*cl(q))
    if n<2: return F
    m=np.zeros((A,L),'u1'); cv2.polylines(m,[np.int32(P[:n]*8)],False,255,e,cv2.LINE_AA,3); m=m.astype('f4')[...,None]/255*_ris[s%2]; return F*(1-m)+np.array(cor,'f4')*m
_ris=[np.clip(.74+.4*ruido(A,L,6,s,2),0,1)[...,None] for s in(1,2)]
def volta_(x,y,rx,ry,s=1): a=np.linspace(-.4,2*np.pi+.5,120); return np.stack([x+(rx+.09*rx*np.sin(3*a+s)+a*2)*np.cos(a),y+(ry+.07*ry*np.cos(2*a+s)+a*2)*np.sin(a)],1)
def carimbo(s,px,cor=VERM):
    i=texto(s,px,cor); a=i[...,3]>.2; ys,xs=np.where(a); i=i[ys.min():ys.max()+1,xs.min():xs.max()+1]; h,w=i.shape[:2]; P=46; o=np.zeros((h+2*P,w+2*P,4),'f4'); o[...,:3]=np.array(cor,'f4')/255; o[P:-P,P:-P,3]=i[...,3]
    b=np.zeros(o.shape[:2],'u1'); cv2.rectangle(b,(10,10),(w+2*P-11,h+2*P-11),255,10,cv2.LINE_AA); o[...,3]=np.maximum(o[...,3],b/255.); o[...,3]*=np.clip(1.25-.9*np.clip(ruido(*o.shape[:2],9,4,3)-.45,0,1)*2,0,1)
    k=np.zeros_like(o); k[...,:3]=np.array([.95,.91,.80]); k[4:-4,4:-4,3]=.93; a=o[...,3:]; return Cam(np.dstack([k[...,:3]*(1-a)+o[...,:3]*a,np.maximum(k[...,3],a[...,0])]).astype('f4'))
def treme(F,t,t0,f=1.,d=.45):
    i=impacto(t,t0,f,d); e=cl((t0+d-t)/(.6*d)); return mov(F,i[0]*e,i[1]*e,1+.025*ease(0,1,e),i[2]*e) if t0<=t<t0+d else F
andar=lambda t,f=1.9:(-16*abs(math.sin(math.pi*f*t)),2.2*math.sin(math.pi*f*t))
# ---------------------------------------------------------------- 1 moldura e roubo
B=J['b']['s']
T1=dict(quadro=p('a','quadro'),mais=p('a','mais'),vem=p('a','vem'),um=p('a','um'),roubo=p('a','roubo'),fim=B-.52)
@guarda(None)
def g1():
    m=mona(700); m=m[:1075]; f=recorte(quente(moldura(900,False),1.08),13,3)
    return dict(bg=fundo(11,.55,'ab',-1.5),red=Cam(guache(1000,1320,VM,5)),f=Cam(f),m=Cam(m,False),ms=Cam(recorte(m,9,2)),nome=T_('Mona Lisa',150,ang=0,mx=64),um=TX('um',130,CREME),ro=TX('ROUBO',152,MARFIM))
def s1(t,G=None):
    g=g1(); e=ease(.25,1.75,t); d=entra(T1['fim'],B+.12,t,2.2); z=math.exp(lp(math.log(2.9),0,e))*(1+.012*max(0,t-1.7))*math.exp(1.05*d); cam=(540,lp(650,960-60*d,e),z,lp(-3,0,e)); F=chao(g['bg'],0,0,1.03+.5*(z-1)*.3)
    W(F,g['red'],540,880,cam); tv=T1['vem']+.02; u=entra(tv+.18,tv+.62,t,2); pu=ss(tv-.05,tv+.2,t); r=-1.5
    if t<tv-.05: W(F,g['m'],540,852,cam,rot=-r*-1)
    if G is not None and d>0:                                   # pela moldura vazia se entra no Louvre
        a=ss(.05,.5,d); h=np.array([(-335,-520),(335,-520),(335,520),(-335,520)])*z; q=math.radians(-r); R=np.array([[math.cos(q),-math.sin(q)],[math.sin(q),math.cos(q)]]); P=h@R.T+np.array([540,960+(850-cam[1])*z]); k=np.zeros((A,L),'u1'); cv2.fillPoly(k,[np.int32(np.clip(P,-3000,5000)*8)],255,cv2.LINE_AA,3); k=k.astype('f4')[...,None]/255*a; F*=1-k; F+=G*k
    W(F,g['f'],540,850,cam,rot=r,alt=1.7)
    if tv-.05<=t<tv+.65: W(F,g['ms'],540-60*u,852+1900*u,cam,k=1+.13*pu,rot=r*1-9*pu-25*u,alt=1+4*pu)
    if d<.6:
        al=1-ss(.1,.55,d)
        for c,y,t0,da in((g['um'],710,T1['um']-.03,.16),(g['ro'],860,T1['roubo']-.06,.16)):
            if t>=t0: q=sai(t0,t0+da,t); W(F,c,540,y,cam,k=1+.7*(1-q),rot=-3,al=q*al,som=False)
    bate(F,g['nome'],540,1600,t,T1['mais']-.45,tv+.05,rot=-3,sd=3); return treme(F,t,T1['roubo']-.02,1.2)
# ---------------------------------------------------------------- 2 Louvre, o homem de jaleco
T2=dict(seg=p('b','segunda'),data=B+.05,fech=p('b','fechado'),homem=p('b','um'),entra=p('b','entra'),tira=p('b','tira'),par=p('b','parede',fim=True),vai=p('b','vai'),ela=p('b','ela',fim=True),ning=p('c','ninguém'),perc=p('c','percebe',fim=True),so=p('c','só')-.30); T2['mer']=T2['homem']-.50
@guarda(None)
def g2():
    i=ler('louvre.jpg'); H,Q=i.shape[:2]; c=quente(tam(area(i,.05*H,.93*H,.03*Q,.56*Q),w=1400),1.05); pl=np.zeros((420,620,4),'f4'); q=cartao(papel(4,560,250,(.97,.90,.75)),10,6); cola(q[...,:3],texto('FECHADO',118,VERM),q.shape[1]/2,q.shape[0]/2+12,None); pl[100:100+q.shape[0],20:20+q.shape[1]]=q
    f=np.zeros((420,620),'u1'); [cv2.line(f,(310,14),(x,125),255,4,cv2.LINE_AA) for x in(110,505)]; f=f/255.*(1-pl[...,3]); pl[...,:3]=np.where(f[...,None]>0,np.array([.2,.15,.1]),pl[...,:3]); pl[...,3]=np.maximum(pl[...,3],f); pl=pl.astype('f4'); cv2.circle(pl,(310,14),13,(.55,.12,.1,1),-1,cv2.LINE_AA)
    return dict(bg=fundo(21,.5,'ba',2),foto=Cam(cartao(np.clip(c,0,1),32,7)),data=T_('Paris, 1911',140,ang=0,mx=60),seg=T_('Segunda-feira',104,CREME,VM,0,mx=52),pl=Cam(pl,True,(310,14)),wall=Cam(parede(1500),False),q=Cam(quente(moldura(430),1.05)),qr=Cam(recorte(quente(moldura(430),1.05),9,3)),h=Cam(recorte(ladrao(1500),13,3)),ouro=fundo(23,.6,'dc',-2),card=Cam(guache(900,1560,(.78,.62,.34),9)),sete=T_('7 da manhã',130,ang=0,mx=56))
def s2a(t):
    g=g2(); u=t-B; q=sai(B-.1,B+1.2,t); z=1.10-.10*q+.10*ease(1.0,5.6,u)+.006*max(0,u); cam=(540,960,z,0); F=chao(g['bg'],0,-8*u,1.05+.01*u); W(F,g['foto'],540,880,cam,k=1/1.4,rot=-1.5,alt=1.6); bate(F,g['data'],470,330,t,T2['data'],rot=-3,sd=3); bate(F,g['seg'],640,520,t,T2['seg']-.06,rot=2,sd=6); t0=T2['fech']-.16
    if t>t0: v=t-t0; c=sai(t0,t0+.22,t); poe(F,g['pl'],640,1180-900*(1-c),1.08,-2+13*math.exp(-2.6*v)*math.cos(8.5*v),alt=1.8+3*(1-c))
    return F
def homem(F,t,x,y=1330,k=1.,anda=1.,com=True,lado=1):
    g=g2(); b,r=andar(t); poe(F,g['h'],x,y+b*anda,k,r*anda,alt=2.2)
    if com: poe(F,g['qr'],x-235,y-190+b*anda*1.3,k,-9+r*1.5*anda,alt=1.8)
    return F
def s2b(t,so_fundo=False):
    g=g2(); u=t-T2['homem']; z=1.14-.10*sai(T2['homem']-.45,T2['homem']+.9,t)+.008*max(0,u); F=np.zeros((A,L,3),'f4'); cam=(540,960,z,0); W(F,g['wall'],540,1039,cam); ti=T2['tira']
    xh=lp(1480,800,ease(T2['homem']-.30,T2['homem']+1.0,t)); an=1-ss(T2['homem']+.7,T2['homem']+1.0,t)+ss(T2['vai']-.25,T2['vai'],t); e=ease(ti+.0,ti+.95,t)
    if t<ti: W(F,g['q'],480,850,cam)
    if so_fundo: return F
    px,py=540+(480-540)*z,960+(850-960)*z; b,r=andar(t); hk=1.; 
    if t>=ti and e<1: poe(F,g['qr'],lp(px,xh-235,e)-30*math.sin(math.pi*e),lp(py,1140,e)-120*math.sin(math.pi*e),lp(z,hk,e)*(1+.18*math.sin(math.pi*e)),-9*e+7*math.sin(6*math.pi*min(.33,e)),alt=1+5*math.sin(math.pi*e)) if e<.55 else None
    poe(F,g['h'],xh,1330+b*an,hk,r*an+(-4*math.sin(math.pi*cl((t-ti)/.9))),alt=2.2)
    if t>=ti and e>=.55: poe(F,g['qr'],lp(px,xh-235,e)-30*math.sin(math.pi*e),lp(py,1140,e)-120*math.sin(math.pi*e)+b*an*1.3*ss(.9,1,e),lp(z,hk,e)*(1+.18*math.sin(math.pi*e)),-9*e+r*1.5*an,alt=1+5*math.sin(math.pi*e)+.8)
    return F
def s2c(t):
    """ele anda no lugar e o cenário corre atrás dele; depois some pela esquerda"""
    g=g2(); tp=T2['vai']-.02; q=(t-tp)/.95; u=max(0,t-tp-.9)
    def ouro(): F=chao(g['ouro'],30*u,0,1.05); poe(F,g['card'],560+14*u,900,1,2); return F
    F=pano(s2b(t,True),ouro(),q,'x',-1) if q<1 else ouro(); 
    x=lp(800,640,ease(tp,tp+1.,t)); x=lp(x,-700,entra(T2['ning']-.05,T2['perc']+.35,t,1.7)); homem(F,t,x,lp(1330,1010,ease(tp,tp+1.,t))); return bate(F,g['sete'],540,1690,t,T2['ela']-.55,rot=-3,sd=5)
# ---------------------------------------------------------------- 3 o pintor e os ganchos
T3=dict(ini=T2['so'],seg=p('c','seguinte'),pin=p('c','pintor'),enc=p('c','encontra'),qua=p('c','quatro'),gan=p('c','ganchos'),fim=J['d']['s']-.38)
@guarda(None)
def g3():
    i=ler('beroud.jpg'); i=np.clip(i+.35*(i-cv2.GaussianBlur(i,(0,0),2)),0,1); H,Q=i.shape[:2]; c=tam(area(i,.10*H,.985*H,.38*Q,.90*Q),w=1010); c=c[:1380]; w=parede(1010)[:c.shape[0]]
    return dict(bg=fundo(31,.55,'bc',1.5),a=Cam(cartao(np.clip(c,0,1),22,7)),b=Cam(cartao(w,22,9)),h=c.shape[0]+44,dia=T_('O dia seguinte',118,ang=0,mx=56),g4=T_('4 ganchos',150,CREME,VM,0,mx=60))
def s3(t):
    g=g3(); u=t-T3['ini']; F=chao(g['bg'],0,-10*u,1.05+.012*u); tf=T3['enc']-.22; f=ease(tf,tf+.55,t); c=math.cos(math.pi*f); z=(1+.018*u)*(1+.16*math.sin(math.pi*f)); z2=1+.018*(t-tf); r=lp(1.2,-1,f); cy=870
    poe(F,g['a'] if c>0 else g['b'],540,cy,z if c>0 else z2*(1+.16*math.sin(math.pi*f)),r,max(.012,abs(c)),alt=1.5+5*math.sin(math.pi*f),luz=1-.25*math.sin(math.pi*f))
    bate(F,g['dia'],540,1640,t,T3['seg']-.12,tf+.02,rot=-3,sd=4); k=1010/640*z2; q=math.radians(1); w,h=1010+44,g['h']
    for j,(x,y) in enumerate(((249,317),(343,317),(219,443),(366,431))):
        t0=T3['qua']-.02+j*.19
        if t>t0: dx,dy=(x*1010/640+22-w/2)*z2,(y*1010/640+22-h/2)*z2; F=risco(F,volta_(540+dx*math.cos(q)+dy*math.sin(q),cy-dx*math.sin(q)+dy*math.cos(q),58,54,j),(t-t0)/.26,s=j)
    bate(F,g['g4'],540,1640,t,T3['gan']-.03,rot=-3,sd=6); return F
# ---------------------------------------------------------------- 4 Picasso e a fila
T4=dict(ini=T3['fim'],des=p('d','desconfia'),ate=p('d','até'),pic=p('d','picaço'),qdo=p('d','quando')-.28,mul=p('d','multidões'),fila=p('d','fila'),par=p('d','parede'),vaz=p('d','vazia'),fim=J['e']['s']-.36)
@guarda(None)
def g4():
    c=papel(8,720,980,(.93,.86,.70)); z=np.zeros((620,620,4),'f4'); z[...,:3]=.10*np.array([1.2,1,.9]); m=np.zeros((620,620),'u1'); cv2.ellipse(m,(310,215),(112,142),0,0,360,255,-1,cv2.LINE_AA); cv2.fillPoly(m,[np.int32([(262,320),(358,320),(366,385),(500,430),(560,520),(572,620),(48,620),(60,520),(120,430),(254,385)])],255,cv2.LINE_AA); z[...,3]=cv2.GaussianBlur(m.astype('f4')/255,(0,0),2); cola(c,z,360,390,None)
    i=ler('multidao.jpg'); H,Q=i.shape[:2]; c2=foto(tam(area(i,.30*H,.93*H,.05*Q,.64*Q),w=1400),1.15); h,w=c2.shape[:2]; r=ruido(h,w,120,4,4)*70+ruido(h,w,14,5,2)*12; yy,xx=np.mgrid[0:h,0:w].astype('f4')
    n=lambda s:cv2.GaussianBlur(ruido(h,w,80,s,2),(0,0),22)*6.28*2.2
    return dict(bg=fundo(41,.5,'cd',2),man=Cam(manchete('j_world.jpg',.13,.48,.215,.51,760)),sus=Cam(cartao(c,14,8)),int=TX('?',330,MARFIM),pic=TX('PICASSO',128,VERM),tira=T_('Suspeito',110,CREME,PRETO,0),c=c2,a=np.clip(yy-r-26,0,1),b=np.clip(yy-r,0,1),xx=xx,yy=yy,n=(n(3),n(5)),w=w,h=h)
def s4a(t):
    g=g4(); u=t-T4['ini']; F=chao(g['bg'],0,-10*u,1.05+.012*u); z=1+.014*u; bate(F,g['man'],610,470,t,T4['ini']+.30,rot=4,k=z,d=.3,sd=2); t0=T4['des']-.12; bate(F,g['sus'],560,1130,t,t0,rot=-4,k=z,d=.3,gir=-14,sd=5)
    if t>t0+.3: letreiro(F,g['int'],540,980,t,T4['ate']-.02,-4,z*(1+.03*math.sin(t*5))); letreiro(F,g['pic'],580,1460,t,T4['pic']-.04,-4,z,.16)
    bate(F,g['tira'],690,1690,t,T4['pic']+.22,rot=3,sd=7); return treme(F,t,T4['pic']-.01,1.)
def s4b(t,G=None):
    g=g4(); u=t-T4['qdo']; z=1.02+.014*u+.05*ease(T4['par'],T4['vaz']+.4,t); F=np.zeros((A,L,3),'f4'); cam=(540,960,z,0); W(F,g2()['wall'],540,1039-180,cam)
    t0=T4['par']-.1; P=np.concatenate([np.linspace(a,b,30) for a,b in zip(((255,360),(705,352),(712,985),(262,992)),((705,352),(712,985),(262,992),(250,350)))]).astype('f4'); P+=5*np.sin(np.arange(len(P))[:,None]*.35+np.array([0,2])); P=(P-np.array([540,960]))*z+np.array([540,960]); F=risco(F,P,(t-t0)/.55,e=13)
    e=sai(T4['mul']-.45,T4['mul']+.45,t,3)
    if e>0:
        w1,w2=g['n']; gan=np.clip((g['h']-g['yy'])/300,0.15,1); dx=3.2*np.sin(w1+t*5.2)*gan; dy=(4.6*np.sin(w2+t*6.4))*gan; c=cv2.remap(g['c'],(g['xx']+dx).astype('f4'),(g['yy']+dy).astype('f4'),1,borderMode=cv2.BORDER_REPLICATE); k=.90+.02*u; y=A-g['h']*k/2+70+(1-e)*1250; x=540+30-16*u
        i=np.dstack([c*g['a'][...,None]+np.array([.97,.94,.87],'f4')*(1-g['a'][...,None]),g['b']]); poe(F,Cam(i),x,y,k,0,alt=2.5)
    return F
# ---------------------------------------------------------------- 5 Peruggia, o baú, a polícia
T5=dict(ini=T4['fim'],lad=p('e','ladrão'),vin=p('e','vint'),cai=p('e','caixa'),vid=p('e','vidro'),por=p('e','por')-.42,dois=p('e','dois'),bau=p('e','baú'),pol=p('e','polícia')-.18,ate=p('e','até'),nada=p('e','nada'),fim=J['f']['s']-.38)
@guarda(None)
def g5():
    v=np.zeros((560,420,4),'f4'); yy,xx=np.mgrid[0:560,0:420].astype('f4'); s=(xx+yy*.55); v[...,:3]=np.array([.88,.95,.95]); v[...,3]=.16+.34*np.clip(1-abs(s-230)/46,0,1)+.22*np.clip(1-abs(s-330)/16,0,1); e=np.minimum(np.minimum(xx,419-xx),np.minimum(yy,559-yy)); v[e<9]=[.30,.26,.20,1]; v[(e>=9)&(e<12)]=[.95,.97,.95,.9]
    pol=tam(foto(caixa(ler(str(D/'rec/policial_rec.png'))),1.2),h=1180); m=mona(560)
    return dict(red=Cam(np.clip(np.ones((2200,1300,3),'f4')*np.array(VM,'f4')*(.85+.3*ruido(2200,1300,10,5,4))[...,None]*(.86+.28*ruido(2200,1300,300,7))[...,None],0,1),False),per=Cam(recorte(caixa(tam(foto(ler(str(D/'rec/peruggia.png')),1.15),w=1060)),15,3)),nome=T_('Vincenzo Peruggia',102,ang=0,mx=48),q=g2()['qr'],vid=Cam(v),bg=fundo(52,.55,'cd',2),card=Cam(guache(1000,1060,(.80,.66,.40),9)),bau=Cam(recorte(bau(980),13,3)),anos=T_('2 anos',190,ang=0,mx=70),pol=Cam(recorte(pol,13,3)),nada=T_('Nada.',180,CREME,PRETO,0,mx=70),m=m,R=(ruido(A,L,60,7,4)-.5)*.35)
def s5a(t,solto=True):
    g=g5(); u=t-T5['ini']; F=chao(g['red'],0,0,1.0+.01*u); z=1+.018*u; bate(F,g['per'],540,900,t,T5['lad']-.25,rot=0,k=z,d=.3,gir=8,sd=2); bate(F,g['nome'],540,1590,t,T5['vin']-.06,T5['cai']-.30,rot=-3,sd=3)
    if solto: x,y,k,r=quadro5(t); poe(F,g['q'],x,y,k,r,alt=2.5); a=sai(T5['vid']-.20,T5['vid']+.16,t); poe(F,g['vid'],x+900*(1-a),y-6,1.04,r,alt=2) if a>0 and t<T5['por'] else None
    return treme(F,t,T5['lad']-.02,1.)
def quadro5(t):
    a=sai(T5['cai']-.30,T5['cai']+.1,t); return 800,1330+1100*(1-a)+5*math.sin(t*3),.92,5+12*(1-a)
def buraco(F,g,cx,cy,rx,ry,k=1.,ym=-240,esc=1.):
    """rasgo no papel do baú, com a Mona Lisa lá dentro"""
    if min(rx,ry)<6: return F
    d=1-np.sqrt(((XX-cx)/rx)**2+((YY-cy)/ry)**2); d=d-g['R']*min(1,ry/120); s=min(rx,ry)*.75; a=np.clip(d*s,0,1)[...,None]; b=np.clip(d*s+17,0,1)[...,None]
    M=np.float32([[esc,0,cx-280*esc],[0,esc,cy+ym*esc]]); i=cv2.warpAffine(g['m'],M,(L,A),flags=1,borderMode=cv2.BORDER_REPLICATE)*(1-.5*np.clip(1-d/.25,0,1))[...,None]; F=F*(1-b)+np.array([.97,.94,.87],'f4')*(b-b*a)+i*a*b; return F
def s5b(t):
    g=g5(); u=t-T5['por']; F=chao(g['bg'],0,-8*u,1.05+.01*u); poe(F,g['card'],540,960,1+.008*u,2); m=ease(T5['pol']-.30,T5['pol']+.35,t); x,y,k=lp(540,420,m),lp(1090,1310,m),lp(1,.776,m); tq=T5['por']+.50; q=(t-T5['por'])/(tq+.35-T5['por']); bq=.03*math.exp(-9*max(0,t-tq-.3))*math.cos(30*(t-tq-.3)) if t>tq+.3 else 0
    if t>T5['pol']:
        a=ease(T5['pol'],T5['pol']+.65,t); b,r=andar(t,2.2); w=1-ss(T5['pol']+.45,T5['pol']+.7,t); ol=ss(T5['ate'],T5['ate']+.3,t)-ss(T5['nada']-.2,T5['nada']+.1,t); poe(F,g['pol'],lp(1500,650,a)-30*ol,800+b*w+26*ol,1,r*w+6*ol,alt=2)
    if 0<q<1: x0,y0,k0,r0=quadro5(t); e=ease(0,.45,q); v=entra(.35,1,q,2); poe(F,g['q'],lp(x0,540,e),lp(y0,650,e)+v*420,lp(k0,.95,e)*(1-.32*v),r0*(1-e),alt=3-2*v)
    poe(F,g['bau'],x,y+10*bq*30*.1,k*(1+bq),40*bq,alt=1.6)
    h=sai(T5['bau']-.28,T5['bau']+.15,t)*(1-entra(T5['pol']-.42,T5['pol']-.14,t,2)); F=buraco(F,g,440,1085,255*h,185*h) if h>.03 else F
    h=sai(T5['nada']+.30,T5['nada']+.46,t); F=buraco(F,g,330,1330,165*h,58*h,ym=-196,esc=1.) if h>.03 else F
    bate(F,g['anos'],540,440,t,T5['dois']-.06,T5['pol']-.30,rot=-3,sd=4); bate(F,g['nada'],690,1640,t,T5['nada']-.05,rot=-4,sd=6); return F
# ---------------------------------------------------------------- 6 Florença, o exame, a volta
T6=dict(ini=T5['fim'],flo=p('f','florença'),of=p('f','ofereceu'),alf=p('f','alfredo'),dir=p('f','diretor'),ex=p('f','confirmou'),ver=p('f','verdadeiro'),dois=p('f','dois'),pol=p('f','polícia'),e=p('f','lisa')-.55,volt=p('f','voltou'),mais=p('f','mais'),nun=p('f','nunca'),fimf=J['f']['e']); T6['tro']=T6['dir']-.42; T6['tr2']=T6['dois']-.42; T6['tr3']=p('f','mona')-.2; T6['pre']=T6['pol']-.30
@guarda(None)
def g6():
    i=ler('florenca.jpg'); H,Q=i.shape[:2]; c=np.clip(quente(tam(area(i,.04*H,.80*H,.34*Q,.80*Q),w=1200),1.1),0,1)
    u=ler('uffizi.jpg'); u=foto(u[int(.09*u.shape[0]):int(.97*u.shape[0])],1.25); u=meiotom(u,4,.12); v=ler('volta.jpg'); h,w=v.shape[:2]; v=foto(v[int(.13*h):int(.99*h),int(.03*w):int(.90*w)],1.15); v=meiotom(v,4,.12)
    return dict(bg=fundo(61,.5,'ab',2),fl=Cam(cartao(c,28,7)),t1=T_('Florença, 1913',122,ang=0,mx=56),ge=T_('Alfredo Geri, antiquário',80,CREME,PRETO,0,mx=44),uf=Cam(cartao(u,26,5)),us=u.shape,po=T_('Giovanni Poggi',110,ang=0,mx=52),gu=T_('Galeria Uffizi',84,CREME,PRETO,0),ve=carimbo('VERDADEIRA',120),b2=fundo(62,.55,'cd',-2),pr=carimbo('PRESO',190),j1=Cam(manchete('j_star.jpg',.02,.36,.02,.56,620,5)),vo=Cam(cartao(v,28,6)),vs=v.shape,lo=T_('Louvre, 1914',120,ang=0,mx=56),b3=fundo(63,.6,'ab',1.5),puck=Cam(tam(cartao(ler('puck.jpg')[130:2560,170:1790],30,4),w=640)),j2=Cam(manchete('j_ken.jpg',.05,.215,.0,.60,940,7)),j3=Cam(manchete('j_world.jpg',.13,.30,.215,.51,700)),qf=Cam(recorte(quente(moldura(900),1.08),13,3)))
def s6a(t):
    g=g6(); u=t-T6['ini']; F=chao(g['bg'],0,-8*u,1.05+.012*u); W(F,g['fl'],540,820,(540,960,1+.022*u,0),k=1010/1200,rot=-1.5,alt=1.6); bate(F,g['t1'],480,330,t,T6['flo']-.08,rot=-3,sd=3); a=sai(T6['of']-.15,T6['of']+.35,t); poe(F,g2()['qr'],690+700*(1-a),1180+5*math.sin(t*2.6),1.1,7+20*(1-a)+1.2*math.sin(t*2),alt=2.4) if a>0 else None
    bate(F,g['ge'],540,1640,t,T6['alf']-.06,rot=-2,sd=5); return F
def s6b(t):
    g=g6(); u=t-T6['tro']; h,w=g['us'][:2]; F=chao(g['b2'],0,-6*u,1.05+.01*u); e=ease(T6['ex']-.1,T6['ex']+1.,t); k=lp(1010/w,1.50,e)*(1+.02*u); fx,fy=lp(.5,.745,e),lp(.5,.42,e); cy=lp(830,860,e); poe(F,g['uf'],540-(fx-.5)*w*k,cy-(fy-.5)*h*k,k,1.2*(1-e),alt=1.6)
    if e<.5: F=risco(F,volta_(540+(.445-.5)*w*k,cy+(.145-.5)*h*k,95,120,2),(t-T6['dir']-.15)/.35,s=1)
    bate(F,g['po'],500,1590,t,T6['dir']-.06,T6['ver']-.34,rot=-3,sd=4); bate(F,g['gu'],640,1735,t,T6['dir']+.45,T6['ver']-.28,rot=2,sd=6); t0=T6['ver']-.02
    if t>t0-.14: q=sai(t0-.14,t0+.03,t,2); poe(F,g['ve'],540,1470,1+1.3*(1-q),-9,1,q,alt=1+4*(1-q))
    return treme(F,t,t0+.03,1.2)
def s6c(t):
    g=g6(); u=t-T6['tr2']; F=chao(g5()['red'],0,0,1.02+.01*u); z=1+.02*u; bate(F,g['j1'],335,420,t,T6['tr2']+.30,rot=-7,sd=2); poe(F,g5()['per'],540,1000,z,0,alt=2); a=sai(T6['dois']+.15,T6['dois']+.6,t); poe(F,g5()['pol'],900+700*(1-a),1380,1.0,-3,alt=2.5) if a>0 else None; t0=T6['pre']
    if t>t0-.14: q=sai(t0-.14,t0+.03,t,2); poe(F,g['pr'],440,1560,1+1.3*(1-q),-8,1,q,alt=1+4*(1-q))
    return treme(F,t,t0+.03,1.3)
def s6d(t):
    g=g6(); u=t-T6['tr3']; h,w=g['vs'][:2]; F=chao(g['b3'],0,-8*u,1.05+.012*u); k=(1250/h)*(1+.03*u); fx=.33; cx=540; poe(F,g['vo'],cx-(fx-.5)*w*k,880,k,0,alt=1.6); bate(F,g['lo'],540,1620,t,T6['volt']-.08,T6['mais']+.2,rot=-3,sd=3)
    for c,x,y,r,d,s in((g['puck'],770,520,7,0.,2),(g['j1'],350,760,-6,.16,4),(g['j2'],540,1560,2,.32,6),(g['j3'],690,1180,-5,.46,7)): bate(F,c,x,y,t,T6['mais']-.10+d,rot=r,d=.24,sd=s)
    t0=T6['nun']-.12; bate(F,g['qf'],540,930,t,t0,rot=-1.5+1.5*ss(t0,t0+2,t),d=.3,tam=1.9,k=1+.03*max(0,t-t0),sd=90) if t>t0 else None; return treme(F,t,t0+.24,1.1)
# ---------------------------------------------------------------- filme
def quadro(t):
    a=T1['fim']
    if t<a: return s1(t)
    if t<B+.12: return s1(t,s2a(t))
    a=T2['mer']
    if t<a: return s2a(t)
    if t<a+.50: q=entra(a,a+.5,t,2); F=perto(s2a(t),q,260,1010,5.); b=ss(.45,1,q); return F*(1-b)+s2b(t)*b if b>0 else F
    if t<T2['vai']-.02: return s2b(t)
    if t<T3['ini']: return s2c(t)
    a=T3['ini']+.42
    if t<a: return folha(s2c(t),s3(t),lp(-130,A+60,entra(T3['ini'],a,t,2)),1,1)
    a=T3['fim']
    if t<a: return s3(t)
    if t<a+.48: return pano(s3(t),s4a(t),(t-a)/.48)
    a=T4['qdo']-.1
    if t<a: return s4a(t)
    if t<a+.48: return pano(s4a(t),s4b(t),(t-a)/.48,'x')
    a=T5['ini']
    if t<a: return s4b(t)
    if t<a+.40: q=entra(a,a+.4,t,1.7); G=s5a(t); F=folha(s4b(t),G,lp(-120,985,q),1,1); return folha(F,G,lp(A+120,935,q),-1,3)
    a=T5['por']
    if t<a: return s5a(t)
    if t<a+.40: return pano(s5a(t,False),s5b(t),(t-a)/.40) if t>a+.06 else s5a(t)
    a=T6['ini']
    if t<a: return s5b(t)
    if t<a+.48: return pano(s5b(t),s6a(t),(t-a)/.48,'x')
    a=T6['tro']
    if t<a: return s6a(t)
    if t<a+.45: return pano(s6a(t),s6b(t),(t-a)/.45)
    a=T6['tr2']
    if t<a: return s6b(t)
    if t<a+.42: return folha(s6b(t),s6c(t),lp(-130,A+60,entra(a,a+.42,t,2)),1,2)
    a=T6['tr3']
    if t<a: return s6c(t)
    if t<a+.48: return pano(s6c(t),s6d(t),(t-a)/.48,'x')
    return s6d(t)
if __name__=='__main__': roda(quadro,dict(T1=T1,T2=T2,T3=T3,T4=T4,T5=T5,T6=T6,B=B,dur=DUR))
