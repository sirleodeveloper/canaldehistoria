"""O estopim da Revolução Francesa, versão 2: pinturas em profundidade + 3D do Blender + fumaça simulada, num take só.
python v2/cenas.py folha saida.jpg t1 t2... | video saida.mp4   (rodar dentro da pasta do vídeo)"""
import sys,os; A_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,A_+'/../../../motor'); os.chdir(A_+'/..')
from take import *
T=Tempo(); DUR=T.dur; M=json.load(open('v2/marcas.json')); K=json.load(open('v2/tempos.json')); C3=os.environ.get('C3','v2/r3d/'); i,f,p=T.i,T.f,T.p
lum=lambda im:im.mean(2,keepdims=True); gente=lambda a,b:(lambda d,y:ss(a,a+.06,y)*(1-ss(b,b+.1,y)))
# ---- cor de cada pintura
def t_pad(im,d): x=np.clip(im*1.9,0,1)**.92; return x*np.array([.80,.94,1.14])
def t_ver(im,d): return np.clip((im-.02)*1.10,0,1)*np.array([.84,.98,1.10])
def t_noi(im,d): g=np.clip((lum(im)-.12)*1.25,0,1); return g**1.25*(np.array([.62,.66,.74])*(1-.35*d[...,None])+np.array([0,.05,.10])*d[...,None])
def t_the(im,d):
    g=np.clip((lum(im)-.22)*1.45,0,1); h,w=d.shape; yy,xx=np.mgrid[0:h,0:w].astype('f4'); fo=np.exp(-(((xx/w-.24)/.34)**2+((yy/h-.62)/.42)**2))[...,None]; c=np.array([.52,.52,.56])*(1-fo)+np.array([.26,.64,1.15])*fo
    ban=np.zeros((h,w),'f4'); cv2.fillPoly(ban,[np.int32([(w*.84,h*.34),(w*.89,h*.36),(w*.885,h*.56),(w*.855,h*.60),(w*.835,h*.45)])],1.); ban=(cv2.GaussianBlur(ban,(0,0),6)*ss(.42,.55,d))[...,None]; c=c*(1-.85*ban)+np.array([.20,.18,1.25])*.85*ban; return g**1.25*c
PAD=Pintura('padeiro',t_pad,lambda d,y:ss(.30,.5,d)*(1-ss(.5,.9,y))*.55,cel=130); VER=Pintura('jardim',t_ver); PRA=Pintura('praca',None,lambda d,y:ss(.16,.24,d)*(1-ss(.72,.95,y)),cel=75); NOI=Pintura('noite',t_noi,gente(.56,.93)); THE=Pintura('thevenin',t_the,gente(.52,.9))
_f=cv2.imread('arte/fuzil.png',-1).astype('f4')/255; FU,FUa=_f[...,:3],cv2.GaussianBlur(cv2.erode(_f[...,3],np.ones((5,5))),(0,0),.9)
S3={n:Seq(C3+n) for n in K}; FM={n:Fum(A_+'/../../../motor/fumaca/'+n) for n in('canhao','poeira','explosao','fogo','nuvem')}; PT={n:json.load(open(f'{C3}{n}/pontos.json')) if os.path.exists(f'{C3}{n}/pontos.json') else {} for n in K}
def q3(n,t): return max(0,min(K[n]['n']*30,(t-K[n]['t0'])*30))
def ponto(n,t,k):
    """ponto do mundo 3D na tela, com a escala (1 = a 5 m)"""
    P=PT[n]; a=q3(n,t); j=int(a); g=lambda m:np.array(P[str(min(m,len(P)-1))][k]); v=g(j)*(1-a+j)+g(j+1)*(a-j); return v[0]*W,v[1]*H,5/max(.3,v[2])
LZ=(.62,.80,1.05); LE=(.34,.45,.60); AE=(.27,.25,.25); AZ=(.55,.50,.46)       # fumaça: luz quente, sombra fria
def raio(F,x0,lg,inc,t,amt,cor):           # feixe de luz com poeira dentro
    u=(HX-x0-(HY)*inc)/lg; n=nz(N1,.9,t*9,-t*14); F+=up(np.exp(-u*u)*(.45+1.1*ss(.35,.75,n))*np.clip(1.15-HY/H*.75,0,1))[...,None]*np.array(cor,'f4')*amt
