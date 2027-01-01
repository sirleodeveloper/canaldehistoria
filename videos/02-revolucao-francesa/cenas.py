import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../motor')); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import take as k; from take import *
T=Tempo(); i,f,p=T.i,T.f,T.p; DUR=T.dur; OU=(.62,.86,1.)
gente=lambda a,b:(lambda d,y:ss(a,a+.06,y)*(1-ss(b,b+.1,y)))
lum=lambda im:im.mean(2,keepdims=True)
# ---- cores de cada pintura
def t_pad(im,d): x=np.clip(im*1.75,0,1)**.86; return x*np.array([.90,.98,1.10])
def t_ver(im,d): return np.clip(im*1.06,0,1)*np.array([.88,.98,1.07])
def t_noi(im,d):
    g=np.clip((lum(im)-.10)*1.22,0,1); return g**1.15*(np.array([1.0,.78,.60])*(1-.35*d[...,None])+np.array([0,.05,.10])*d[...,None])
def t_bas(im,d): return np.clip((im-.03)*1.10,0,1)*np.array([.93,.99,1.06])
def t_the(im,d):
    g=np.clip((lum(im)-.20)*1.4,0,1); h,w=d.shape; yy,xx=np.mgrid[0:h,0:w].astype('f4'); fo=np.exp(-(((xx/w-.24)/.34)**2+((yy/h-.62)/.42)**2))[...,None]; frio=np.array([.66,.60,.56]); qu=np.array([.30,.72,1.25]); c=frio*(1-fo)+qu*fo
    ban=np.zeros((h,w),'f4'); cv2.fillPoly(ban,[np.int32([(w*.84,h*.34),(w*.89,h*.36),(w*.885,h*.56),(w*.855,h*.60),(w*.835,h*.45)])],1.); ban=(cv2.GaussianBlur(ban,(0,0),6)*ss(.42,.55,d))[...,None]; c=c*(1-.8*ban)+np.array([.22,.20,1.15])*.8*ban; return g**1.1*c
PAD=Pintura('padeiro',t_pad,lambda d,y:ss(.30,.5,d)*(1-ss(.5,.9,y))*.55,cel=130); VER=Pintura('jardim',t_ver); PRA=Pintura('praca',None,lambda d,y:ss(.16,.24,d)*(1-ss(.72,.95,y)),cel=75); NOI=Pintura('noite',t_noi,gente(.56,.93)); BAS=Pintura('bastilha',t_bas,gente(.68,.88)); THE=Pintura('thevenin',t_the,gente(.52,.9))
def obj(n): a=cv2.imread(f'arte/{n}.png',-1).astype('f4')/255; return a[...,:3],a[...,3]
MO,MOa=obj('moeda'); ME,MEa=obj('medalhao'); CA,CAa=obj('carta'); FU,FUa=obj('fuzil'); FUa=cv2.GaussianBlur(cv2.erode(FUa,np.ones((5,5))),(0,0),.9); MOp=cv2.resize(MO,(128,128),interpolation=3); MOap=cv2.resize(MOa,(128,128),interpolation=3)
TAB=cv2.imread('arte/tabua2.jpg').astype('f4')/255; PED=cv2.imread('arte/pedra2.jpg').astype('f4')/255
# ---- tempos
tM=p('a','dia')-.55                       # a moeda cai
tV=i('a') if 0 else p('a','versalhes')-.45 # moeda cobre a tela: por trás já é Versalhes
tG=p('a','rei')-.25                       # gira e vira o medalhão
tP=p('a','quem')-.2                       # o povo paga
tC=p('b','demite')-.35; tQ=p('b','estopim')-.55   # carta; pega fogo
tN=i('d')-1.0                             # corrida da praça para a noite
tF=p('d','falta')-.35; tB=p('d','ela')-.1 # fuzil; correr pelo cano até a Bastilha
tT=i('e')-.15; tO=p('e','então')-.15; tK=p('e','ponte')+.30  # tiros; ponte aparece; ponte cai
tD=p('e','dentro')-.55; tS=p('e','sete'); tR=i('f')-1.05; tX=p('f','não')-.05; tU=p('f','revolução')
def brilha_metal(im,t,am=.5):             # reflexo que corre pelo metal
    n=im.shape[0]; x=np.linspace(0,1,n,dtype='f4'); u=(x[None]+x[:,None]*.5)/1.5; q=(t*.45)%1.6-.3; return im*(1+am*np.exp(-((u-q)/.07)**2))[...,None]
