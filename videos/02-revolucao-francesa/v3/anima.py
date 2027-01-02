"""Animação da v3: as colagens aprovadas ganham movimento 2D com um pouco de profundidade.
python3 anima.py folha saida.jpg t1 t2.. | python3 anima.py saida.mp4 quadro_ini quadro_fim | python3 anima.py video v.mp4"""
import base,sys,subprocess,os,json,math
from quadros import *
from functools import lru_cache as guarda
cv2.setNumThreads(1); FPS=30; os.chdir(D)
cl=lambda x,a=0.,b=1.:min(b,max(a,x)); lp=lambda a,b,q:a+(b-a)*q
def ss(a,b,x): q=cl((x-a)/(b-a)); return q*q*(3-2*q)
def ease(a,b,t): q=cl((t-a)/(b-a)); return q*q*q*(q*(q*6-15)+10)
def sai(a,b,t,p=3): return 1-(1-cl((t-a)/(b-a)))**p
def entra(a,b,t,p=3): return cl((t-a)/(b-a))**p
J=json.load(open('timing.json')); DUR=J['dur']
def p(k,w,n=0,fim=False):
    c=[x for x in J[k]['w'] if x[0]==w or (len(w)>3 and x[0].startswith(w))]; return c[n][2 if fim else 1]
