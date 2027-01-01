import numpy as np,cv2,json,sys,subprocess,math
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FPS=1080,1920,30
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'
TM=json.load(open('timing.json')); DUR=TM['dur']
s_=lambda k:TM[k]['s']; e_=lambda k:TM[k]['e']
def w_(k,word,n=0,end=False):
    c=[w for w in TM[k]['w'] if w[0].startswith(word)]; return (c[n][2] if end else c[n][1]) if len(c)>n else s_(k)
cl=lambda x,a=0.,b=1.:min(b,max(a,x))
def ss(a,b,x):
    if np.isscalar(x): q=cl((x-a)/(b-a)); return q*q*(3-2*q)
    q=np.clip((x-a)/(b-a),0,1); return q*q*(3-2*q)
def ease(a,b,t): q=cl((t-a)/(b-a)); return q*q*q*(q*(q*6-15)+10)
lerp=lambda a,b,q:a+(b-a)*q
N1,N2,N3=[np.load(f'des/n{i}.npy') for i in(1,2,3)]
YY,XX=np.mgrid[0:H,0:W].astype('f4'); HY,HX=np.mgrid[0:H//2,0:W//2].astype('f4')
def nz(N,sc,dx=0,dy=0):  # ruído em meia resolução
    M=np.float32([[sc,0,dx],[0,sc,dy]]); return cv2.warpAffine(N,M,(W//2,H//2),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
up=lambda a:cv2.resize(a,(W,H),interpolation=1)
PAPEL=cv2.imread('des/papel.png')
D={}
def des(n):
    if n not in D: D[n]=(cv2.imread(f'des/{n}.png'),np.load(f'des/{n}.npy'))
    return D[n]
VIG=1-.42*np.clip(np.hypot((XX-W/2)/(W*.78),(YY-H/2)/(H*.66)),0,1.3)**2.6
SEP=np.array([.72,.88,1.0],'f4')
class Cam:
    def __init__(s,x,y,z=1,r=0): s.x,s.y,s.z,s.r=x,y,z,r
    def M(s,px,py,k=1,rot=0,par=1):  # mundo->tela p/ sprite com canto (px,py), escala k
        a=math.radians(s.r); c,q=math.cos(a)*s.z,math.sin(a)*s.z; A=np.array([[c,-q],[q,c]]); b=math.radians(rot); B=k*np.array([[math.cos(b),-math.sin(b)],[math.sin(b),math.cos(b)]])
        t=A@np.array([px-s.x*par,py-s.y*par])+[W/2,H/2]; return np.float32(np.c_[A@B,t])
def warp(im,M,bv,inter=1):
    return cv2.warpAffine(im,M,(W,H),flags=inter,borderMode=cv2.BORDER_CONSTANT,borderValue=bv)
def vis(M,w,h):
    P=(M[:,:2]@np.array([[0,w,w,0],[0,0,h,h]],float)+M[:,2:]); return P[0].max()>0 and P[1].max()>0 and P[0].min()<W and P[1].min()<H
def paper(cam):
    p=cv2.warpAffine(PAPEL,cam.M(0,0),(W,H),flags=1,borderMode=cv2.BORDER_WRAP).astype('f4')*(np.array([.90,1.0,1.07],'f4')/255); return p
def draw(F,cam,n,x,y,k=1,q=1.,al=1.,par=1,rot=0,clip=None,soft=.05):
    """desenho a pena: q = quanto já foi desenhado; al = força da tinta"""
    if q<=0 or al<=0: return
    im,tm=des(n); M=cam.M(x,y,k,rot,par); h,w=im.shape[:2]
    if not vis(M,w,h): return
    if clip is not None: im=clip(im.copy())
    inter=cv2.INTER_AREA if k*cam.z<.5 else 1; r=warp(im,M,(255,255,255),inter).astype('f4')/255
    if q<1: a=ss(0,1,(q*(1+soft)-warp(tm,M,255,0).astype('f4')/255)/soft)*al; r=1-(1-r)*a[...,None]
    elif al<1: r=1-(1-r)*al
    F*=r
FT={}
def font(f,z): 
    if (f,z) not in FT: FT[(f,z)]=ImageFont.truetype(f'fonts/{f}.ttf',z)
    return FT[(f,z)]
TX={}
def tx(s,f,z):
    if (s,f,z) not in TX:
        b=font(f,z).getbbox(s); im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40)); ImageDraw.Draw(im).text((20-b[0],20-b[1]),s,font=font(f,z),fill=255); TX[(s,f,z)]=np.asarray(im)
    return TX[(s,f,z)]
def text(F,s,x,y,z,t,t0,t1=99,f='fell',col=(.07,.12,.2),d=.7,anchor='c',glow=0,dark=0,cam=None):
    """texto escrito da esquerda p/ a direita; sai esmaecendo"""
    if t<t0 or t>t1+.6: return
    a=tx(s,f,z); h,w=a.shape; q=ease(t0,t0+d,t)*1.25; o=1-ss(t1,t1+.6,t); m=a.astype('f4')/255*ss(0,1,(q-np.linspace(0,1,w))/.25)[None]*o
    if cam is not None: px=(x-cam.x)*cam.z+W/2; py=(y-cam.y)*cam.z+H/2; kz=cam.z
    else: px,py,kz=x,y,1
    px-= w*kz/2 if anchor=='c' else (0 if anchor=='l' else w*kz); M=np.float32([[kz,0,px],[0,kz,py-h*kz/2]]); m=cv2.warpAffine(m,M,(W,H),flags=1)
    if dark: F*=(1-dark*np.clip(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=3),(0,0),14)*2.2,0,1)).repeat(4,0).repeat(4,1)[...,None]
    if glow: F+=up(cv2.GaussianBlur(cv2.resize(m,(W//2,H//2),interpolation=3),(0,0),9))[...,None]*np.array(col,'f4')*glow
    F*=1-m[...,None]; F+=m[...,None]*np.array(col,'f4')
def embers(F,t,n,seed,amt=1,col=(.18,.55,1.),up_=140,box=(0,W,0,H),sz=2.6):
    r=np.random.default_rng(seed); L=np.zeros((H//2,W//2),'f4'); x0=r.uniform(box[0]-60,box[1]+60,n); life=r.uniform(2,5,n); ph=r.uniform(0,9,n); sp=r.uniform(.5,1.6,n); z=r.uniform(.5,1.6,n)*sz
    for i in range(n):
        u=((t+ph[i])/life[i])%1; y=box[3]+40-u*life[i]*up_*sp[i]*1.6; x=x0[i]+34*math.sin(t*1.3*sp[i]+ph[i]*3)+u*60*math.sin(ph[i]); b=math.sin(u*math.pi)*(.6+.4*math.sin(t*9*sp[i]+ph[i]))
        if b>0: cv2.circle(L,(int(x*4),int(y*4)),int(max(1,z[i]*4)),float(b),-1,cv2.LINE_AA,3)
    F+=up(L+1.6*cv2.GaussianBlur(L,(0,0),6))[...,None]*np.array(col,'f4')*amt
def dust(F,t,amt=.07): embers(F,t*.35,38,77,amt,(.75,.9,1.),60,sz=1.7)
# ---------- máscaras orgânicas
def bleed(q,cx,cy,t,R=1500,N=N1,sc=.9,rough=520,seed=0):
    """mancha de tinta/aquarela crescendo; devolve cobertura e a borda"""
    d=np.hypot(HX*2-cx,HY*2-cy); n=nz(N,sc,seed*97,seed*53)*.72+nz(N3,1.6,seed*31,9)*.28; f=q*(R+rough)-d-(n-.0)*rough; return up(ss(0,46,f)),up(np.exp(-((f-20)/34)**2))
def burn(q,cx,cy,t,R=1500,rough=560,seed=0,dist=None):
    """queima: f>0 já virou buraco; devolve buraco, carvão, brasa"""
    d=np.hypot(HX*2-cx,HY*2-cy) if dist is None else dist; n=nz(N1,.8,seed*97,seed*53)*.62+nz(N3,1.5,seed*31,9)*.38; f=up(q*(R+rough)-d-n*rough); fl=up(nz(N3,2.2,t*60,-t*90)); return f,fl
def queima(F,B,f,fl,q=1):
    """F (papel/foto) queimando e revelando B"""
    cha=ss(-120,-8,f); F=F*(1-cha[...,None]*np.array([.97,.92,.84],'f4')); h=ss(-3,5,f)[...,None]; o=F*(1-h)+B*h
    e=np.exp(-((f+2)/9)**2)*(.5+.9*fl)+.38*np.exp(-np.abs(f+4)/34)*(.3+fl); return o+(e*1.15*min(1,q*12)*(1-ss(.93,1,q)))[...,None]*np.array([.10,.48,1.25],'f4')
# ---------- fotos
PH={}
def LAND(im):  # tira só a anotação a caneta '5:15 P.M. Thursday', que ficaria cortada
    m=np.zeros_like(im); m[30:160,55:330]=(im[30:160,55:330]<95)*255; m=cv2.dilate(m,np.ones((9,9),'u1')); return cv2.inpaint(im,m,7,cv2.INPAINT_TELEA).astype('f4')/255
def photo(n):
    if n not in PH:
        p,c={'crash':('med/crash_iconic.jpg',None),'crash1':('med/crash1.jpg',(60,40,2960,2240)),'wreck':('med/wreck1.jpg',(8,8,1441,880)),'aerea':('med/aerea.jpg',(6,6,1064,1435)),'land':('med/land.jpg',(12,14,806,626)),'ship':('med/windows.jpg',None),'sobrev':('med/surv.jpg',None)}[n]
        im=cv2.imread(S+p,0); im=im if c is None else im[c[1]:c[3],c[0]:c[2]]
        PH[n]=im.astype('f4')/255 if n!='land' else LAND(im)
    return PH[n]
def foto(n,cx,cy,z,t,fire=0.,tone=(.80,.91,1.),con=1.,dis=0.,bv=0):
    """foto real em tela cheia; fire = colore e dá vida às chamas"""
    im=photo(n); M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]]); g=cv2.warpAffine(im,M,(W,H),flags=2 if z>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); g=np.clip(g,0,1)
    if dis>0:
        h=up(cv2.GaussianBlur(ss(.45,.8,cv2.resize(g,(W//2,H//2),interpolation=3)),(0,0),16)); n1=up(nz(N2,1.3,t*14,t*95))-.5; n2=up(nz(N2,1.1,300-t*10,t*120))-.5; g=cv2.remap(g,XX+n2*dis*h*.8,YY+n1*dis*h,1,borderMode=cv2.BORDER_REPLICATE)
    g=np.clip((g-.5)*con+.5,0,1)
    if fire>0:
        gr=GR
        gr=gr+(up(nz(N3,1.4,60,t*150))-.5)*.035; h=ss(.50,.72,g); fl=up(nz(N1,1.1,t*25,t*130)); v=np.clip(g*(.78+.44*fl),0,1.2)[...,None]
        C=np.concatenate([.02+.72*ss(.86,1.15,v),.06+.86*ss(.45,1.08,v),.28+.80*ss(.2,.75,v)],2); mm=(h*MASKF(n,M)*fire)[...,None]; base=g[...,None]*np.array(tone,'f4'); glow=up(cv2.GaussianBlur(cv2.resize(mm[...,0]*fl,(W//4,H//4),interpolation=3),(0,0),26)); return base*(1-mm)+C*mm+glow[...,None]*np.array([.03,.13,.34],'f4')
    return g[...,None]*np.array(tone,'f4')
GR=0
MF={'crash':[((1540,420),620),((1750,900),420),((1850,1260),260),((1480,1150),300)],'crash1':[((1900,500),800),((2150,1050),520),((1800,1250),330)],'wreck':[((x,y),q) for x,y,q in((120,640,120),(300,640,130),(480,640,150),(660,630,160),(850,640,150),(1040,660,130),(1230,690,110),(1390,710,90),(560,520,110))]}
MC={}
def MASKF(n,M):
    if n not in MF: return 1
    if n not in MC:
        h,w=photo(n).shape; m=np.zeros((h//4,w//4),'f4'); [cv2.circle(m,(int(c[0]/4),int(c[1]/4)),int(r/4),1.,-1) for c,r in MF[n]]; MC[n]=cv2.GaussianBlur(m,(0,0),22)
    K=M.copy(); K[:,:2]*=4; return cv2.warpAffine(MC[n],K,(W,H),flags=1)
def chuva(F,t,amt,seed=5):
    L=np.zeros((H//2,W//2),'f4'); r=np.random.default_rng(seed)
    for i in range(170): z=r.uniform(.4,1.3); x=r.uniform(-100,W+300)/2; y=((r.random()+t*1.5*z)%1.15-.08)*H/2; l=r.uniform(16,42)*z; cv2.line(L,(int(x*8-y*1.4),int(y*8)),(int(x*8-y*1.4-l*1.5),int(y*8+l*8)),float(.18+.32*z),1,cv2.LINE_AA,3)
    F+=up(L)[...,None]*amt*np.array([.85,.8,.72],'f4')
def fagulha(F,x,y,t,amt,sz=1.,seed=3):
    """faísca elétrica: ramos finos + clarão"""
    if amt<=0: return
    r=np.random.default_rng(seed+int(t*18)); L=np.zeros((H//2,W//2),'f4')
    for _ in range(6):
        a=r.uniform(0,6.28); p=np.array([x/2,y/2]); 
        for k in range(7): a+=r.normal(0,.55); q=p+np.array([math.cos(a),math.sin(a)])*r.uniform(5,13)*sz; cv2.line(L,tuple(int(v*8) for v in p),tuple(int(v*8) for v in q),float(1-.1*k),1,cv2.LINE_AA,3); p=q
    g=np.exp(-((HX-x/2)**2+(HY-y/2)**2)/(2*(20*sz)**2))*.9+np.exp(-((HX-x/2)**2+(HY-y/2)**2)/(2*(95*sz)**2))*.28; F+=up(L*1.3+cv2.GaussianBlur(L,(0,0),5)*2+g)[...,None]*amt*np.array([1.,.93,.82],'f4')
# ---------- o navio real (recorte) em qualquer posição/rotação
SM=cv2.imread('shipmask.png',0).astype('f4')/255; SI=photo('ship'); SI=np.clip((SI-.06)*1.08,0,1)
CEL,CI=np.load('des/cel.npy').astype('f4'),np.load('des/celi.npy')
_h=340
def navio(F,Mx,al=1.,raio=None,cel=None,t=0,sombra=.0):
    """Mx: foto->tela. raio: função(coord u na foto)->0..1 transparência do casco"""
    m=cv2.warpAffine(SM[:_h],Mx,(W,H),flags=1)*al; g=cv2.warpAffine(SI[:_h],Mx,(W,H),flags=1)
    if sombra: F*=1-sombra*up(cv2.GaussianBlur(cv2.warpAffine(SM[:_h],Mx@np.float32([[1,0,0],[0,1,0],[0,0,1]])+np.float32([[0,0,26],[0,0,40]]),(W,H))[::2,::2],(0,0),16))[...,None]*al
    if raio is not None:
        inv=cv2.invertAffineTransform(Mx); u=inv[0,0]*XX+inv[0,1]*YY+inv[0,2]; x=raio(u); K=Mx.copy(); K[:,:2]*=.5; Q=warp(des('esq')[0],K,(255,255,255),cv2.INTER_AREA).astype('f4')/255; P=F*(.80+.20*(1-m))[...,None]; 
        if cel is not None:
            c=cv2.warpAffine(CEL,Mx,(W,H),flags=1); i=cv2.warpAffine(CI,Mx,(W,H),flags=0); fill=np.array([0]+[cel(k) for k in range(1,17)],'f4')[i]*c*(.72+.5*up(nz(N2,1.2,t*9,-t*14))); P=P*(1-fill[...,None]*np.array([.93,.74,.10],'f4')); P+= (fill*fill)[...,None]*np.array([.0,.07,.34],'f4')
        P*=Q; hull=g[...,None]*SEP; lin=np.exp(-((x-.5)/.22)**2)*m; o=hull*(1-x[...,None])+P*x[...,None]; F[:]=F*(1-m[...,None])+o*m[...,None]; F+=(lin*.55)[...,None]*np.array([.25,.62,1.],'f4')
        # linhas do esqueleto também nas aletas
    else: F[:]=F*(1-m[...,None])+g[...,None]*SEP*m[...,None]