def moeda(F,x,y,d,ang,t,rot=0,verso='medalhao',al=1.):
    """disco de ouro girando; ang em graus: 0 mostra a moeda, 180 mostra o medalhão"""
    c=math.cos(math.radians(ang)); im,a=(MO,MOa) if c>=0 else ((ME,MEa) if verso=='medalhao' else (MO,MOa)); s=max(abs(c),.02); esp=d*.035*abs(math.sin(math.radians(ang)))
    e=np.ones_like(im)*np.array([.10,.38,.58]); lado=1 if math.sin(math.radians(ang))*c>0 else -1
    if esp>1: cola(F,e,a,afim(1400,1400,x+lado*esp,y,d/1400,rot,sx=s),al=al); cola(F,e*1.15,a,afim(1400,1400,x+lado*esp*.5,y,d/1400,rot,sx=s),al=al)
    lz=.55+.6*abs(c)**.6+.55*math.exp(-((ang%180-28)/13)**2); cola(F,brilha_metal(im,t),a,afim(1400,1400,x,y,d/1400,rot,sx=s),luz=lz,al=al)
def moedinhas(F,t,n,t0,t1,sobe,alvo,sem):
    r=np.random.default_rng(sem)
    for j in range(n):
        a=t0+(t1-t0)*r.random(); u=(t-a)/r.uniform(.9,1.3); x0,d,w,ph=r.uniform(-40,W+40),r.uniform(46,104),r.uniform(5,10),r.uniform(0,6); cur=r.uniform(-200,200)
        if 0<u<1:
            if sobe: q=u*u*(3-2*u); x=lerp(x0,alvo[0]+r.uniform(-60,60),q)+cur*math.sin(u*3.14); y=lerp(H+80,alvo[1]+r.uniform(-60,60),q**.9); d*=1-.65*u**3
            else: x=alvo[0]+(x0-W/2)*.7*u+cur*.3*u; y=alvo[1]+200-260*u+2100*u*u
            cola(F,MOp,MOap,afim(128,128,x,y,d/128,r.uniform(0,360)+u*80,sx=max(.06,abs(math.cos(w*u+ph)))),luz=.75+.5*abs(math.sin(w*u+ph)),mip=False)
# ---- A: o pão
def A(t):
    cx,cy,z,px,py=trilho([(0,(2080,1560,.80,-40,-8)),(tM,(2140,1600,1.02,26,6)),(tV,(2130,1620,1.30,40,10))],t); F,D=PAD.ver(cx,cy,z,t,px*1.6,py,ab=.16,amp=4); F*=(.9+.1*ss(0,.6,t))
    fumaca(F,t,.16,(.55,.72,.85),1.2,14,-10,masc=(1-D)*.9,limiar=.42); fagulhas(F,t*.35,30,3,.10,(.6,.85,1.),60,sz=1.8); return F
# ---- B: Versalhes
def B(t):
    u=t-tV; cx,cy,z,px=trilho([(tV,(3050,861,1.20,-30)),(tP,(3560,881,1.24,10)),(tQ+1.2,(4050,871,1.30,30))],t); F,D=VER.ver(cx,cy,z,t,px,0,ab=.0,amp=0); ceu=ss(1180,0,YY)
    F*=(1-.25*ss(tP-.3,tP+.9,t)); fumaca(F,t,.25,(.80,.90,.96),.55,26,0,masc=ceu,limiar=.5); return F
def povo(F,t):
    """as mãos do povo erguidas embaixo, em contraluz"""
    q=ease(tP-.25,tP+.7,t)*(1-ease(tC-.1,tC+.6,t))
    if q<=0: return
    G,D=PRA.ver(1950+30*math.sin(t*.8),1560,1.02,t*1.5,0,0,amp=10); M=np.float32([[1,0,0],[0,1,560+(1-q)*900]]); G=cv2.warpAffine(G,M,(W,H)); D=cv2.warpAffine(D,M,(W,H)); m=ss(.235,.30,D)[...,None]; F*=1-m; F+=m*G*np.array([.50,.52,.60])
def disco(t):
    """posição do disco: x,y,diâmetro,ângulo"""
    if t<tV: u=(t-tM)/(tV-tM); return W/2+90*(1-u),lerp(-330,1010,sai(0,.62,u,2))-60*math.sin(cl((u-.3)/.4)*3.14)*(u>.3),lerp(300,5400,entra(.18,1,u,3.1)),1080*(1-ease(0,.86,u))
    a=ease(tV,tV+.95,t); g=ease(tG-.1,tG+.95,t); bal=math.sin((t-tG)*1.7)*5*ss(tG+.5,tG+1.4,t); y=lerp(1010,760,a); return W/2+bal*3,y,lerp(5400,860,sai(tV,tV+1.05,t,2.6)),180*g+bal
# ---- C: carta do rei
def carta(F,t):
    a=sai(tC,tC+.75,t,2.4); b=ease(tC+.95,tQ+.15,t); w=math.sin(t*3.1); x=lerp(W/2,W/2,a)+30*w*(1-b); y=lerp(820,1180,a)-210*b+14*math.sin(t*2.3)*(1-b); kk=lerp(.10,.52,a)+.72*b**1.5; P=plano3d(1120,1760,x,y,kk,rx=(1-a)*70+12*math.sin(t*2.6)*(1-b),ry=(1-a)*-60+14*w*(1-b),rz=(1-a)*-40-4*w*(1-b)-90*ease(tC+1.1,tQ+.2,t)*0)
    sombra(F,x+30,y+60,460*kk,760*kk,.45*a*(1-b)); cola(F,CA,CAa,P,luz=1.02)