YY,XX=np.mgrid[0:A,0:L].astype('f4')
# ---------------------------------------------------------------- camadas
class Cam:
    """camada com alfa, versões menores para longe e sombra própria"""
    def __init__(s,i,som=True,pv=None):
        i=rgba(i).astype('f4').copy(); i[...,:3]*=i[...,3:]; s.h,s.w=i.shape[:2]; s.m=[i]; s.pv=pv or (s.w/2,s.h/2)
        while min(s.m[-1].shape[:2])>60 and len(s.m)<5: s.m.append(cv2.resize(s.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        s.som=som; P=40; s.P=P; s.s=cv2.copyMakeBorder(cv2.resize(i[...,3],(max(1,s.w//4),max(1,s.h//4)),interpolation=cv2.INTER_AREA),P,P,P,P,cv2.BORDER_CONSTANT)
    def M(s,x,y,k,rot,sx,esc=1.,off=0):
        a=math.radians(-rot); c,n=math.cos(a)*k/esc,math.sin(a)*k/esc; R=np.array([[c*sx,-n],[n*sx,c]]); return R,np.array([x,y])-R@np.array([s.pv[0]*esc-off,s.pv[1]*esc-off])
def _roi(R,t,w,h,W_,H_):
    q=np.array([[0,0],[w,0],[0,h],[w,h]])@R.T+t; a=np.floor(q.min(0)).astype(int)-1; b=np.ceil(q.max(0)).astype(int)+2; return max(0,a[0]),max(0,a[1]),min(W_,b[0]),min(H_,b[1])
def poe(F,c,x,y,k=1.,rot=0.,sx=1.,al=1.,alt=1.,luz=1.,som=None):
    if al<=.003 or k<=.004 or abs(sx)<.004: return F
    sm=c.som if som is None else som
    if sm:                                                     # sombra cresce quando o papel está no ar
        R,t=c.M(x+9*alt,y+16*alt,k,rot,sx); R4=R; t4=(np.array([x+9*alt,y+16*alt])-R@np.array(c.pv))/4-R4@np.array([c.P,c.P])
        x0,y0,x1,y1=_roi(R4,t4,c.s.shape[1],c.s.shape[0],L//4,A//4); mg=int(8+6*alt); x0,y0,x1,y1=max(0,x0-mg),max(0,y0-mg),min(L//4,x1+mg),min(A//4,y1+mg)
        if x1-x0>1 and y1-y0>1:
            m=cv2.warpAffine(c.s,np.c_[R4,t4-[x0,y0]].astype('f4'),(x1-x0,y1-y0),flags=1); m=cv2.GaussianBlur(m,(0,0),2.2+2.6*alt); m=cv2.resize(m,((x1-x0)*4,(y1-y0)*4),interpolation=1); q=F[y0*4:y1*4,x0*4:x1*4]; q*=1-(al*.56/(alt**.45))*m[...,None]*np.array([.9,.95,1.],'f4')
    n=0
    while n<len(c.m)-1 and k*2**(n+1)<=1.08: n+=1
    i=c.m[n]; e=i.shape[1]/c.w; ey=i.shape[0]/c.h; a=math.radians(-rot); R=np.array([[math.cos(a)*k*sx/e,-math.sin(a)*k/ey],[math.sin(a)*k*sx/e,math.cos(a)*k/ey]]); t=np.array([x,y])-R@np.array([c.pv[0]*e,c.pv[1]*ey])
    x0,y0,x1,y1=_roi(R,t,i.shape[1],i.shape[0],L,A)
    if x1-x0<1 or y1-y0<1: return F
    g=cv2.warpAffine(i,np.c_[R,t-[x0,y0]].astype('f4'),(x1-x0,y1-y0),flags=1); q=F[y0:y1,x0:x1]; q*=1-g[...,3:]*al; q+=g[...,:3]*al*luz; return F
def bate(F,c,x,y,t,t0,t1=1e9,rot=0.,k=1.,d=.26,dx=0,dy=0,gir=7,tam=1.5,sd=1):
    """papel que cai na mesa: vem grande, encosta, treme um nada; sai voando em t1"""
    if t<t0 or t>t1+.4: return F
    q=sai(t0,t0+d,t,3); o=entra(t1,t1+.38,t,2.2); z=k*(1+(tam-1)*(1-q)-.035*math.sin(cl((t-t0-d*.8)/.16)*math.pi)); j=tremor(t,sd)
    return poe(F,c,x+dx*(1-q)+o*(1300 if x>=540 else -1300),y+dy*(1-q)-o*240,z*(1+.15*o),rot+gir*(1-q)+j[2]*.35+o*20,1,min(1,(t-t0)/.07),1+5*(1-q)+4*o)
def tremor(t,sd=1,f=7): r=np.random.default_rng(int(t*f)*131+sd); return r.uniform(-1,1,3)
def fundo(s,f=.55,cols='ab',ang=0,desce=0):
    base.L,base.A=1440,2560
    try: return Cam(jornal(s,f,cols,ang,desce=desce),False)
    finally: base.L,base.A=L,A
def chao(c,x=0,y=0,k=1.,rot=0.): F=np.zeros((A,L,3),'f4'); return poe(F,c,540+x,960+y,k,rot)
def verm(w,h,s=5,tom=(.64,.14,.11)): return np.clip(np.ones((h,w,3),'f4')*np.array(tom,'f4')*(.85+.30*ruido(h,w,10,s,4))[...,None],0,1)
def mov(F,dx=0.,dy=0.,k=1.,rot=0.): return cv2.warpAffine(F,cv2.getRotationMatrix2D((540,960),rot,k)+np.array([[0,0,dx],[0,0,dy]]),(L,A),flags=1,borderMode=cv2.BORDER_REFLECT)
def pano(a,b,q,eixo='y',sen=1):
    """a câmera corre pela mesa de um recorte ao outro, com borrão de movimento"""
    T=A if eixo=='y' else L; e=ease(0,1,q); d=int(round(e*T)); v=abs(ease(0,1,min(1,q+.03))-ease(0,1,max(0,q-.03)))*T*.34
    if d<=0: return a
    if d>=T: return b
    o=(np.concatenate([a[d:],b[:d]]) if sen>0 else np.concatenate([b[A-d:],a[:A-d]])) if eixo=='y' else (np.concatenate([a[:,d:],b[:,:d]],1) if sen>0 else np.concatenate([b[:,L-d:],a[:,:L-d]],1))
    n=int(v)|1; return cv2.blur(o,(1,n) if eixo=='y' else (n,1)) if n>2 else o
_rs=[np.interp(np.arange(L),np.linspace(0,L,64),np.random.default_rng(s).random(64))*46+np.random.default_rng(s+50).random(L//5+2).repeat(5)[:L]*9 for s in range(4)]
def folha(F,G,y,sen=1,s=0):
    """folha rasgada G cobre F: sen=1 desce de cima até y; sen=-1 sobe de baixo até y"""
    d=(y+_rs[s][None]-YY) if sen>0 else (YY-y+_rs[s][None]); b=np.clip(d,0,1)[...,None]; a=np.clip(d-24-_rs[(s+1)%4][None]*.25,0,1)[...,None]; m=np.clip(1+d/70,0,1)[...,None]**2*(1-b); F=F*(1-.5*m); return F*(1-b)+np.array([.97,.94,.87],'f4')*(b-b*a)+G*a*b
def perto(F,q,x=540,y=960,k=3.):
    """mergulho: aproxima e borra no sentido do movimento"""
    if q<=0: return F
    o=0; z=1+(k-1)*q
    for i in range(4): zz=z*(1+.05*q*i); o=o+cv2.warpAffine(F,np.float32([[zz,0,x-zz*x],[0,zz,y-zz*y]]),(L,A),flags=1)
    return o/4
def impacto(t,t0,f=1.,d=.45):
    if t<t0 or t>t0+d: return 0.,0.,0.
    e=(1-(t-t0)/d)**2*f; return 16*e*math.sin((t-t0)*95),22*e*math.cos((t-t0)*80),.5*e*math.sin((t-t0)*70)
T_=lambda *a,**k:Cam(tira(*a,**k))
TX=lambda *a,**k:Cam(texto(*a,**k),False)
def letreiro(F,c,x,y,t,t0,rot=0.,k=1.,d=.22):
    if t<t0: return F
    q=sai(t0,t0+d,t,3); return poe(F,c,x,y,k*(1+.55*(1-q)+.012*(t-t0)),rot,1,q,som=False)
# ---------------------------------------------------------------- 1 mapa
MX0,MX1,MY0,MY1=40,3420,230,3464; MK=.80
def digitos():
    i=texto('1789',330,VERM,gasto=.25); n,l,s,_=cv2.connectedComponentsWithStats((cv2.GaussianBlur(i[...,3],(0,0),3)>.08).astype('u1')); o=[]; w=i.shape[1]; xs=sorted((s[j,0],j) for j in range(1,n) if s[j,4]>2000); assert len(xs)==4,xs
    for _,j in xs: d=i.copy(); d[...,3]*=l==j; o.append(Cam(d,False))
    return o
@guarda(None)
def g1():
    m=area(ler('mapa.jpg'),MY0,MY1,MX0,MX1); k0=area(ler('franca.png')[...,:1],MY0/2,MY1/2,MX0/2,MX1/2); m=tam(m,w=int((MX1-MX0)*MK)); h,w=m.shape[:2]; k=cv2.GaussianBlur(cv2.resize(k0[...,0] if k0.ndim==3 else k0,(w,h)),(0,0),1.5)
    g=np.clip((m[...,0]-.25)/.66,0,1)**1.25; f=np.array([.16,.12,.09],'f4')+(np.array([.97,.90,.72],'f4')-np.array([.16,.12,.09],'f4'))*g[...,None]; gg=cinza(f)[...,None]*np.array([.95,.93,.88],'f4')
    def fora(v): return meiotom((f*(v+(1-v)*k[...,None])*(.45+.55*k[...,None])+gg*v*1.05*(.55*(1-k[...,None]))).astype('f4'),5,.28)
    o=fora(.56); c,_=cv2.findContours((k0>.5).astype('u1').reshape(k0.shape[:2]),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=len)[:,0].astype('f4')*2; H0=MY1-MY0
    c=c[:,:]; n=len(c); c=np.stack([np.convolve(np.r_[c[-3:,i],c[:,i],c[:3,i]],np.ones(7)/7,'valid') for i in(0,1)],1); ok=c[:,1]<H0-14; i0=int(np.argmax(~ok)) if (~ok).any() else 0; c=np.roll(c,-i0,0); ok=np.roll(ok,-i0)
    pn=pincelada(500,430,4); hh,ww=pn.shape[:2]; yy,xx=np.mgrid[0:hh,0:ww].astype('f4'); b=np.clip((yy/hh-.11)/.11,0,6.99); fx=xx/ww; od=(np.floor(b)+np.where(np.floor(b)%2==0,fx,1-fx))/7
    d=cartao(papel(44,900,620,(.97,.90,.75)),14,8)
    return dict(bg=fundo(11,.62,'ab',-1.2,420),mapa=Cam(cartao(o,46,2)),cont=c[ok],pinc=pn,ordem=od,paris=TX('Paris',150,CREME,gasto=.15),fr=T_('França',150,ang=0,mx=64),data=Cam(d),jul=TX('julho de',92,TINTA),ano=digitos())
T1=dict(pa=p('a','paris'),mil=p('a','mil'),fim=p('a','um')-.50)
def s1(t):
    g=g1(); e=ease(T1['pa']-.75,T1['pa']+.25,t); ab=sai(0,1.1,t); k=math.exp(lp(math.log(.296*(1.10-.10*ab)),math.log(.88),e))*(1+.018*max(0,t-T1['pa'])); rot=lp(1.2,-1.5,e)
    a=math.radians(-rot); mc=np.array([(MX1-MX0)/2,(MY1-MY0)/2]); pr=np.array([1850-MX0,1166-MY0])-mc; R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); p0=np.array([540,900])+R@pr*.296; P=p0*(1-e)+np.array([540,804])*e; C=P-R@pr*k
    F=chao(g['bg'],-30*e,60*e,1.02+.30*e,-1.5*e); poe(F,g['mapa'],C[0],C[1],k/MK,rot,alt=1+1.5*(1-ab))
    n=int(len(g['cont'])*ease(.12,1.25,t))                     # contorno vermelho sendo riscado
    if n>2:
        q=(g['cont'][:n]-mc)@R.T*k+C; m=np.zeros((A,L),'u1'); s=np.where(np.hypot(*np.diff(q,axis=0).T)>60)[0]+1
        for z in np.split(q,s): cv2.polylines(m,[np.int32(z*8)],False,255,int(round(lp(5,7,e))),cv2.LINE_AA,3)
        m=m.astype('f4')/255*.9; F=F*(1-m[...,None])+np.array(VERM,'f4')/255*m[...,None]
    bate(F,g['fr'],540,300-900*e,t,.42,rot=-3,sd=3)
    q=(t-T1['pa']+.02)/.62
    if q>0:
        i=g['pinc'].copy(); i[...,3]*=np.clip((q*1.04-g['ordem'])*14,0,1); z=k/.88; F=poe(F,Cam(i,False),540,804,z,rot*.3); letreiro(F,g['paris'],544,806,t,T1['pa']+.36,0,z)
    if t>T1['mil']-.15:
        b=ss(T1['mil']-.15,T1['mil']+.2,t); s=cv2.resize(cv2.GaussianBlur(cv2.resize(F,(L//4,A//4),interpolation=3),(0,0),1.6*b+.01),(L,A),interpolation=1); F=F*(1-b)+s*.80*b
        t0=T1['mil']-.06; q=sai(t0,t0+.34,t); y=930+1500*(1-q); r=-2.5+10*(1-q); poe(F,g['data'],540,y,1,r,alt=1.6+4*(1-q)); poe(F,g['jul'],532,y-155,1,r); [letreiro(F,n,548,y+45,t,T1['mil']+d,r,1+.012*max(0,t-t0)) for n,d in zip(g['ano'],(.14,.50,1.10,1.62))]
    return F
# ---------------------------------------------------------------- 2 balança
@guarda(None)
def g2():
    i=ler(REC+'balanca.png'); i[...,3]=np.clip(i[...,3]*1.15-.06,0,1); i=quente(tam(caixa(i),w=980),1.12); H,W=i.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype('f4'); u,v=xx/W,yy/H; lado=abs(u-.5)
    pend=(v>.232)&((lado>.115)&(v<.86)|(lado>.145)); tr=(v>.14)&(v<=.245)&(lado>.055)&~pend; hast=~pend&~tr
    def parte(m,pv): j=i.copy(); j[...,3]*=m; return Cam(j,False,pv),Cam(recorte(j,9,2),True,(pv[0]+15,pv[1]+15))
    pv=(W*.5,H*.205); E,D_=(W*.187,H*.205),(W*.813,H*.205); r=np.random.default_rng(8)
    col=[(-62,15),(0,21),(60,17),(-104,8),(-34,17),(30,18),(100,10),(-74,7),(-6,10),(56,8),(92,3),(-40,4),(22,3)]; M=[]
    for j,(dx,n) in enumerate(col):
        y=(-10 if j<3 else 2 if j<7 else 12 if j<11 else 20)
        for q in range(n): M.append((j,q,dx+r.normal(0,3),y-8-q*12,quente(moeda_deitada(88,j*13+q*5),1.15)))
    ordem=sorted(range(len(M)),key=lambda a:(M[a][1]*1.0+M[a][0]*.55+r.uniform(0,1.5))); rank={a:n/len(M) for n,a in enumerate(ordem)}
    pa=caixa(ler(REC+'pao.png')); pa=tam(pa,w=330); mo=quente(ler(V2+'moeda.png'),1.1)
    return dict(bg=fundo(21,.5,'ac',-2),card=Cam(cartao(verm(1010,900,5,(.66,.17,.13)),6,31)),pe=parte(pend&(u<.5),E),pd=parte(pend&(u>.5),D_),tr=parte(tr,pv),ha=parte(hast,pv),H=H,W=W,M=[(m[2],m[3],Cam(m[4],False),rank[a]) for a,m in enumerate(M)],pao=Cam(quente(recorte(pa,7,4),1.12)),ph=pa.shape[0],mo=Cam(recorte(tam(mo,w=150),7,1)),um=T_('um pão',118,ang=0),dia=T_('um dia de trabalho',76,CREME,(.16,.12,.10),0))
T2=dict(pao=p('a','pão'),custa=p('a','custa'),dia=p('a','dia'),trab=p('a','trabalho',fim=True))
def s2(t):
    g=g2(); H,W=g['H'],g['W']; z=1+.030*(t-T1['fim']); F=chao(g['bg'],0,-20*(t-T1['fim']),1.02*(1+.012*(t-T1['fim']))); poe(F,g['card'],540,1010,z,2)
    X,Y=540,1010+20; tp=T2['pao']+.02; cai=T2['custa']-.10; enche=T2['trab']-cai+.1
    peso=sai(tp,tp+.35,t,2)*(1+.35*math.exp(-3.5*max(0,t-tp))*math.cos(11*max(0,t-tp))) if t>tp else 0; qm=cl((t-cai-.25)/enche); an=6.5*(peso-qm*1.03)+.5*math.sin(t*5)*math.exp(-abs(qm-.5)*3)*(0<qm<1)
    a=math.radians(an); cx,cy=X,Y+(.205-.5)*H*z; bx=(.5-.187)*W*z; el=(cx-bx*math.cos(a),cy-bx*math.sin(a)); ed=(cx+bx*math.cos(a),cy+bx*math.sin(a)); bal=.8*math.sin(t*3.1)*(.4+peso*.6)
    for n in(1,0):
        poe(F,g['ha'][n],cx,cy,z); poe(F,g['tr'][n],cx,cy,z,-an); poe(F,g['pe'][n],*el,z,bal); poe(F,g['pd'][n],*ed,z,-bal)
    hp=(.893-.205)*H*z; lx,ly=el[0]+math.sin(math.radians(bal))*hp,el[1]+hp; rx,ry=ed[0]-math.sin(math.radians(bal))*hp,ed[1]+hp
    if t>tp-.3: q=entra(tp-.3,tp,t,2); poe(F,g['pao'],rx,ry-g['ph']/2*z+10-(1-q)*1100,z*(1+.25*(1-q)),8*(1-q),alt=1+4*(1-q))
    for dx,dy,c,o in g['M']:                                   # moedas uma a uma
        t0=cai+o*enche
        if t<t0: continue
        q=cl((t-t0)/.34); u=q*q; poe(F,c,lx+dx*z+(1-u)*(40*math.sin(o*91)),ly+dy*z-(1-u)*(ly+120),z*(1+.5*(1-u)),30*(1-u)*math.sin(o*57),luz=1)
    for j in range(6):
        t0=cai+.1+j*(enche-.3)/6; q=(t-t0)/.55
        if 0<q<1: poe(F,g['mo'],lx+(-90,70,10,-40,100,-10)[j]*(1+.5*(1-q)),-120+(ly-160)*q*q,(1.15-.45*q),q*400+j*60,abs(math.cos(q*7+j))*.8+.2,1 if q<.9 else (1-q)*10,alt=3)
    bate(F,g['um'],735,385,t,tp+.02,rot=3,sd=5); bate(F,g['dia'],540,1590,t,T2['dia']-.05,rot=-2,sd=6); return F
# ---------------------------------------------------------------- 3 moeda vira rei
@guarda(None)
def g3():
    m=ler(V2+'moeda.png'); r=ler(V2+'medalhao.png'); big=quente(tam(m,w=1010),1.06); k=recorte(tam(r,w=1010),16,3)
    bo=big.copy(); bo[...,:3]=np.array([.50,.34,.10]); return dict(bg=fundo(31,.6,'dc',1.5),big=Cam(recorte(big,16,3)),rei=Cam(k),grande=Cam(k),borda=Cam(tam(rgba(bo),w=1036),False),mo=[Cam(recorte(quente(tam(m,w=w)),9,2)) for w in(200,240,170,150)],mini=Cam(recorte(quente(tam(m,w=110),1.1),6,2),False),luis=T_('Luís XVI',140,ang=0,mx=60))
T3=dict(ini=p('a','trabalho',fim=True)+.10,rei=p('a','rei'),queb=p('a','quebrado'),quem=p('a','quem'),povo=p('a','povo'),fim=p('b','em')-.12)
def s3(t,F0=None):
    """F0 = cena da balança, que foge para cima enquanto a câmera acompanha a moeda"""
    g=g3(); t0=T3['ini']; tv=T3['rei']+.12; u=t-t0; F=chao(g['bg'],0,-14*u,1.04+.012*u,.3*u); qb=entra(T3['queb']+.02,T3['queb']+.75,t,2)
    for j,(x,y,a) in enumerate(((170,330,40),(905,1560,-60),(150,1610,100),(930,300,15))):
        poe(F,g['mo'][j],x+10*math.sin(t*1.3+j),y+14*math.sin(t*1.7+j*2)+qb*(1900+300*j),1+.1*qb,a+t*14*(1 if j%2 else -1)+qb*160,alt=1.6)
    if t>T3['quem']-.1:                                        # o dinheiro do povo sobe e some atrás do rei
        for j in range(34):
            r=np.random.default_rng(j); s=T3['quem']-.1+j*.045; q=(t-s)/.75
            if 0<q<1: e=q*q*(3-2*q); x0=r.uniform(40,1040); poe(F,g['mini'],lp(x0,540+r.uniform(-150,150),e),lp(2000,960+r.uniform(-60,200),e),1.25-.35*e,r.uniform(0,360)+q*400,.35+.65*abs(math.cos(q*8+j)),luz=1.05)
    if F0 is not None: F=pano(F0,F,cl(u/.62))
    q=cl((t-t0)/(tv-t0)); e=sai(0,1,q,2.1); ang=e*math.pi*5; x=lp(300,540,ease(0,.8,q)); y=lp(-260,985,sai(0,.55,q,2)) if q<1 else 985; y=lp(y,900,ease(.45,1,q)); k=lp(.16,1.,ease(0,.62,q)); c,s=math.cos(ang),math.sin(ang)
    sol=t-tv; k*=1+.018*max(0,sol); r=lp(40,-1.5,ease(0,1,q))-4*ss(0,.25,t-T3['queb'])*math.exp(-3*max(0,t-T3['queb']))*math.cos(14*max(0,t-T3['queb'])); alt=1+3.2*(1-ease(.6,1.05,q))
    esp=46*k*abs(s)                                            # espessura da moeda
    if esp>2 and q<1:
        for j in range(5,0,-1): poe(F,g['borda'],x+(esp*j/5)*(1 if s*c>0 else -1)*math.cos(math.radians(r)),y,k,r,max(.012,abs(c)),luz=.75+.1*(j%2),som=j==5,alt=alt)
    poe(F,g['rei'] if ang>math.pi*4.5 else g['big'],x,y,k,r,max(.012,abs(c)),alt=alt,luz=1+.22*abs(s)*(q<1)+(.35*math.exp(-abs(c)*9) if q<1 else 0),som=True)
    bate(F,g['luis'],540,1520,t,tv+.34,rot=-3,sd=8); return F
# ---------------------------------------------------------------- 4 demissão
def com_manga(m):
    """manga de papel marrom e dourado, para a mão não acabar no punho"""
    h,w=m.shape[:2]; rc=recorte(m,11,5); H,W=rc.shape[0]+200,rc.shape[1]+700; c=np.array([.30,.17,.09],'f4')*(.75+.5*ruido(H,W,9,9,4))[...,None]; a=np.zeros((H,W),'u1'); P=lambda l:np.int32([(x*w,200+y*h) for x,y in l]); cv2.fillPoly(a,[P([(.93,.03),(.86,.50),(1.02,.66),(3,.98),(3,-.40)])],255,cv2.LINE_AA); g=np.zeros((H,W),'u1'); cv2.fillPoly(g,[P([(1.02,-.05),(1.0,.70),(1.06,.72),(1.08,-.07)])],255,cv2.LINE_AA); g=(g>0)[...,None]*.9; c=c*(1-g)+np.array([.80,.60,.22],'f4')*(.7+.5*ruido(H,W,6,3,2))[...,None]*g
    F=recorte(np.dstack([np.clip(c,0,1).astype('f4'),a.astype('f4')/255]),11,3)[17:17+H,17:17+W].copy(); q=rc[...,3:]; z=F[200:200+rc.shape[0],:rc.shape[1]]; z[...,:3]=z[...,:3]*(1-q)+rc[...,:3]*q; z[...,3:]=np.maximum(z[...,3:],q); return F
TIP=(505,1118)
@guarda(None)
def g4():
    m=gira(mao(),180); m=gira(m,-8); m=tam(caixa(m),w=800); ys,xs=np.where(m[...,3]>.5); j=xs.argmin(); tip=(xs[j]+17,ys[j]+17); d=papel(61,1000,1500,(.96,.89,.74)); cola(d,texto('Versalhes, 11 de julho de 1789',66,fonte=BELLE,gasto=.1),500,170,None); cola(d,texto('Necker',250,gasto=.2),500,400,None)
    de=rgba(np.zeros((1500,1000,3),'f4'),np.zeros((1500,1000),'f4')); x=texto('está demitido',130,VERM,BELLE,gasto=.1); return dict(bg=fundo(41,.5,'bf',-2),dec=Cam(cartao(d,14,6)),dem=x,ass=assinatura(),mao=Cam(com_manga(m),True,(tip[0],tip[1]+200)))
T4=dict(ini=T3['fim'],dem=p('b','demite'),a0=p('b','ministro')+.05,a1=p('b','confiava',fim=True)-.05); TC=T4['a1']+.32
def varre(i,q,suave=.06): h,w=i.shape[:2]; o=i.copy(); o[...,3]*=np.clip((q*(1+suave)-np.arange(w,dtype='f4')/w)/suave,0,1)[None]; return o
def s4(t):
    g=g4(); u=t-T4['ini']; z=1+.012*u+.5*(1-sai(T4['ini'],T4['ini']+.5,t)); F=chao(g['bg'],0,0,1.03*z); R=lambda x,y:(540+(x-540)*z,960+(y-960)*z); rt=-3
    poe(F,g['dec'],*R(520,880),z,-rt*-1,alt=1.5); a=math.radians(3)                         # papel inclinado -3 graus
    def no(x,y): dx,dy=x-500,y-750; c,s=math.cos(-a),math.sin(-a); return R(520+dx*c+dy*s*-1*-1 if 0 else 520+dx*c-dy*s*-1,880+dy*c+dx*s*-1)
    X=no(500,610); q=(t-T4['dem']+.05)/.75
    if q>0: poe(F,Cam(varre(g['dem'],cl(q)),False),*X,z,-3)
    q=cl((t-T4['a0'])/(T4['a1']-T4['a0'])); q=q if q<=0 or q>=1 else lp(q,ease(0,1,q),.35); w=g['ass'].shape[1]; h=g['ass'].shape[0]
    if q>0: poe(F,Cam(varre(g['ass'],q,.03),False),*R(375,1085),z,-5)
    x0,x1=375-w*.44,375+w*.40; hx=lp(x0,x1,q); mexe=0<q<1; hy=1098-(hx-375)*math.tan(math.radians(5))*-1*-1+(math.sin(q*math.pi*11)*(34 if q<.25 else 20) if mexe else 0)-(18 if q<.22 else 0)*mexe
    en=sai(T4['a0']-.55,T4['a0'],t); so=ease(T4['a1'],T4['a1']+.35,t); px=lp(hx+1000,hx,en)+30*so; py=lp(hy+500,hy,en)+14*so; poe(F,g['mao'],*R(px,py),z,3*math.sin(q*math.pi*9)*mexe+8*(1-en),alt=1.6+2.5*(1-en)); return F
# ---------------------------------------------------------------- 5 rachadura e estopim
@guarda(None)
def g5():
    r=np.random.default_rng(5); cx,cy=470,1060; n=15; an=np.sort(np.linspace(0,2*np.pi,n,endpoint=False)+r.uniform(-.16,.16,n)); R=[0,150,390,760,1500]; P=np.array([[(cx+rr*(1+r.uniform(-.16,.16))*np.cos(a+r.uniform(-.07,.07)),cy+rr*(1+r.uniform(-.16,.16))*np.sin(a+r.uniform(-.07,.07))) for a in an] for rr in R]); S=[]
    for k in range(4):
        for i in range(n):
            q=np.array([P[k,i],P[k+1,i],P[k+1,(i+1)%n],P[k,(i+1)%n]]); c=q.mean(0); v=c-(cx,cy); v/=np.linalg.norm(v)+1e-6; S.append((q,c,v,k,(9+9*k)*r.uniform(.6,1.3),r.normal(0,1.5+.7*k),r.normal(0,.07),r.uniform(-1,1,3)))
    b=verm(L,A,5,(.60,.10,.08))*(.86+.28*ruido(A,L,300,7))[...,None]; return dict(S=S,ver=np.clip(b,0,1),bg=fundo(52,.6,'ad',3),eo=TX('É o',170,CREME,gasto=.18),es=TX('estopim',290,(250,240,215),gasto=.22))
T5=dict(e=p('b','é'),es=p('b','estopim'),fim=p('c','no')-.35)
def cacos(F,im,t):
    g=g5(); vai=T5['e']-.40
    for q,c,v,k,ab,ro,lz,al in g['S']:
        ini=TC+.018*k; a=sai(ini,ini+.10,t)*.55+.45*sai(ini+.1,vai,t,1.5); e=max(0,t-vai-.03*k-.04*abs(al[0]))
        d=v*ab*a+v*e*(520-60*k)+np.array([al[1]*160*e,3300*e*e+80*e]); g_=ro*a+al[2]*150*e; z=1+.35*e*abs(al[0])
        M=cv2.getRotationMatrix2D(tuple(map(float,c)),g_,z); M[:,2]+=d; qq=q@M[:,:2].T+M[:,2]; x0,y0=np.maximum(0,np.floor(qq.min(0)-26)).astype(int); x1,y1=np.minimum((L,A),np.ceil(qq.max(0)+34)).astype(int)
        if x1-x0<2 or y1-y0<2: continue
        m=np.zeros((y1-y0,x1-x0),'u1'); cv2.fillPoly(m,[np.int32((qq-[x0,y0])*16)],255,cv2.LINE_AA,4); m=m.astype('f4')/255; N=M.copy(); N[:,2]-=[x0,y0]; i=cv2.warpAffine(im,N.astype('f4'),(x1-x0,y1-y0),flags=1,borderMode=cv2.BORDER_REFLECT); r=F[y0:y1,x0:x1]
        if a>0: s=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,7+20*e],[0,1,12+30*e]]),(x1-x0,y1-y0)),(0,0),8)[...,None]; r*=1-.5*a*s
        r*=1-m[...,None]; r+=i*m[...,None]*(1+lz*a*1.3)
        if a>0: b=np.clip(m-cv2.erode(m,np.ones((5,5))),0,1)[...,None]*.7*a; r*=1-b; r+=np.array([.98,.95,.88],'f4')*b
    return F
def s5(t):
    g=g5(); z=1+.02*max(0,t-T5['e']); q=entra(T5['fim'],T5['fim']+.42,t,2.4); F=g['ver'].copy(); letreiro(F,g['eo'],540,800,t,T5['e']-.04,0,z,.2); letreiro(F,g['es'],540,1010,t,T5['es']-.05,0,z*(1+.0),.2)
    ab=sai(T5['e']-.42,T5['e']+.25,t,2); G=chao(g['bg'],0,0,1.03); y1=lp(lp(-90,330,ab),985,q); y2=lp(lp(A+90,1560,ab),945,q); F=folha(F,G,y1+18*math.sin(t*1.1)*(1-q),1,0); F=folha(F,G,y2-14*math.sin(t*1.3)*(1-q),-1,2)
    return mov(F,*[v for v in impacto(t,T5['es'],1.)[:2]],1.02,impacto(t,T5['es'])[2]) if T5['es']<t<T5['es']+.45 else F
# ---------------------------------------------------------------- 6 Desmoulins
@guarda(None)
def g6():
    d=sepia(tam(ler('desmoulins.jpg'),w=850),1,1.08,(.10,.07,.05),(.97,.89,.74)); pg=[]
    for j,k in enumerate('abdf'): c=coluna(k,420)[:600]; f=papel(90+j,500,690,(.98,.90,.73)); f[40:40+c.shape[0],40:460]*=1-.8*c[...,None]; pg.append(Cam(cartao(f,6,j)))
    return dict(ver=Cam(cartao(verm(900,1290,5),6,13)),doze=T_('12 de julho',118,CREME,(.16,.12,.10),0),foto=Cam(cartao(d,24,17)),nome=T_('Camille Desmoulins',96,ang=0),arm=T_('às armas!',120,CREME,(.60,.10,.08),0),pg=pg)
T6=dict(ini=T5['fim']+.30,cam=p('c','camille'),sobe=p('c','sobe'),ch=p('c','chama'),ar=p('c','armas'),fim=J['c']['e']+.30)
def s6(t):
    g=g6(); G=g5()['bg']; u=max(0,t-T6['ini']); F=chao(G,-10*u,-8*u,1.03+.012*u); z=1+.022*u+.05*ease(T6['sobe']-.1,T6['ch'],t); a=T6['cam']-.35
    bate(F,g['ver'],560,860,t,T6['cam']-.55,rot=5,k=z,gir=-16,d=.34,dx=-300,dy=900); bate(F,g['foto'],530,850,t,a-.02,rot=-2+.5*math.sin(t*.9),k=z*1.0,gir=12,d=.34,dx=200,dy=-500)
    bate(F,g['doze'],540,960-690*ease(T6['cam']-.55,T6['cam']-.1,t),t,p('c','doze')-.25,rot=-2,sd=7)
    bate(F,g['nome'],540,1440,t,T6['cam']+.25,rot=-2,sd=4)
    for j in range(30):                                        # panfletos dele caindo sobre a mesa
        r=np.random.default_rng(j+3); s=T6['sobe']+.1+j*.34 if j<6 else T6['ch']-.25+(j-6)*.07; q=(t-s)/r.uniform(1.0,1.5)
        if 0<q<1: k=r.uniform(.28,.5) if j<16 else r.uniform(.6,1.0); x=(r.uniform(-60,1140) if j>=6 else (60,1010)[j%2]) if j%3 else r.choice([60,1020]); poe(F,g['pg'][j%4],x+70*math.sin(q*5+j),-420+2900*q,k,r.uniform(-40,40)+60*q*(1 if j%2 else -1),.45+.55*abs(math.cos(q*4+j)),alt=5,luz=1.14)
    bate(F,g['arm'],600,1590,t,T6['ar']-.10,rot=2,tam=2.3,sd=9)
    i=impacto(t,T6['ar']-.02,1.1); return mov(F,i[0],i[1],1.02,i[2]) if any(i) else F
# ---------------------------------------------------------------- 7 fuzil e pólvora
@guarda(None)
def g7():
    f=quente(fuzil(),1.2); H,W=f.shape[:2]; M=lambda P:cv2.GaussianBlur(cv2.fillPoly(np.zeros((H,W),'u1'),[np.int32(P)],255).astype('f4')/255,(0,0),.7)
    cao=M([(600,40),(690,40),(690,104),(655,116),(652,127),(668,128),(668,137),(640,142),(624,134),(618,112),(604,80)]); ga=M([(630,221),(645,221),(653,248),(654,268),(640,268),(634,248)]); fr=M([(700,60),(716,70),(740,118),(742,138),(724,138),(716,112)])
    def pc(m,pv,b): i=f.copy(); i[...,3]*=m; return Cam(recorte(i,b,4),b>3,(pv[0]+b+6,pv[1]+b+6))
    lv=f.copy(); lv[...,3]*=(1-cao)*(1-ga)*(1-fr); o=(660,140); b=9
    def outro(s): return Cam(recorte(quente(tam(f,w=1900),.95),6,s))
    h=quente(caixa(ler(REC+'polvorinho.png')),1.05); h=gira(tam(h,w=900),-62); hr=recorte(h,12,4); ys,xs=np.where(hr[...,3]>.5); j=ys.argmax(); cd=papel(23,980,820,(.86,.76,.54)); pv=polvora(620,300,6000)
    return dict(bg=fundo(71,.62,'ce',-2),corpo=Cam(recorte(lv,b,4),True,(o[0]+b+6,o[1]+b+6)),o=o,cao=pc(cao,(660,178),b),gat=pc(ga,(637,220),3),fri=pc(fr,(738,136),b),out=[outro(4),outro(7)],mil=T_('30 mil fuzis',118,ang=0),dia=T_('14 de julho',118,CREME,(.16,.12,.10),0),clq=T_('clique...',150,ang=0,mx=60),horn=Cam(hr,True,(float(xs[j]),float(ys[j]))),hp=(430-hr.shape[1]/2+xs[j],770-hr.shape[0]/2+ys[j]),card=Cam(cartao(cd,8,23)),po=pv,falta=T_('falta a pólvora',124,CREME,(.16,.12,.10),0))
T7=dict(ini=T6['fim'],cat=p('d','catorze'),mul=p('d','multidão'),tr=p('d','trinta'),ff=p('d','fuzis',fim=True),mas=p('d','mas'),fal=p('d','falta'),pol=p('d','pólvora')); T7['ato']=T7['ff']+.10; T7['tiro']=T7['mas']-.92; T7['pan']=T7['mas']-.16
def s7(t):
    g=g7(); u=t-T7['ini']; e=ease(T7['ato'],T7['ato']+.72,t); F=chao(g['bg'],-20*e,-10*u*.5,1.03+.01*u+.16*e,-3*e); t0=T7['mul']-.05
    for j,(x,y,r,s) in enumerate(((610,900,118,T7['tr']-.05),(470,960,72,T7['tr']+.22))):  # mais fuzis caem por cima da mesa
        bate(F,g['out'][j],x,y,t,s,T7['ato']-.05,rot=r,k=1.0,gir=25,dy=-900,d=.3)
    q=sai(t0,t0+.38,t); k=math.exp(lp(math.log(.575),math.log(2.15),e))*(1+.35*(1-q))*(1+.02*max(0,t-T7['ato']-.7)); r=lp(58,10,e)+14*(1-q); a=math.radians(-r); c,s=math.cos(a),math.sin(a)
    P0=np.array([545,930])+np.array([[c,-s],[s,c]])@np.array([660-1670,140-270])*.575 if e<1 else None; ba=np.array([300.,1460.]) if P0 is None else P0; P=ba*(1-e)+np.array([470,800])*e+np.array([700,-1400])*(1-q)
    tt=T7['tiro']; rec=14*math.exp(-16*(t-tt))*math.sin(40*(t-tt)) if t>tt else 0; P=P+np.array([-rec*.3,rec]); R=np.array([[c,-s],[s,c]])*k; loc=lambda x,y:P+R@np.array([x-660,y-140]); al=1+3*e*(1-e)*4*.5+4*(1-q)
    if t>t0:
        ap=18*ss(tt-.16,tt-.02,t)-18*ss(tt+.25,tt+.45,t); arm=-15*ss(tt-.55,tt-.30,t); bt=(37+15*0)*entra(tt-.045,tt+.02,t,2); dc=arm*(1-entra(tt-.045,tt+.02,t,2))*-1*-1-bt
        poe(F,g['gat'],*loc(637,220),k,r+ap,som=False); poe(F,g['corpo'],*P,k,r,alt=al); poe(F,g['fri'],*loc(738,136),k,r-24*entra(tt,tt+.05,t,2)); poe(F,g['cao'],*loc(660,178),k,r+dc*1.0)
    bate(F,g['dia'],540,300,t,T7['cat']-.72,T7['ato']-.08,rot=-2,sd=3); bate(F,g['mil'],600,1600,t,T7['tr']-.04,T7['ato'],rot=-3,sd=2)
    v=t-tt
    if 0<v<.5:                                                 # só faísca
        o=loc(708,84); z=np.zeros((A,L),'u1'); w=np.zeros((A,L),'u1'); rn=np.random.default_rng(4)
        for j in range(30):
            an=np.radians(rn.uniform(-170,-10)+r*-.0); sp=rn.uniform(900,2500); d1=sp*v*(1-v*.9); d0=max(0,d1-rn.uniform(90,230)*(1-v*2)); cai=900*v*v; p0=(int((o[0]+np.cos(an)*d0)*8),int((o[1]+np.sin(an)*d0+cai)*8)); p1=(int((o[0]+np.cos(an)*d1)*8),int((o[1]+np.sin(an)*d1+cai)*8)); cv2.line(z if j%3 else w,p0,p1,255,int(rn.integers(5,12)),cv2.LINE_AA,3)
        f=1-ss(.28,.5,v)
        for m,cor in((z,(.90,.34,.08)),(w,(1.,.76,.24))): m=m.astype('f4')[...,None]/255*f; F*=1-m; F+=m*np.array(cor,'f4')
        if v<.12: d=np.exp(-((XX-o[0])**2+(YY-o[1])**2)/(2*190**2))*(1-v/.12)*.5; F+=d[...,None]*np.array([1,.7,.35],'f4')
    bate(F,g['clq'],540,1480,t,tt+.20,rot=-4,sd=7); return F
def s7c(t):
    g=g7(); u=t-T7['pan']; F=chao(g['bg'],60,-10*u-60,1.12+.012*u,2); z=1+.016*u; poe(F,g['card'],540,960,z,2); hx,hy=g['hp']; t0=T7['fal']-.12; fim=T7['pol']+.72; bal=3*math.sin(max(0,t-t0)*9)*ss(t0-.1,t0+.2,t)*(1-ss(fim-.3,fim+.2,t)); q=sai(T7['pan']+.05,T7['pan']+.45,t)
    gr=.14+.86*sai(t0+.25,fim+.1,t,1.6) if t>t0+.25 else 0
    if gr: pv=g['po']; h,w=pv.shape[:2]; poe(F,Cam(np.pad(cv2.resize(pv,(w,max(8,int(h*gr*.9))),interpolation=cv2.INTER_AREA),((h-max(8,int(h*gr*.9)),0),(0,0),(0,0)))),690,1205,z)
    hq=(hx+(1-q)*-500,hy-(1-q)*1100); rn=np.random.default_rng(2)
    for j in range(260):
        s=t0+j*(fim-t0)/260*1.0+rn.uniform(0,.06); dx,rr=rn.normal(0,7),rn.integers(2,6); d=(t-s)
        if 0<d: y=hy+1300*d*d*.5+160*d; yl=1290-235*gr+abs(dx)*2; 
        if 0<d and y<yl: cv2.circle(F,(int(hx+(690-hx)*min(1,(y-hy)/300)+dx*(1+2*d)),int(y)),int(rr),(.12,.10,.09),-1,cv2.LINE_AA)
    poe(F,g['horn'],*hq,z,bal+20*(1-q),alt=1.6+4*(1-q)); bate(F,g['falta'],540,1580,t,T7['fal']-.04,rot=-3,sd=6); return F
# ---------------------------------------------------------------- 8 Bastilha
@guarda(None)
def g8():
    b=ler('bastilha.jpg'); ox,oy=1400,800; i=b[oy:3500,ox:4400]; i=np.clip((i-.03)*1.10,0,1); ms=[i]; [ms.append(cv2.resize(ms[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)) for _ in range(2)]
    n=(ruido(A+400,L+400,34,5,4)-.5)*26; L8=[TX(s,96,gasto=.12) for s in('Falta a','pólvora.','E ela está','na Bastilha.')]
    return dict(bg=fundo(81,.55,'ae',1.5),bl=fundo(81,.13,'ae',1.5),ms=ms,o=(ox,oy),n=n,nome=T_('Bastilha',170,ang=0,mx=64),L=L8)
def janela(F,g,C,k,r,alt=1.):
    """a pintura vista por uma janela de papel: C ponto da pintura no centro (x0,y0,x1,y1 na tela), k escala"""
    x0,y0,x1,y1=r; n=0
    while n<2 and k*2**(n+1)<=1.08: n+=1
    e=.5**n; cx,cy=(x0+x1)/2,(y0+y1)/2; M=np.float32([[k/e,0,cx-k*(C[0]-g['o'][0])],[0,k/e,cy-k*(C[1]-g['o'][1])]]); i=cv2.warpAffine(g['ms'][n],M,(L,A),flags=1 if k<3 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    sx,sy=int(cl(200+(x0*.0),0,400)),200; N=g['n'][sy:sy+A,sx:sx+L]; d=np.minimum(np.minimum(XX-x0,x1-XX),np.minimum(YY-y0,y1-YY)); a=np.clip(d+26+N*.8-12,0,1)[...,None]; b=np.clip(d,0,1)[...,None]
    s=cv2.resize(a[...,0],(L//4,A//4),interpolation=3); s=cv2.GaussianBlur(cv2.warpAffine(s,np.float32([[1,0,3*alt],[0,1,5*alt]]),(L//4,A//4)),(0,0),5*alt**.5); F*=1-.52*cv2.resize(s,(L,A))[...,None]; F*=1-a; F+=a*(1-b)*np.array([.95,.92,.84],'f4'); F+=a*b*i; return F
T8=dict(ini=p('d','e')-1.02,e=p('d','ela'),na=p('d','na',1),bas=p('d','bastilha'),porta=J['e']['s']-.62,dentro=J['e']['s']+.42)
VAO=np.array([(3082,2446),(3082,2300),(3087,2278),(3098,2264),(3113,2262),(3126,2274),(3133,2300),(3136,2450)],'f4'); CV=VAO[0]*.5+VAO[7]*.5; CV=np.array([3109.,2362.])
def s8(t,G=None):
    """G = cena de dentro, que aparece pelo vão da porta"""
    g=g8(); u=max(0,t-T8['ini']); m=ease(T8['na']-.12,T8['na']+.62,t); q=entra(T8['porta'],T8['dentro'],t,2.2); F=chao(g['bg'],-60*m,-8*u,1.05+.012*u,-1.5*m)
    if m>0: F=F*(1-m)+chao(g['bl'],-60*m,-8*u,1.05+.012*u,-1.5*m)*m
    k=math.exp(lp(lp(math.log(.3922*(1+.02*u)),math.log(.973),m),math.log(20.),q)); R=np.array([40.,447.,1040.,1353.])*(1-m)+np.array([505.,220.,1062.,1640.])*m; C=np.array([2885.,2145.])*(1-m)+np.array([3100.,2230.])*m
    en=sai(T8['ini'],T8['ini']+.36,t); R=R+np.array([0,1,0,1])*(1-en)*-1700
    dq=ss(0,.55,q); alvo=(R[:2]+R[2:])/2+(CV-C)*k/1. if 0 else None; c0=(R[:2]+R[2:])/2; pv=c0+(CV-C)*.973*(1 if m>=1 else 1); cen=np.array([540.,960.]); pos=pv*(1-dq)+cen*dq; C=C if q<=0 else CV; R=R if q<=0 else np.r_[pos,pos]+np.array([-1,-1,1,1])*0+np.r_[(R[:2]-pv),(R[2:]-pv)]*(k/.973)
    if q>0: cx,cy=(R[:2]+R[2:])/2; C=CV+(np.array([cx,cy])-pos)/k
    F=janela(F,g,C,k,R,1+2*(1-en))
    bate(F,g['nome'],540,1500,t,T8['ini']+.30,T8['na']-.12,rot=-3,sd=5)
    if m>.3 and q<1:
        v=1-ss(0,.07,q); ts=(T8['na']+.20,T8['na']+.28,T8['na']+.38,T8['na']+.50)
        for j,(c,s) in enumerate(zip(g['L'],ts)):
            o=sai(s,s+.25,t); poe(F,c,262-60*(1-o)-500*q,742+j*112,1,0,1,o*v)
    if q>0 and G is not None:                                   # atravessa o vão
        P=(VAO-CV)*k+pos; a=np.zeros((A,L),'u1'); cv2.fillPoly(a,[np.int32(np.clip(P,-9000,9000)*8)],255,cv2.LINE_AA,3); a=cv2.GaussianBlur(a.astype('f4')/255,(0,0),max(.6,min(6,k*.4)))[...,None]*ss(1.5,7,k); F=F*(1-a)+G*a
    return F
# ---------------------------------------------------------------- 9 povo, rei, revolução
@guarda(None)
def g9():
    i=ler('portao.jpg'); x0,x1,y0,y1=1125,1522,470,1072; c=area(i,y0,y1,x0,x1); K=1560/(y1-y0); c=tam(c,h=1560); c=np.clip(c+.5*(c-cv2.GaussianBlur(c,(0,0),4)),0,1); c=meiotom(sepia(c,1,1.25,(.10,.07,.05),(.98,.91,.76)),5,.22); h,w=c.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype('f4')
    top=(np.interp(np.arange(w)/K+x0,[1125,1160,1200,1250,1300,1420,1440,1480,1522],[815,790,772,785,785,785,845,860,850])-y0)*K; gen=np.clip((yy-top[None])/40,0,1)*np.clip((h-60-yy)/90,0,1)
    n=lambda s,e:cv2.GaussianBlur(ruido(h,w,e,s,2),(0,0),14)*6.28*2.2
    tb=np.ones((430,330,3),'f4')*np.array([.30,.21,.13],'f4')*(.75+.5*ruido(430,330,8,3,4))[...,None]; tb*=(.55+.45*np.clip(np.abs((np.arange(330)%47)-23.5)/3,0,1))[None,::-1,None]; tb[60:78]=tb[350:368]=np.array([.08,.07,.06])
    v=verm(1000,560,5,(.60,.10,.08)); gl=ler('galeria.jpg'); H,W=gl.shape[:2]; gl=area(gl,60,H-170,W*.5-640,W*.5+740); gl=tam(gl,h=2150); gl=cv2.GaussianBlur(gl,(0,0),1.3); gl=meiotom((sepia(gl,.45,1.0)*.86).astype('f4'),6,.18)
    r=ler(REC+'rei_busto.png'); a=np.clip((r[...,3]-.5)*2.2,0,1); mm=(a>.5).astype('u1'); _,l,s,_=cv2.connectedComponentsWithStats(mm); r[...,3]=a*(l==1+s[1:,4].argmax()); r=tam(caixa(r),w=1260); r=np.clip(r*np.array([1.12,1.10,1.06,1],'f4'),0,1); q=np.ones(r.shape[:2],'u1'); ox,oy=560-r.shape[1]/2,A-r.shape[0]+290; cv2.fillPoly(q,[np.int32([(-400-ox,1560-oy),(60-ox,1640-oy),(122-ox,1702-oy),(20-ox,1990-oy),(-400-ox,1990-oy)])],0); r[...,3]*=q; rc=recorte(r,15,4)
    return dict(bg=fundo(91,.6,'bf',-2),c=c,gen=gen.astype('f4'),n=(n(3,170),n(5,170)),K=K,o=(x0,y0),yy=yy,xx=xx,tab=tb,top=top,gal=Cam(gl,False),rei=Cam(rc),ry=A-r.shape[0]/2+290,per=T_('É uma revolta?',126,ang=0),nao=T_('Não, majestade.',104,CREME,(.16,.12,.10),0),bf=fundo(93,.62,'ad',2),vc=Cam(cartao(v,12,9)),eu=TX('É uma',150,CREME,gasto=.15),rv=TX('revolução',236,(250,240,215),gasto=.2))
T9=dict(ini=T8['porta'],tir=p('e','tiros'),pon=p('e','ponte'),cai=p('e','cai'),povo=p('e','povo'),ent=p('e','entra'),fim=J['f']['s']-.42,pal=J['f']['s']+.30,rei=p('f','rei'),rev=p('f','é'),nao=p('f','não'),maj=p('f','majestade'),e2=p('f','é',1),rvl=p('f','revolução'),fimf=J['f']['e'])
VT=[T9['tir']+2.25,T9['tir']-.05,T9['tir']+.42,T9['tir']+.85,T9['tir']+1.25,T9['tir']+1.75]
ARCO=np.array([(1306,800),(1306,712),(1312,690),(1325,670),(1345,656),(1365,652),(1388,660),(1404,675),(1413,695),(1416,800)],'f4')
def explo(F,x,y,v,s,k=1.):
    """estouro de papel recortado"""
    if not 0<v<.34: return
    r=np.random.default_rng(s); n=11; q=sai(0,.16,v); f=1-ss(.20,.34,v)
    for e,cor in((1.,(.97,.94,.87)),(.88,(.64,.12,.09)),(.56,(.97,.84,.52))):
        r=np.random.default_rng(s); R=[(190 if i%2==0 else 84)*r.uniform(.75,1.2)*k*q*e for i in range(2*n)]; P=[(x+R[i]*math.cos(i*math.pi/n+s),y+R[i]*math.sin(i*math.pi/n+s)) for i in range(2*n)]; m=np.zeros((A,L),'u1'); cv2.fillPoly(m,[np.int32(np.array(P)*8)],255,cv2.LINE_AA,3); m=m.astype('f4')[...,None]/255*f; F*=1-m; F+=m*np.array(cor,'f4')
def s9a(t,G=None):
    g=g9(); u=max(0,t-T9['ini']); s=ss(T9['cai']+.2,T9['povo']+.3,t); q=entra(T9['ent']-.05,T9['pal'],t,2.3); am=(2.2+1.6*s); w1,w2=g['n']; f=3.2+3.2*s; h,w=g['c'].shape[:2]
    dx=am*np.sin(w1+t*f)*g['gen']; dy=(am*1.3*np.sin(w2+t*f*1.3)+46*ss(T9['cai']+.2,T9['pal'],t))*g['gen']; c=cv2.remap(g['c'],(g['xx']+dx).astype('f4'),(g['yy']+dy).astype('f4'),1,borderMode=cv2.BORDER_REPLICATE)
    # ponte levadiça em pé no vão; cai para a frente
    K=g['K']; lc=lambda x,y:((x-g['o'][0])*K,(y-g['o'][1])*K); ca=entra(T9['cai']-.10,T9['cai']+.30,t,2.2)
    if ca<1:
        yb=800; yt=lp(652,800,ca); ex=10*ca; P=np.float32([lc(1304-ex,yt),lc(1419+ex,yt),lc(1419,yb),lc(1304,yb)]); H0=cv2.getPerspectiveTransform(np.float32([(0,0),(330,0),(330,430),(0,430)]),P); i=cv2.warpPerspective(np.dstack([g['tab']*(1+.5*ca),np.ones((430,330),'f4')]),H0,(w,h),flags=1); m=np.zeros((h,w),'u1'); AR=ARCO.copy(); AR[:,0]+=np.where(AR[:,0]>1360,ex,-ex); AR[:,1]=800-(800-AR[:,1])*(800-yt)/148; cv2.fillPoly(m,[np.int32((AR-g['o'])*K*8)],255,cv2.LINE_AA,3); m=m.astype('f4')/255*i[...,3]*(1-np.clip((g['yy']-g['top'][None]-4)/10,0,1)); c=c*(1-m[...,None])+i[...,:3]*m[...,None]
    k0=1+.020*u+.05*s; Cc=np.array([(1361-g['o'][0])*K,(742-g['o'][1])*K]); k=k0*math.exp(math.log(7.5)*q); cen=np.array([540.,985.]); pv=cen+(Cc-np.array([w/2,h/2]))*k0; pos=pv*(1-ss(0,.7,q))+np.array([540,930])*ss(0,.7,q); F=chao(g['bg'],0,0,min(2.4,1.03+.02*u+.9*q)); cam=Cam(cartao(c,24,41),True,(Cc[0]+24,Cc[1]+24)); poe(F,cam,*pos,k,-.8*(1-q),alt=1.5)
    for j,v in enumerate(VT):
        x,y=((170,560),(905,700),(300,1000),(800,470),(140,820),(930,1010))[j]; explo(F,x,y,t-v,j+2,1.25)
        if 0<t-v<.16: F=F*(1+.30*(1-(t-v)/.16))
    d=t-T9['cai']-.28
    if 0<d<.7:                                                 # poeira em papel picado
        for j in range(26): r=np.random.default_rng(j); a=r.uniform(-math.pi,0); v=r.uniform(200,900); x,y=pos[0]+r.uniform(-150,150)+math.cos(a)*v*d,pos[1]+170+math.sin(a)*v*d+900*d*d; cv2.circle(F,(int(x),int(y)),int(r.uniform(4,13)*(1-d/.7)+1),(.80,.72,.55) if j%3 else (.30,.22,.14),-1,cv2.LINE_AA)
    i=np.array(impacto(t,T9['cai']+.28,1.5,.55)); 
    for v in VT: i=i+np.array(impacto(t,v,.45,.3))
    if abs(i).sum()>0: F=mov(F,i[0],i[1],1.025,i[2])
    if q>0 and G is not None:
        P=(ARCO-np.array([1361,742]))*K*k+pos; a=np.zeros((A,L),'u1'); P[[0,-1],1]+=60*K*k*ss(.3,.8,q); cv2.fillPoly(a,[np.int32(np.clip(P,-9000,9000)*8)],255,cv2.LINE_AA,3); a=cv2.GaussianBlur(a.astype('f4')/255,(0,0),1+5*q)[...,None]*ss(.12,.55,q); F=F*(1-a)+G*a
    return F
def s9b(t):
    g=g9(); u=max(0,t-T9['fim']); ten=ss(T9['rev'],T9['nao'],t); F=np.zeros((A,L,3),'f4'); poe(F,g['gal'],540,960-10*u*.3,1.0+.022*u); F*=1-.18*ten; e=sai(T9['fim']+.15,T9['fim']+.85,t); z=1+.030*u
    poe(F,g['rei'],560,g['ry']+(1-e)*900+6*math.sin(t*1.9)+ (z-1)*300,z,.5*math.sin(t*1.2),alt=2.2); bate(F,g['per'],540,420,t,T9['rev']-.08,rot=-3,sd=3); return F
def s9(t):
    g=g9(); q=sai(T9['nao']-.30,T9['nao']+.05,t,2); F=s9b(t) if q<1 else None
    if q>0:
        u=t-T9['nao']; G=chao(g['bf'],0,-10*u,1.04+.014*u)
        if q<1: F=folha(F,G,lp(-120,985,q),1,1); F=folha(F,G,lp(A+120,935,q),-1,3)
        else: F=G
        bate(F,g['nao'],500,640,t,T9['nao']-.02,rot=-3,sd=5); z=1+.016*max(0,t-T9['rvl']); bate(F,g['vc'],540,1020,t,T9['e2']-.10,rot=-2,k=z,tam=1.7,gir=-8,sd=12)
        letreiro(F,g['eu'],535,890,t,T9['e2']-.02,-2,z); letreiro(F,g['rv'],540,1070,t,T9['rvl']-.04,-2,z,.18); i=impacto(t,T9['rvl']+.02,1.6,.6)
        if any(i): F=mov(F,i[0],i[1],1.03,i[2])
    return F
# ---------------------------------------------------------------- filme
def quadro(t):
    if t<T1['fim']: return s1(t)
    if t<T1['fim']+.5: return pano(s1(t),s2(t),(t-T1['fim'])/.5)
    if t<T3['ini']: return s2(t)
    if t<T3['ini']+.62: return s3(t,s2(t))
    a=T3['fim']-.34
    if t<a: return s3(t)
    if t<T3['fim']: return perto(s3(t),entra(a,T3['fim'],t,2),540,800,5.5)
    if t<TC: return s4(t)
    if t<T5['e']+.55: return cacos(s5(t) if t>T5['e']-.42 else g5()['ver']*.62,s4(t),t)
    if t<T6['ini']+.12: return s5(t)
    if t<T6['fim']: return s6(t)
    a=T6['fim']+.42
    if t<a: q=entra(T6['fim'],a,t,2); return folha(s6(t),s7(t),lp(-130,A+60,q),1,1)
    if t<T7['pan']: return s7(t)
    if t<T7['pan']+.45: return pano(s7(t),s7c(t),(t-T7['pan'])/.45,'x')
    a=T8['ini']-.02
    if t<a: return s7c(t)
    if t<a+.45: return pano(s7c(t),s8(t),(t-a)/.45,'y',-1)
    if t<T8['porta']: return s8(t)
    if t<T8['dentro']: return s8(t,s9a(t) if t>T8['porta']+.3 else None)
    if t<T9['ent']-.05: return s9a(t)
    if t<T9['pal']: return s9a(t,s9b(t))
    return s9(t)
_g=np.random.default_rng(77).normal(0,.017,(A+300,L+300,1)).astype('f4'); _v=(1-((XX/L-.5)**2*1.1+(YY/A-.5)**2)*.55)[...,None]
def acaba(t):
    F=quadro(t); r=np.random.default_rng(int(t*15)).integers(0,300,2); return (np.clip((F*(1+_g[r[0]:r[0]+A,r[1]:r[1]+L]))*_v,0,1)*255+.5).astype('u1')
def marcas(): return dict(T1=T1,T2=T2,T3=T3,T4=T4,TC=TC,T5=T5,T6=T6,T7=T7,T8=T8,T9=T9,VT=VT,dur=DUR)
if __name__=='__main__':
    a=sys.argv; json.dump(marcas(),open('marcas.json','w'),indent=0) if len(a)>1 and a[1]=='marcas' else None
    if a[1]=='folha':
        z=[]
        for t in a[3:]: i=cv2.resize(cv2.cvtColor(acaba(float(t)),cv2.COLOR_RGB2BGR),(360,640),interpolation=3); [cv2.putText(i,t,(8,24),0,.7,c,w) for c,w in(((0,0,0),4),((255,)*3,2))]; z.append(i)
        cv2.imwrite(a[2],np.hstack(z))
    elif a[1]=='video':
        from concurrent.futures import ThreadPoolExecutor as E
        N=round(DUR*FPS); n=24; os.makedirs('r',exist_ok=True); c=[(f'r/{i:02d}.mp4',N*i//n,N*(i+1)//n) for i in range(n)]
        with E(4) as e: list(e.map(lambda x:subprocess.run([sys.executable,'anima.py',*map(str,x)],check=True),c))
        open('r/l.txt','w').write(''.join(f"file '{x[0][2:]}'\n" for x in c)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','r/l.txt','-c','copy',a[2]],check=True)
    elif a[1].endswith('.mp4'):
        P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{L}x{A}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','15','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',a[1]],stdin=subprocess.PIPE)
        for i in range(int(a[2]),int(a[3])): P.stdin.write(acaba(i/FPS).tobytes())
        P.stdin.close(); P.wait()