def tremor(t,ts,a=16,d=6.):
    k=sum(a*math.exp(-(t-s)*d) for s in ts if t>=s); return k*math.sin(t*83),k*math.cos(t*71)
def treme(F,dx,dy):
    if abs(dx)+abs(dy)<.6: return F
    return cv2.warpAffine(F,np.float32([[1.03,0,dx-W*.015],[0,1.03,dy-H*.015]]),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
def fumo(F,G,t,t0,d,luz=LZ,sem=0,cor=(.50,.55,.60)):
    """a fumaça simulada cobre a tela e abre na cena seguinte. F=None antes/depois quando não precisa"""
    u=(t-t0)/d; n=up(nz(N1,.8,300+t*40+sem*97,t*90)); m=ss(0,1,(ease(.28,.80,u)*1.5-n)/.5)[...,None]; R=F*(1-m)+G*m; cob=ss(.0,.40,u)*(1-ss(.60,1.,u)); w=(4*m*(1-m)*.9); w=np.maximum(w,cob*.9); R=R*(1-w)+w*np.array(cor)*(.55+.85*up(nz(N2,1.,-t*40,t*80)))[...,None]
    FM['nuvem'].cola(R,(t-t0)*1.25+.12,W/2,H+600,W*1.75,tuple(.8*k for k in luz),AZ,0.5,1.3*(1-ss(.62,1.05,u)),some=.3); FM['nuvem'].cola(R,(t-t0)*1.1,W*.3,H+900,W*2.1,tuple(.7*k for k in luz),AZ,0.3,(1-ss(.6,1.,u)),espelho=True,some=.3); R+=(1-R).clip(0)*np.array([.17,.16,.16],'f4')*cob; return R
# ---- 1. o pão
CO=dict(cor=(.74,.90,1.))
def A(t):
    a=M['moeda']; v=M['versalhes']; cx,cy,z,px,py=trilho([(-.3,(1960,1560,2.10,-90,-20)),(1.25,(1900,1420,1.06,-30,-6)),(a+.3,(1930,1440,.98,18,4)),(v+.3,(1960,1470,1.22,60,12))],t); G,D=PAD.ver(cx,cy,z,t,px*1.5,py*1.5,ab=.20,amp=4); F=G*(.96+.04*math.sin(t*2)); F*=(.55+.55*np.exp(-((XX-560)/620)**2-((YY-1000)/820)**2))[...,None]*np.array([.92,.98,1.05])
    reluz(F,D,1000,250,(.55,.85,1.15),.55,1100); raio(F,150+30*math.sin(t*.5),150,.38,t,.20,(.50,.78,1.)); raio(F,560,90,.38,t*1.2,.13,(.50,.78,1.)); fumaca(F,t,.20,(.50,.66,.80),1.1,18,-12,masc=(1-D)*.9,limiar=.42); fagulhas(F,t*.35,46,3,.20,(.55,.82,1.),60,sz=2.2)
    letra(F,'1789',735,330,310,t,p('a','mil')-.10,a+.35,tras=ss(.20,.30,D),**CO,passo=.09,d=.6,escuro=.25); letra(F,'PARIS',W/2,1640,92,t,.35,p('a','mil')+.9,**CO,esp=1.25)
    return F
# ---- 2. Versalhes, que quebra
def chafariz(F,x,y,h,t,sem):
    r=np.random.default_rng(sem); L=np.zeros((H//2,W//2),'f4')
    for j in range(90):
        u=(t*1.1+r.random())%1; vx=r.normal(0,.11); X=x+vx*h*u*2.2; Y=y-h*(4*u*(1-u)*(.82+.2*r.random())); cv2.line(L,(int(X*4),int(Y*4)),(int((X+vx*9)*4),int((Y+(u-.5)*h*.22)*4)),float(.5*(1-.4*u)),max(1,int(h/150)),cv2.LINE_AA,3)
    F+=up(L+cv2.GaussianBlur(L,(0,0),3))[...,None]*np.array([1.,.95,.85])*.75
def B(t):
    v=M['versalhes']; cx,cy,z=trilho([(v-.1,(3500,905,2.35)),(v+1.2,(3500,860,1.34)),(M['quebra']+1.3,(3540,850,1.16))],t); F,D=VER.ver(cx,cy,z,t,0,0,ab=0,amp=0)
    for j,(x,h) in enumerate(((3182,150),(3783,150),(3490,110))): X,Y=tela(cx,cy,z,x,1000 if j<2 else 900); chafariz(F,X,Y,h*z*1.35,t,j)
    l=ss(1180,0,YY); F*=(1+.25*l)[...,None]*np.array([.92,1.,1.06]); fumaca(F,t,.35,(.86,.95,1.02),.5,40,0,masc=l,limiar=.5); raio(F,820,210,-.34,t,.20,(.55,.82,1.)); cai=float(ss(M['quebra']-1.0,M['quebra'],t)); F*=(1-.30*cai); F[:]=F*(1-.35*cai)+lum(F)*.35*cai
    letra(F,'Versalhes',W/2,1500,230,t,p('a','versalhes')+.05,M['quebra']+2,cor=(.55,.84,1.),d=.55,escuro=.3); F+=(.55*math.exp(-max(0,t-v)*5))*np.array([.35,.75,1.1]); S3['moeda'].cola(F,q3('moeda',t)); return F
CQ=Cacos(70,560,830,4)
TO=[(648,780,230),(905,790,190)]
def povo(t):
    a=M['quebra']; cx,cy,z,px=trilho([(a,(980,1290,1.02,-40)),(M['povo'],(1080,1260,1.16,-6)),(M['fogo']+1.6,(1180,1230,1.42,40))],t); F,D=NOI.ver(cx,cy,z,t,px*1.4,0,ab=.2,foco=.35,amp=10); F*=.62
    for j,(x,y,h) in enumerate(TO):
        X,Y=tela(cx,cy,z,x,y); fl=.9+.10*math.sin(t*13+j*2)+.06*math.sin(t*31+j); reluz(F,D,X,Y-80,(.30,.80,1.5),1.15*fl,620); FM['fogo'].cola(F,t+j*.7,X,Y+40*z,h*z*1.25,fogo=1.15,laco=True,espelho=j==1,den=.6); brilho(F,X,Y-90*z,330,(.03,.18,.46),.30*fl)
    fumaca(F,t,.45,(.20,.24,.32),.8,40,-50,masc=ss(1200,200,YY),limiar=.48); fagulhas(F,t,80,6,.9,sobe=190); return F
def B2(t):
    """o reino racha, cai em pedaços, e embaixo está o povo; as moedas sobem dele"""
    q=M['quebra']
    if t<q-.30: return B(t)
    if t<q: I=B(t); CQ.trinca(I,(t-q+.30)/.30); return treme(I,*tremor(t,[q-.28,q-.14],9,7.))
    F=povo(t); u=t-q
    a=M['povo']
    if t>a-.15: n=S3['chuva']; e=(K['chuva']['n']-(t-K['chuva']['t0']))*30;
    if t>a-.15 and 2<e<55 and n.N: n.cola(F,e,.72,al=float(ss(2,10,e)*ss(a-.15,a+.15,t)))
    letra(F,'o povo',W/2,1560,270,t,p('a','povo')-.15,M['carta']+.15,cor=(.50,.80,1.),brilha=.7)
    if u<1.9: I=B(q); CQ.trinca(I,1.); CQ.voa(F,I,u); F=treme(F,*tremor(t,[q],22,5.)); F+=.5*math.exp(-u*14)
    return F
# ---- 3. a carta que pega fogo
def praca(t):
    a=M['praca']; z_=M['armas']; cx,cy,z,px,py=trilho([(a-1.,(1440,1330,2.10,-70,-16)),(a+.9,(1450,1270,1.14,-30,0)),(z_-.5,(1420,1300,1.22,16,12)),(z_+.3,(1410,1290,1.52,40,18)),(M['desce']+1.,(1440,1240,1.60,64,20))],t); g=float(ss(z_-.05,z_+.3,t)); F,D=PRA.ver(cx,cy,z,t,px*1.9,py*1.6,ab=.26,foco=.45,amp=6*(1+1.2*g)); F=(F**1.22)*np.array([.86,1.04,1.16])*1.05; X,Y=tela(cx,cy,z,1410,1180)
    F*=(.50+.72*np.exp(-((XX-X)/560)**2-((YY-Y-120)/760)**2))[...,None]; l=up(nz(N2,.5,t*6,0)); F*=1+(ss(.48,.7,l)*ss(.36,.1,D))[...,None]*np.array([.25,.45,.55])*.7; reluz(F,D,150,200,(.5,.8,1.05),.45,1200); raio(F,80,170,.45,t,.22,(.45,.85,1.)); raio(F,620,110,.45,t*1.1,.14,(.45,.85,1.))
    letra(F,'Camille',W/2,345,170,t,p('c','cam')-.05,z_-.15,tras=ss(.22,.28,D)*(YY>520),**CO); letra(F,'Desmoulins',W/2,510,170,t,p('c','cam')+.20,z_-.15,tras=ss(.22,.28,D)*(YY>520),**CO)
    letra(F,'12 DE JULHO',W/2,185,100,t,i('c')+.05,z_-.3,cor=(.84,.98,1.06),esp=1.15,escuro=.75,brilha=.3)
    letra(F,'Às armas!',W/2,470,238,t,z_-.12,M['desce']+.55,cor=(.22,.52,1.15),tras=ss(.20,.27,D),passo=.02,d=.3,brilha=.9,escuro=.55)
    papeis(F,t,p('c','sobe')-.2,z_); fagulhas(F,t*.5,40,3,.22,(.5,.9,1.),70,sz=2.4); return treme(F,*tremor(t,[z_],15,5.))
def papeis(F,t,t0,z_):
    """panfletos voando entre a câmera e a multidão"""
    r=np.random.default_rng(8)
    for j in range(34):
        a=t0+r.uniform(0,3.4); u=(t-a)/r.uniform(1.4,2.4); x0,y0=r.uniform(-200,W+200),r.uniform(-250,500); pr=r.choice([.10,.16,.26,.62],p=[.35,.35,.22,.08]); w=r.uniform(3,7,3); ph=r.uniform(0,6,3)
        if 0<u<1:
            c=np.ones((90,64,3),'f4')*np.array([.60,.76,.86]); c[14:80:7,8:56]*=.62; c[6:10,14:50]*=.4; x=x0+180*math.sin(u*4+j)+260*u; y=y0+u*(1500+600*pr)-240*math.sin(u*3); ry,rx,rz=[60*math.sin(w[q]*u+ph[q]) for q in range(3)]; lz=.55+.55*abs(math.cos(math.radians(rx+20))*math.cos(math.radians(ry))); k=pr*3.1; P=plano3d(64,90,x,y,k,rx,ry,rz*1.6,f=900); g=.0 if pr<.5 else 5
            if g: c=cv2.GaussianBlur(np.pad(c,((12,12),(12,12),(0,0)),mode='edge'),(0,0),4); m=np.zeros((114,88),'f4'); m[12:-12,12:-12]=1; m=cv2.GaussianBlur(m,(0,0),5); P=P@np.array([[1,0,-12],[0,1,-12],[0,0,1.]]); cola(F,c,m,P,luz=lz*.8,mip=False)
            else: cola(F,c,np.ones((90,64),'f4'),P,luz=lz,mip=False)
def carta(t):
    F=B2(t) if t<M['carta']+.3 or t<M['quebra']+1.9 else povo(t); n=q3('carta',t); k=ss(M['carta'],M['carta']+.9,t); F=desfoque(F,8*float(k)); F*=1-.35*k; a=S3['carta'](n)[...,3]; s=cv2.GaussianBlur(a[::4,::4],(0,0),14); F*=1-.55*up(np.roll(s,(14,8),(0,1)))[...,None]; S3['carta'].cola(F,n,np.array([.86,.98,1.06]))
    q=M['fogo']
    if t>q:
        u=(t-q)/1.9; e=ss(0,1,u); R=(1500+560)*e*1.02; G=praca(t); F=queimar(F,G,e*1.02,520,1180,t,R=1500); am=float(min(1,u*6)*(1-ss(.62,.95,u)))
        brilho(F,520,1180,700,(.03,.20,.50),.7*am); fagulhas(F,t,110,22,1.3*am,sobe=330)
    return F
# ---- 4. trinta mil fuzis
def fuzis2(F,t,a):
    """os fuzis erguidos passam rente à câmera e abrem o campo"""
    r=np.random.default_rng(12)
    for j in range(15):
        u=sai(a+j*.022,a+j*.022+.55,t,2.6); s=entra(a+.50,a+1.25,t,2.2); x=(j-7)*84+r.uniform(-20,20); pr=r.uniform(.50,.78)
        if u>0 and s<1: P=plano3d(FU.shape[1],FU.shape[0],W/2+x*(1+4.2*s)+(260*s if x>0 else -260*s),H+900-u*1500+s*500,pr*(1+1.4*s),rz=-90+r.uniform(-7,7)+(x/50)*s,px=.35); cola(F,FU,FUa,P,luz=.34+.25*pr)
def campo(t):
    F=S3['fuzis'](q3('fuzis',t))[...,:3].copy(); u=t-M['desce']; a=float(ss(M['mil']-.6,M['mil']+.5,t)); F=F**.94*np.array([1.02,1.03,1.06]); k=(ss(.42,.60,F[...,0])*ss(.60,.80,XX/W)*ss(430,520,YY)*(1-ss(820,900,YY)))[...,None]; F=F*(1-k)+k*np.roll(F,80,0); hy=lerp(980,700,a); b=float(1-ss(M['falta'],M['falta']+.5,t)); brilho(F,W/2,hy-30,430,(.06,.26,.62),.75*b); brilho(F,W/2,hy,120,(.3,.7,1.1),.6*b); raio(F,300,240,.22,t,.10*b,(.3,.7,1.)); fumaca(F,t,.30*b,(.30,.52,.78),.7,50,-6,masc=np.exp(-((YY-hy-60)/190)**2),limiar=.44); fagulhas(F,t*.6,70,9,.6*b,(.25,.65,1.),90,sz=2.8)
    letra(F,'14 DE JULHO',W/2,330,128,t,p('d','catorze')-.45,M['mil']-.45,**CO,esp=1.1); letra(F,'30.000',W/2,330,300,t,M['mil']-.10,M['falta']+.05,cor=(.45,.76,1.1),brilha=.8,passo=.05); letra(F,'fuzis',W/2,1130,230,t,p('d','fuzis')-.1,M['falta']+.05,**CO)
    letra(F,'sem pólvora',W/2,1500,190,t,p('d','pólvora')-.45,M['bastilha']-.65,cor=(.60,.84,1.),brilha=.7); return F
# ---- 5. a Bastilha
TR=[M['tiros']-.47,M['tiros']+1.15]
def muralha(t):
    F=S3['canhao'](q3('canhao',t))[...,:3].copy(); g=float(ss(M['tiros']-.4,M['tiros']+.4,t)); F=F**1.05*(np.array([.98,1.,1.04])*(1-g)+np.array([.74,.86,1.05])*g); fumaca(F,t,.30+.35*g,(.42,.50,.60),.75,60,-30,masc=ss(1180,600,YY)*ss(0,300,YY),limiar=.48); raio(F,760,190,-.25,t,.14*(1-g),(.5,.8,1.))
    for j,(a,x,y,l) in enumerate(((.12,330,520,300),(.55,560,820,260),(.95,130,760,320),(1.45,690,900,240),(1.75,300,930,300))):
        u=t-M['tiros']-a
        if u>0: clarao(F,x,y,t,M['tiros']+a,.45,seed=j,fum=0); FM['explosao'].cola(F,u*1.2,x,y+70,l,(.46,.60,.78),(.36,.34,.34),1.,.9,espelho=j%2==1,some=.4)
    letra(F,'Bastilha',W/2,330,270,t,p('d','bastilha')-.08,M['tiros']-.15,cor=(.62,.86,1.05),brilha=.6)
    for a in TR:
        u=t-a
        if 0<=u<2.2: x,y,e=ponto('canhao',t,'boca'); k=math.exp(-u*12); brilho(F,x,y,560,(.14,.5,1.1),1.1*k); brilho(F,x-60,y-10,150,(.8,1.3,1.8),1.6*k); FM['canhao'].cola(F,u,x+20,y-6,1500,LZ,AZ,1.25,1.25,ax=.90,ay=.50,rot=9,some=.5)
    fagulhas(F,t,90,9,.9*g,sobe=200); return treme(F,*tremor(t,TR,34,6.5))
def cano(t):
    """dentro do cano: o buraco cresce e vira a cena da Bastilha"""
    b=M['bastilha']; F=campo(t); u=(t-b+.50)/.62
    if u<=0: return F
    x,y,_=ponto('fuzis',min(t,K['fuzis']['t0']+K['fuzis']['fim']-.12),'boca') if PT['fuzis'] else (W/2,H/2,1); x,y=lerp(x,W/2,min(1,u)),lerp(y,H/2,min(1,u)); r=14*math.exp(u*4.75); d=np.hypot(XX-x,YY-y)/r; G=muralha(t); k=.35+.65*min(1,u); G=cv2.warpAffine(G,np.float32(afim(W,H,x*(1-u)+W/2*u if u<1 else W/2,y*(1-u)+H/2*u if u<1 else H/2,k)),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT) if k<1 else G
    an=np.arctan2(YY-y,XX-x); m=ss(1.,.93,d)[...,None]; par=ss(1.45,1.40,d)[...,None]; met=(.10+.30*np.exp(-((an+2.1)/.5)**2)+.16*np.exp(-((an-.9)/.7)**2)+.5*np.exp(-((d-1.40)/.03)**2)+.35*np.exp(-((d-1.)/.03)**2)); ris=.85+.15*np.sin(an*60+d*14); F=F*(1-par)+par*(met*ris)[...,None]*np.array([.62,.80,.98]); so=(.35+.65*ss(1.,.55,d))[...,None]; return F*(1-m)+G*m*so*(1-min(1,max(0,u-.3)))+G*m*min(1,max(0,u-.3))
def luta(t):
    a=M['thev']; cx,cy,z,px=trilho([(a-.5,(900,1120,1.66,-70)),(a+.9,(1500,1060,1.44,0)),(M['ponte']+1.,(2250,1020,1.50,60))],t); F,D=THE.ver(cx,cy,z,t,px*1.5,0,ab=.24,foco=.45,amp=11); F*=.88; EX=[(a+.15,1180,1230,560),(a+.75,1700,1130,640),(a+1.35,2200,1240,600),(a+1.9,2420,1090,600)]
    X,Y=tela(cx,cy,z,800,1420); fl=.9+.1*math.sin(t*14); reluz(F,D,X,Y-200,(.3,.9,1.9),1.6*fl,900)
    for j,(s,x,y,l) in enumerate(EX):
        u=t-s
        if 0<u<2: x,y=tela(cx,cy,z,x,y); k=math.exp(-u*7); reluz(F,D,x,y-120,(.6,1.3,2.2),3.2*k,1100); brilho(F,x,y-80,520,(.10,.36,.8),.9*k); FM['explosao'].cola(F,u*1.15,x,y+120,l*z*1.15,LE,AE,1.2,.95,espelho=j%2==1,some=.5); estilhas(F,x,y,u,j)
    for j,(dx,h) in enumerate(((-170,520),(30,720),(210,460))): FM['fogo'].cola(F,t+j*.5,X+dx*z,Y+70,h*z*.8,fogo=1.1,laco=True,espelho=j==1,den=.8)
    fumaca(F,t,.55,(.26,.32,.42),.8,60,-80,masc=ss(1300,300,YY),limiar=.47); fagulhas(F,t,130,12,1.2,sobe=250); return treme(F,*tremor(t,[e[0] for e in EX],20,6.))
def estilhas(F,x,y,u,sem):
    r=np.random.default_rng(sem+50)
    for _ in range(26):
        a=r.uniform(-2.9,-.25); v=r.uniform(500,1500); s=r.uniform(5,20)*(1+u*1.5); X=x+math.cos(a)*v*u; Y=y+math.sin(a)*v*u+1500*u*u; th=u*r.uniform(-14,14); g=r.uniform(.03,.14); q=np.array([(math.cos(b+th)*s*r.uniform(.6,1.2),math.sin(b+th)*s*r.uniform(.5,1.)) for b in np.linspace(0,6.28,6)[:-1]])
        if Y<H+50: cv2.fillPoly(F,[np.int32((q+[X,Y])*16)],(float(g),float(g*1.1),float(g*1.3)),cv2.LINE_AA,4)
# ---- 6. a ponte, os sete presos
def ponte(t):
    F=S3['ponte'](q3('ponte',t))[...,:3].copy(); c=M['cai']+.62; F=F**.92*1.08; v=t-c
    for j,k in enumerate(('te','td')):
        x,y,e=ponto('ponte',t,k)
        if e<4 and -400<x<W+400: fl=.9+.1*math.sin(t*15+j*2); FM['fogo'].cola(F,t+j*.9,x,y+30*e,150*e,fogo=1.2,laco=True,espelho=j==1,den=.6); brilho(F,x,y-30*e,150*e,(.04,.22,.55),.5*fl)
    if t<c+.2: fumaca(F,t,.4*(1-ss(c-.3,c+.2,t)),(.30,.36,.44),.8,50,-40,masc=ss(700,1500,YY),limiar=.46)
    b=float(ss(44.5,45.0,t)*(1-ss(45.7,46.5,t))); F=F*(1+2.8*b/(1+2.5*F))+b*np.array([.050,.036,.026],'f4')*(1+np.exp(-((XX-W/2)/420)**2-((YY-1080)/420)**2))[...,None]
    if v>-.02: x,y,e=ponto('ponte',min(t,c+.6),'chao'); k=1+max(0,v)*.55; FM['poeira'].cola(F,v+.04,x,min(y,H)+90,1500*k,(.50,.70,.95),(.30,.28,.28),.3,1.15*(1-ss(.5,1.15,v)),some=.5); FM['poeira'].cola(F,v+.10,x-60,min(y,H)+210,2100*k,(.44,.62,.84),(.26,.25,.25),.3,.8*(1-ss(.4,1.0,v)),espelho=True,some=.5)
    fagulhas(F,t,50,15,.7*(1-float(ss(M['dentro'],M['dentro']+.6,t))))
    n=float(ss(M['dentro'],M['dentro']+.5,t)); fumaca(F,t,.16*n,(.20,.40,.62),.9,10,-20,limiar=.45)
    letra(F,'7 presos',W/2,1480,240,t,M['sete']-.10,M['rei2']+.25,cor=(.50,.80,1.1),brilha=.8); return treme(F,*tremor(t,[c],40,5.))
# ---- 7. o rei, e a revolução
def rua(t):
    a=M['revol']; cx,cy,z,px=trilho([(a-.3,(2450,1180,1.25,-60)),(a+1.,(2700,1000,1.42,0)),(DUR,(2860,960,1.62,50))],t); F,D=THE.ver(cx,cy,z,t,px*1.5,0,ab=.24,foco=.45,amp=12); F*=.80; fl=.9+.1*math.sin(t*12)+.05*math.sin(t*29)
    for x,y in((-60,1500),(1150,1500)): reluz(F,D,x,y,(.3,.9,1.9),1.7*fl,1000)
    for j,(s,x,y,l) in enumerate(((a+.05,540,1250,1500),(a+.75,200,1100,800),(a+1.35,930,1000,760),(a+2.1,330,1000,700))):
        u=t-s
        if 0<u<2.2: k=math.exp(-u*6); reluz(F,D,x,y-200,(.6,1.3,2.2),1.5*k,1200); FM['explosao'].cola(F,u,x,y+150,l,LE,AE,1.2,.95,espelho=j%2==1,some=.5)
    for j,(x,l) in enumerate(((20,620),(330,430),(820,470),(1060,640))): FM['fogo'].cola(F,t+j*.6,x,H+310,1.2*l*(1+.06*math.sin(t*2+j)),fogo=1.15,laco=True,espelho=j%2==1)
    fumaca(F,t,.5,(.18,.28,.46),.8,50,-90,masc=ss(1500,200,YY),limiar=.48); fagulhas(F,t,170,31,1.4,sobe=300); return F
def rei(t,fundo):
    a=M['revol']; n=q3('rei',t); e=float(ss(M['rei2']+.10,M['rei2']+.95,t)); u=t-a
    if u<0: F=desfoque(fundo,12*e)*(1-.72*e)
    else: F=rua(t)
    vx=ponto('rei',t,'chama') if PT['rei'] else (800,1200,1); fl=.9+.07*math.sin(t*10)+.05*math.sin(t*23)
    if u<.2: brilho(F,vx[0]-160,vx[1]-240,640,(.02,.11,.28),.62*fl*e); r=float(ss(M['nao'],a,t)); brilho(F,W/2,1350,700,(.02,.10,.40),.55*r*(1-ss(0,.2,u)))
    if u<2.0: S3['rei'].cola(F,n,al=e,dy=(1-e)*260,k=1+.25*(1-e))
    if u<.12: FM['fogo'].cola(F,t,vx[0],vx[1]+34+(1-e)*260,118,fogo=1.35*e,laco=True,den=.35*e,vel=.55); brilho(F,vx[0],vx[1]-60,90,(.2,.55,1.),.55*fl*e)
    if u>=0: F+=.75*math.exp(-u*12)*np.array([.5,.85,1.1]); estilhas(F,W/2,820,u,77) if u<1.4 else None
    letra(F,'É uma revolta?',W/2,1640,150,t,p('f','revolta')-.55,M['nao']-.10,**CO); letra(F,'Não.',W/2,1640,210,t,M['nao']-.05,a-.15,cor=(.30,.60,1.15),brilha=.8)
    letra(F,'Revolução',W/2,480,222,t,a+.0,cor=(.42,.74,1.12),brilha=1.,passo=.03,d=.4,escuro=.75); return treme(F,*tremor(t,[a,a+.75,a+1.35,a+2.1],42,4.5))
# ---- o take
def quadro(t):
    m=M
    if t<m['versalhes']:
        F=A(t); n=q3('moeda',t)
        if t>m['moeda']: a=S3['moeda'](n)[...,3] if S3['moeda'].N else np.zeros((H,W)); F*=1-.45*up(cv2.GaussianBlur(np.roll(a[::4,::4],(24,10),(0,1)).astype('f4'),(0,0),16))[...,None]; S3['moeda'].cola(F,n)
    elif t<m['carta']: F=B2(t)
    elif t<m['fogo']+1.9: F=carta(t)
    elif t<m['desce']: F=praca(t)
    elif t<m['bastilha']-.5:
        a=m['desce']
        if t<a+1.25:
            q=ease(a+.18,a+.70,t); G=campo(t)
            if q<1: P=praca(t); l=(H+400)*(1-q*1.45); w=ss(-260,260,YY-l)[...,None]; F=P*(1-w)*(1-.3*q)+G*w
            else: F=G
            fuzis2(F,t,a)
        else: F=campo(t)
    elif t<m['bastilha']+.15: F=cano(t)
    elif t<m['thev']-.35: F=muralha(t)
    elif t<m['thev']+.65: F=fumo(muralha(t),luta(t),t,m['thev']-.35,1.)
    elif t<m['ponte']-.05: F=luta(t)
    elif t<m['ponte']+1.05: F=fumo(luta(t),ponte(t),t,m['ponte']-.05,1.1,sem=3,cor=(.36,.42,.48))
    elif t<m['rei2']+.10: F=ponte(t)
    elif t<m['revol']: F=rei(t,ponte(t))
    else: F=rei(t,None)
    return F*(.25+.75*ss(-.05,.35,t))*(1-ss(DUR-.35,DUR-.02,t))
if __name__=='__main__':
    sys.argv[0]=os.path.abspath(sys.argv[0]) if os.path.exists(sys.argv[0]) else A_+'/cenas.py'; rodar(quadro,DUR)