# ---- D: a praça
def folhas(F,t,t0,n=46):
    r=np.random.default_rng(8)
    for j in range(n):
        a=t0+r.uniform(0,2.4); u=(t-a)/r.uniform(1.6,2.8); x0,y0,s=r.uniform(-60,W+60),r.uniform(-100,300),r.uniform(10,26)*(1.9 if j%9==0 else 1)
        if 0<u<1:
            x=x0+130*math.sin(u*5+j)+90*u; y=y0+u*1500; th=u*9+j; c=np.array([(math.cos(q)*s*(1-.55*abs(math.cos(q))*0),math.sin(q)*s*.42) for q in np.linspace(0,6.28,12)]); R=np.array([[math.cos(th),-math.sin(th)],[math.sin(th)*.8,math.cos(th)*.8]]); g=r.uniform(.5,1.); cv2.fillPoly(F,[np.int32((c@R.T+[x,y])*16)],(float(.16*g),float(.52*g),float(.26*g)),cv2.LINE_AA,4)
def D_(t):
    cx,cy,z,px,py=trilho([(tQ-.3,(1480,1180,.90,-60,-10)),(i('c')+.4,(1450,1230,.98,-10,10)),(p('c','mesa'),(1420,1290,1.22,30,16)),(f('c'),(1440,1260,1.34,50,14)),(tN+1.1,(2500,1330,1.10,-60,0))],t); an=1+1.1*ss(p('c','armas')-.1,p('c','armas')+.5,t)
    F,D=PRA.ver(cx,cy,z,t,px,py,ab=.22,foco=.45,amp=6*an); F=F*np.array([1.0,1.03,1.04])
    l=up(nz(N2,.5,t*4,0)); F*=(1+.55*(ss(.5,.7,l)*ss(.35,.1,D)-.2)[...,None]*np.array([.6,1.,1.2])*.6); folhas(F,t,p('c','chama')-.3); return F
# ---- E: a noite armada, e o amanhecer
TO=[(648,780,230),(905,790,190)]          # tochas na gravura
def E_(t):
    am=ease(i('d')-.1,i('d')+2.2,t); cx,cy,z,px=trilho([(tN,(520,1180,1.08,-60)),(i('d')+.3,(1000,1210,1.12,0)),(tF,(1560,1230,1.20,45)),(tB,(1800,1230,1.24,60)),(tB+1.6,(2100,1230,1.24,70))],t); F,D=NOI.ver(cx,cy,z,t,px,0,ab=.15,foco=.35,amp=9); F=F*(np.array([.72,.66,.60])*(1-am)+np.array([1.22,1.50,1.86])*am)+.05*am*np.array([1.,.8,.7])
    for j,(x,y,h) in enumerate(TO):
        X,Y=tela(cx,cy,z,x,y)
        if -300<X<W+300: F*=1+up(np.exp(-((HX-X)**2+(HY-Y-120)**2)/(2*520**2)))[...,None]*np.array([-.25,.55,1.5])*(1-.6*am)*(.88+.12*math.sin(t*12+j*2)); chama(F,X,Y+40*z,h*1.15*z,t,1.-.25*am,seed=j)
    F*=(1-.5*np.exp(-((YY-420)/170)**2)*ss(tN+1,tN+1.6,t)*(1-ss(tB-.3,tB,t)))[...,None]
    fumaca(F,t,.35,tuple(np.array([.35,.30,.28])*(1-am)+np.array([.55,.72,.92])*am),.8,40,-50,masc=ss(1100,300,YY),limiar=.48); fagulhas(F,t,40,6,.7*(1-.6*am)); return F
def fuzis(F,t,t0=None,tf=None,lz=1.,ba=0):
    """floresta de fuzis levantando na frente da câmera"""
    r=np.random.default_rng(12); t0=p('d','trinta')-.55 if t0 is None else t0; tf=tF if tf is None else tf; h_=FU.shape[0]; w_=FU.shape[1]
    for j in range(11):
        a=t0+j*.085; q=sai(a,a+.75,t,3); s=ease(tf-.15,tf+.75,t); x=60+j*98+r.uniform(-30,30); pr=r.uniform(.24,.40)
        if q>0 and s<1: P=plano3d(w_,h_,x-60*math.sin(t*.9+j)*.2-s*500*pr*4,H+560+ba-q*780*(.8+pr)+12*math.sin(t*3+j*1.7)+s*900,pr*1.25,rz=-90+r.uniform(-13,13)+3*math.sin(t*2+j),px=.35); cola(F,FU,FUa,P,luz=(.55+.9*pr)*lz)
def heroi(F,t):
    """o fuzil sem pólvora; depois a câmera corre pelo cano"""
    a=sai(tF,tF+.8,t,3); b=ease(tB-.35,tT+.05,t); K=.98; x=lerp(2100,330,a)-b*2560*K*.98; y=1010+10*math.sin(t*2)*(1-b)+(1-a)*160-30*b; sombra(F,W/2,y+90,900,130,.38*a); P=plano3d(FU.shape[1],FU.shape[0],x,y,K,rz=-3*(1-b),px=.20,py=.35); cola(F,FU,FUa,P,luz=1.25)
    q=p('d','pólvora')+.30; X,Y=P[:2]@np.array([655,95,1.])/(P[2]@np.array([655,95,1.])); u=t-q
    if 0<u<.5:                            # a pederneira bate, só sai faísca
        r=np.random.default_rng(int(t*30)); k_=math.exp(-u*7); brilho(F,X,Y,70,(.5,.85,1.3),k_*1.2)
        for _ in range(16): an=r.uniform(-2.9,-.2); L=r.uniform(20,150)*min(1,u*9+.3); cv2.line(F,(int(X+math.cos(an)*L*.5),int(Y+math.sin(an)*L*.5)),(int(X+math.cos(an)*L),int(Y+math.sin(an)*L)),(float(.5*k_+.3),float(.9*k_+.3),1.5),2,cv2.LINE_AA)
    return P
# ---- F: Bastilha
CAN=[(1150,1755,1.),(1560,1500,.5),(1290,1450,.45),(514,783,.5),(655,625,.45),(960,1470,.5),(1486,820,.5),(667,215,.6)]   # tiros (x,y na pintura)
TI2=[(tT+1.75,1835,800),(tT+2.3,2110,800),(tT+2.62,2420,1120),(tT+3.0,2580,780),(tT+3.35,3050,1150)]
TIR=[(tT+.05,0),(tT+.42,3),(tT+.75,2),(tT+1.05,5),(tT+1.3,4),(tT+1.62,1),(tT+1.85,7),(tT+2.1,6),(tT+2.45,3)]
def F_(t):
    cx,cy,z,px,py=trilho([(tB-.4,(760,985,1.02,-60,0)),(tT,(980,1030,1.14,-10,4)),(tT+1.3,(1280,1130,1.32,30,8)),(tT+2.4,(1700,1180,1.5,50,8))],t); F,D=BAS.ver(cx,cy,z,t,px,py,ab=.20,foco=.3,amp=8); gu=ss(tT-.1,tT+1,t); F*=(1-.24*gu); F*=1+gu*(np.array([-.14,-.04,.10]))
    fumaca(F,t,.40+.4*gu,(.50,.56,.62),.75,46,-34,masc=ss(1500,700,YY)*(1-.5*ss(.3,.6,D)),limiar=.50-.07*gu); fumaca(F,t,.25+.35*gu,(.60,.66,.72),1.1,90,-20,masc=ss(1000,1500,YY),limiar=.52,seed=3)
    for j,(a,n) in enumerate(TIR): x,y,s=CAN[n]; X,Y=tela(cx,cy,z,x,y); clarao(F,X,Y,t,a,s*z*1.25,seed=j)
    fagulhas(F,t,60,9,.8*gu,sobe=190); return F
def THc(t):
    cx,cy,z,px=trilho([(tT+1.0,(1250,890,1.34,-50)),(tT+2.2,(1640,960,1.34,0)),(tO+.5,(2860,1010,1.36,60))],t); F,D=THE.ver(cx,cy,z,t,px,0,ab=.2,foco=.45,amp=10); F*=1.3; X,Y=tela(cx,cy,z,800,1420)
    for j,(dx,h) in enumerate(((-120,420),(0,640),(130,480),(60,300))): chama(F,X+dx*z,Y+20,h*z,t,.85,seed=j)
    for j,(a,x,y) in enumerate(TI2): x,y=tela(cx,cy,z,x,y); clarao(F,x,y,t,a,.75,seed=j+40)
    brilho(F,X,Y-200,620,(.02,.12,.34),.55+.12*math.sin(t*14)); fumaca(F,t,.5,(.38,.44,.52),.8,60,-80,masc=ss(1300,300,YY),limiar=.48); fagulhas(F,t,90,12,1.,sobe=210); return F
# ---- G: ponte levadiça e cela
PP=cv2.resize(PED,None,fx=.5,fy=.5,interpolation=3); MUR=np.tile(PP,(3,3,1))[:2600,:2600]; MUR=lum(MUR)*np.array([.52,.62,.70])*.85+MUR*.18
_y,_x=np.mgrid[0:2600,0:2600].astype('f4'); _dx=np.abs(_x-1300)/330; ARC=ss(1.02,.985,np.where(_y<1010,np.hypot(_dx,(_y-1010)/330),_dx))*(_y<1760); ANEL=ss(1.28,1.25,np.where(_y<1010,np.hypot(_dx,(_y-1010)/330),_dx))*(_y<1760)*(1-ARC)
ang_=np.arctan2(_y-1010,_x-1300); ped=.78+.30*(np.sin(np.where(_y<1010,ang_*15,_y/17.))>-.93); MUR=MUR*(1-ANEL[...,None])+(np.array([.50,.58,.64])*ped[...,None]*(.55+.6*lum(np.roll(MUR,300,0))))*ANEL[...,None]; MUR*=(1-.55*np.exp(-np.maximum(np.where(_y<1010,np.hypot(_dx,(_y-1010)/330),_dx)-1.25,0)/.25))[...,None]*.55+.55
MURa=(1-ARC).astype('f4'); MLZ=((.22+1.25*np.exp(-((_x-1300)/620)**2-((_y-1420)/760)**2))[...,None]*np.array([.70,.92,1.18])).astype('f4'); MUR*=MLZ; MUR=MUR.astype('f4')
POR=cv2.resize(np.rot90(TAB,0)[:1500,:1320],(760,1150)); POR=POR*1.5*np.array([.85,.95,1.08]); 
for y in(150,560,980): POR[y:y+54]=np.array([.10,.10,.11])+.05*np.random.default_rng(y).random((54,760,1)); [cv2.circle(POR,(x,y+27),11,(.24,.24,.26),-1,cv2.LINE_AA) for x in range(50,760,94)]
POR=POR.astype('f4'); PORa=np.ones(POR.shape[:2],'f4'); _v,_u=np.mgrid[0:1150,0:760].astype('f4'); PLZ=((.30+1.0*np.exp(-((_u-380)/330)**2-((_v-820)/560)**2))[...,None]*np.array([.72,.92,1.15])).astype('f4'); POR*=PLZ
# cela: parede com sete riscos
CEL_=np.tile(PP,(3,3,1))[:2600,:2600].astype('f4'); CEL_=lum(CEL_)*np.array([.62,.60,.58])*.75+CEL_*.12; CEL_=cv2.GaussianBlur(CEL_,(0,0),.8)
RIS=[((1010+j*105,1130+(j%3)*12),(1000+j*105+(j%2)*22,1465-(j%2)*16)) for j in range(4)]+[((955,1420),(1395,1175))]+[((1520,1140),(1508,1470)),((1625,1128),(1640,1458))]
def riscos(t):
    L=np.zeros((1300,1300),'f4')
    for j,(a,b) in enumerate(RIS):
        q=ease(tS-.55+j*.13,tS-.38+j*.13,t)
        if q>0:
            r=np.random.default_rng(j); P=np.array([np.array(a)+(np.array(b)-a)*u+r.normal(0,3.2,2) for u in np.linspace(0,q,14)]); [cv2.line(L,tuple(np.int32(m/2*16)),tuple(np.int32(n/2*16)),1.,int(9-4*abs(u-6)/7),cv2.LINE_AA,4) for u,(m,n) in enumerate(zip(P[:-1],P[1:]))]
    return L
VEL=(1632,1290)                           # o sétimo risco vira a vela
def cela(t):
    cx,cy,z=trilho([(tK+.4,(1300,1250,.62)),(tS-.5,(1310,1290,.88)),(tR-.1,(1370,1290,1.0)),(tR+1.15,(VEL[0],VEL[1],6.))],t); M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]]); F=cv2.warpAffine(CEL_,M,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT); R=np.zeros((H,W),'f4')
    if t>tS-.6: M2=M.copy(); M2[:,:2]*=2; R=ss(.34,.62,cv2.warpAffine(cv2.GaussianBlur(riscos(t),(0,0),1.6),M2,(W,H),flags=2)+.10*(lum(F)[...,0]-.2)); so=cv2.GaussianBlur(np.roll(np.roll(R,int(6*z),1),int(5*z),0),(0,0),max(1,3*z)); F*=(1-.65*np.clip(so-R,0,1))[...,None]; F=F*(1-.75*R[...,None])+R[...,None]*.56*np.array([.72,.80,.86])*(.75+1.2*lum(F))
    fl=.9+.06*math.sin(t*9)+.05*math.sin(t*23); lx,ly=(1420-cx)*z+W/2,(1230-cy)*z+H/2; l=np.exp(-(((XX-lx)/(620*z**.4))**2+((YY-ly)/(560*z**.4))**2)); F*=(.05+1.5*fl*l)[...,None]*np.array([.52,.86,1.25]); ba=((XX-W/2)/z*.96+(YY-H/2)/z*.28+70*math.sin(t*1.1)+cx)/215%1; F*=(1-.62*ss(.20,.08,np.abs(ba-.5))*(1-ease(tR-.3,tR+.3,t)))[...,None]; q=ease(tR-.15,tR+.35,t)
    if q>0: X,Y=(VEL[0]-cx)*z+W/2,(VEL[1]-cy)*z+H/2; chama(F,X,Y+165*z,330*z,t,q,seed=3,larg=.15+.05*math.sin(t*7)*.3)
    return F
def ponte(t,atras):
    """muro com arco; a porta levadiça cai na nossa direção e a câmera entra"""
    z=trilho([(tO-.3,(1.0,)),(tK,(1.10,)),(tK+.55,(1.20,)),(tD+.1,(1.5,)),(tD+.95,(5.2,))],t)[0]; tr=14*math.exp(-max(0,t-tK-.52)*6)*(t>tK+.52); X,Y=W/2+tr*math.sin(t*70),H/2+40+tr*math.cos(t*61); cy=1385-120*ss(tK+.6,tD+.6,t); M=np.float32([[z,0,X-1300*z],[0,z,Y-cy*z]]); F=atras.copy(); fl=.93+.07*math.sin(t*11)+.04*math.sin(t*27); lz=fl; cola(F,MUR,MURa,M,luz=lz,mip=False)
    a=min(1,entra(tK,tK+.52,t,2.3)); reb=5*math.exp(-max(0,t-tK-.52)*5)*abs(math.sin((t-tK-.52)*13))*(t>tK+.52); px_,py_=X,Y+(1762-cy)*z
    if z<4.6: P=plano3d(760,1150,px_,py_,z*.96,rx=86*a-reb,py=1.,f=2600*max(1,z/1.1)); cola(F,POR,PORa,P,luz=1.15+.35*a)
    for s in(-1,1):                       # correntes
        x0,y0=X+s*300*z,Y+(640-cy)*z; an=math.radians(86*a); x1=X+s*300*z*(1+.35*math.sin(an)); y1=py_-1010*z*math.cos(an)+120*math.sin(an)*z
        if a<.12: n=18; [cv2.ellipse(F,(int(lerp(x0,x1,q)),int(lerp(y0,y1,q))),(int(7*z),int(13*z)),0,0,360,(.30,.31,.33),max(2,int(4*z)),cv2.LINE_AA) for q in np.linspace(0,1,n)]
        elif t<tK+1.2: n=9; u=t-tK; [cv2.ellipse(F,(int(x0+s*40*math.sin(u*9)*q),int(y0+q*330*z)),(int(7*z),int(13*z)),s*20*math.sin(u*9),0,360,(.30,.31,.33),max(2,int(4*z)),cv2.LINE_AA) for q in np.linspace(0,1,n)]
    q=ease(tK+.75,tD+.55,t); mult(F,t,q)
    u=t-tK-.5
    if u>0: q=(1-ss(.35,1.5,u)); [baforada(F,W/2+s*(150+560*(1-math.exp(-u*3))),py_+60,(220+420*(1-math.exp(-u*3))),t,.75*q,(.42,.52,.60),seed=5+s) for s in(-1,0,1)]
    return F
def mult(F,t,q,gz=0.):
    if q>=1: return
    G,D=NOI.ver(1500+60*(t-tO if gz==0 else t-tU),1330,1.12+q*.9,t*1.4,0,0,amp=13); M=np.float32([[1,0,0],[0,1,640+q*1300]]); m=cv2.warpAffine(ss(.50,.56,D)*ss(.50,.40,lum(G)[...,0]),M,(W,H)); m=cv2.GaussianBlur(m,(0,0),2.2); m=np.maximum(m,ss(1500+q*1300,1700+q*1300,YY))[...,None]; G=cv2.warpAffine(G,M,(W,H)); F*=1-m; F+=m*(G*np.array([.26,.38,.55])+np.array([.008,.012,.018]))
# ---- H: o rei à noite
RACH=None
def rachas():
    r=np.random.default_rng(21); L=np.zeros((1400,1400),'f4'); O=np.array([1040,330.])
    for j in range(17):
        a=j/17*6.28+r.uniform(-.2,.2); q=O.copy(); n=0
        while np.hypot(*(q-700))<690 and n<26: a+=r.normal(0,.11); s=q+np.array([math.cos(a),math.sin(a)])*r.uniform(26,60); cv2.line(L,tuple(np.int32(q)),tuple(np.int32(s)),(n+1)/26,5 if n<5 else 3,cv2.LINE_AA); q=s; n+=1
    for R_ in(70,165): P=[(1040+math.cos(a)*R_*r.uniform(.8,1.2),330+math.sin(a)*R_*r.uniform(.8,1.2)) for a in np.linspace(0,6.28,11)]; [cv2.line(L,tuple(np.int32(a)),tuple(np.int32(b)),R_/420,3,cv2.LINE_AA) for a,b in zip(P[:-1],P[1:])]
    return L
def H_(t):
    """medalhão iluminado por vela; na palavra revolução ele racha, gira e cai; atrás, Paris em chamas"""
    global RACH
    rv=ss(tX,tU+.3,t); cx,cz=lerp(2420,2800,ease(tX,DUR-1,t)),lerp(1.10,1.24,ease(tX,DUR,t)); G,D=THE.ver(cx,1090,cz,t,lerp(-40,60,ease(tX,DUR,t)),0,ab=.2,foco=.45,amp=11)
    for j,(x,h) in enumerate(((60,520),(330,380),(820,430),(1040,600))): chama(G,x,H-60+30*math.sin(j),h*(.25+.55*rv),t,1.05*rv,seed=j+4)
    G=desfoque(G,lerp(15,0,ease(tU+.25,tU+1.3,t))); G*=(.035+1.05*rv*(.9+.1*math.sin(t*11)))*np.array([.8,.9,1.05]); fumaca(G,t,.5*rv,(.20,.34,.62),.8,50,-90,limiar=.5); fagulhas(G,t,110,31,1.1*rv,sobe=230); F=G
    if t>tU-.2:
        q=sai(tU-.1,tU+.9,t); mult(F,t,1-q if q<1 else 0,.9); fuzis(F,t,tU+.05,DUR+9,.34,-60)
    a=sai(tR+.65,tR+1.7,t,2); d=lerp(1900,930,a); cai=max(0,t-tU-.62); x,y=W/2,lerp(1000,850,a)+1500*cai**2*1.5; g=180+ (540*cai); trem=7*math.exp(-max(0,t-tU)*5)*(t>tU)
    vx,vy=W/2+330,1500+lerp(330,0,a); fl=.9+.07*math.sin(t*10)+.05*math.sin(t*23); ap=1-ease(tU,tU+.5,t)
    brilho(F,vx,vy-150,640,(.02,.11,.28),.8*fl*ap*a)
    if y<H+700:
        im=ME*np.array([.72,.92,1.12]); lx,ly=(vx-x)/d+.5,(vy-120-y)/d+.5; n=np.arange(1400,dtype='f4')/1400; L=np.exp(-((n[None]-lx)**2+(n[:,None]-ly)**2)/.42)[...,None]; im=im*(.13+1.5*fl*L*max(ap,.45)+.35*rv)
        q=ss(tU-.02,tU+.35,t)
        if q>0:
            if RACH is None: RACH=rachas()
            c=((RACH>0)&(RACH<=q*1.02)).astype('f4'); im=im*(1-.92*cv2.GaussianBlur(c,(0,0),1.1))[...,None]+(cv2.GaussianBlur(np.roll(c,3,1),(0,0),1.2)*.55)[...,None]*np.array([.62,.82,1.])
        c_=math.cos(math.radians(g)); im2,al=(im,MEa) if c_<0 else (MO,MOa); cola(F,im2,al,afim(1400,1400,x+trem*math.sin(t*80),y+trem*math.cos(t*67),d/1400,60*cai,sx=max(.03,abs(c_))))
    if ap>0 and a>0:                       # a vela
        yv=vy+(1-ap)*500; cv2.rectangle(F,(int(vx-34),int(yv)),(int(vx+34),H),(.30,.46,.58),-1); w=ss(34,0,np.abs(XX-vx-8))*(YY>yv)*(np.abs(XX-vx)<35); F+=(w*np.exp(-(YY-yv)/260))[...,None]*np.array([.16,.40,.62])*fl; cv2.ellipse(F,(int(vx),int(yv)),(34,9),0,0,360,(.45,.72,.9),-1,cv2.LINE_AA); chama(F,vx,yv+6,210,t,1.05*ap,seed=3,larg=.15)
    return F
# ---- o take
def quadro(t):
    c=p('c','camíle' if 0 else 'cami') if 0 else i('c')
    if t<tV: F=A(t)
    elif t<tQ+2.1: F=B(t)
    else: F=None
    if F is not None:
        if t<tM: pass
        else:
            x,y,d,g=disco(t)
            brilho(F,x,y,640,(.05,.22,.34),.45*float(ss(tP-.1,tP+.5,t)*(1-ss(tC+.5,tC+1.2,t))))
            if t>tV: povo(F,t); moedinhas(F,t,34,p('a','reino')-.3,p('a','quebrado')+.5,False,(x,y),5)
            if t>tG+.5: cv2.line(F,(int(x),-20),(int(x),int(y-d*.49)),(.16,.42,.62),7,cv2.LINE_AA)
            if t<tV: sombra(F,x,y+d*.45,d*.4,d*.12,.3)
            if t>tV: moedinhas(F,t,46,tP,p('a','povo')+.3,True,(x,y),9)
            moeda(F,x,y,d,g,t,rot=(1-ease(tM,tV,t))*40,verso='medalhao' if t>tV else 'moeda'); 
        if t>tC: 
            carta(F,t)
            if t>tQ: q=ss(tQ,tQ+2.1,t); F=queimar(F,D_(t),q*1.03,320,1330,t,R=1500)
    if F is None and t<tN+1.1: F=D_(t)
    if tN<t<tT+.5:
        q=ease(tN+.05,tN+1.05,t)
        if t<tB+.9 or F is None:
            G=E_(t)
            if q<1:                       # mesma corrida: a praça sai pela esquerda e a noite entra atrás de um tronco
                v=(ease(tN,tN+1.1,t+.02)-ease(tN,tN+1.1,t-.02))*W*1.15; F0=borrao(F,v*.9,0); G0=borrao(G,v*.9,0); x=int(round(lerp(W+260,-260,q))); m=ss(-130,130,XX-x+26*np.sin(YY/190.))[...,None]; F=F0*(1-m)+G0*m; tr=np.exp(-((XX-x+26*np.sin(YY/190.))/170)**4)[...,None]; F*=1-tr*.96; F+=tr*np.array([.020,.026,.030])
            else: F=G
        fuzis(F,t)
        if t>tF:
            b=ease(tB-.35,tT-.05,t); r=ss(tF,tF+.6,t)*13
            if b>0: m=float(ss(tB-.05,tB+.85,t)); G=F_(t); F=desfoque(F,r+8*b)*(1-m)+desfoque(G,16*(1-float(ss(.5,1,b))))*m if t<tB+.9 else desfoque(G,16*(1-float(ss(.5,1,b))))
            else: F=desfoque(F,r)
            heroi(F,t)
            if t>tT-.02: pass
    if t>=tT+.5 and t<tO+1.1: F=F_(t) if t<tT+2.2 else None
    if tT-.05<t<tT+1.5: clarao(F,640,960,t,tT-.02,2.3,seed=77)
    if tT+1.25<t<tO+1.0:                  # o fumo de um canhão cobre e abre já no meio da luta
        G=THc(t); q=ease(tT+1.25,tT+2.15,t); n=up(nz(N1,.8,t*40,t*60)); m=ss(0,1,(q*1.5-n)/.5)[...,None]; F=G if F is None else F*(1-m)+G*m; w=(4*m*(1-m))*.9; F=F*(1-w)+w*np.array([.50,.56,.62])*(.6+.8*up(nz(N2,1.,-t*30,t*70)))[...,None]
    if t>tO-.3:
        if t<tD+1.05:
            at=cela(t); G=ponte(t,at); q=ease(tO-.3,tO+.6,t)
            if q<1 and F is not None: n=up(nz(N1,.8,300+t*30,t*80)); m=ss(0,1,(q*1.5-n)/.5)[...,None]; F=F*(1-m)+G*m; w=(4*m*(1-m))*.95; F=F*(1-w)+w*np.array([.42,.48,.54])*(.6+.8*up(nz(N2,1.,-t*30,t*70)))[...,None]
            else: F=G
            fagulhas(F,t,40,15,.6*(1-ss(tK+.5,tD+.5,t)))
        elif t<tR+1.1: F=cela(t)
        if t>tR+.55:
            q=ease(tR+.6,tR+1.1,t); G=H_(t); F=G if q>=1 else F*(1-q)+G*q
            z=math.exp(-((t-tR-.85)/.22)**2); F+=z*np.array([.25,.75,1.15])*.75*np.exp(-((XX-W/2)/700)**2-((YY-H/2)/1000)**2)[...,None]
    # ---- letreiros: poucos e grandes
    texto(F,'Paris',W/2,270,120,t,i('a')+.02,tM-.05,f='belle'); texto(F,'1789',W/2,510,290,t,p('a','mil'),tM+.1)
    texto(F,'Versalhes',W/2,1420,170,t,p('a','versalhes')+.15,p('a','reino')-.1); texto(F,'falido',W/2,1420,170,t,p('a','quebrado')-.05,tP-.2)
    texto(F,'12 de julho',W/2,330,104,t,i('c')+.1,p('c','sobe')+.2,f='belle'); texto(F,'Camille Desmoulins',W/2,480,112,t,p('c','sobe')-1.0 if 0 else i('c')+1.15,p('c','chama')-.1); texto(F,'Às armas!',W/2,430,230,t,p('c','armas')-.25,tN+.1,cor=(.55,.80,1.))
    texto(F,'14 de julho',W/2,330,150,t,p('d','catorze')-.35,p('d','trinta')-.7); texto(F,'30.000 fuzis',W/2,420,190,t,p('d','trinta')-.1,tF-.05); texto(F,'e nenhuma pólvora',W/2,560,122,t,p('d','pólvora')-.2,tB-.1,f='belle'); texto(F,'Bastilha',W/2,420,250,t,p('d','bastilha')-.05,tT-.05)
    texto(F,'7 presos',W/2,470,220,t,tS-.05,tR+.3); texto(F,'— É uma revolta?',W/2,1560 if 0 else 210,128,t,p('f','revolta')-.45,tX-.1); texto(F,'— Não, majestade.',W/2,210,128,t,tX,tU-.35); texto(F,'Revolução',W/2,420,240,t,tU-.05,cor=(.70,.90,1.),brilha=.6)
    return F*(1-ss(DUR-.5,DUR-.03,t))
if __name__=='__main__': rodar(quadro,DUR)
