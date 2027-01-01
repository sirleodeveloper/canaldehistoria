"""take.py: motor dos vídeos em um take só. Pinturas planas ganham profundidade, gente em movimento, fumaça, fogo e luz.
Imagens são float BGR 0..1 (pode passar de 1 nas luzes). Posições de tela em pixels 1080x1920."""
import numpy as np,cv2,json,math,sys,subprocess,os
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FPS=1080,1920,30
AQUI=os.path.dirname(os.path.abspath(__file__)); cl=lambda x,a=0.,b=1.:min(b,max(a,x)); lerp=lambda a,b,q:a+(b-a)*q
def ss(a,b,x):
    q=cl((x-a)/(b-a)) if np.isscalar(x) else np.clip((x-a)/(b-a),0,1); return q*q*(3-2*q)
def ease(a,b,t): q=cl((t-a)/(b-a)); return q*q*q*(q*(q*6-15)+10)
def sai(a,b,t,p=3): return 1-(1-cl((t-a)/(b-a)))**p          # rápido no começo, macio no fim
def entra(a,b,t,p=3): return cl((t-a)/(b-a))**p
def trilho(K,t):
    """câmera por pontos-chave [(t,(v1,v2..)),...] com velocidade contínua (Hermite), sem parar em cada ponto"""
    T=[k[0] for k in K]; V=np.array([k[1] for k in K],float); t=cl(t,T[0],T[-1]); i=max(0,min(len(T)-2,int(np.searchsorted(T,t,'right'))-1)); h=T[i+1]-T[i]
    def m(j):
        if j in(0,len(T)-1): return np.zeros(V.shape[1])
        a=(V[j]-V[j-1])/(T[j]-T[j-1]); b=(V[j+1]-V[j])/(T[j+1]-T[j]); return np.where(a*b>0,2*a*b/(a+b+1e-12),0)
    u=(t-T[i])/h; return ((2*u**3-3*u**2+1)*V[i]+(u**3-2*u**2+u)*h*m(i)+(-2*u**3+3*u**2)*V[i+1]+(u**3-u**2)*h*m(i+1))
YY,XX=np.mgrid[0:H,0:W].astype('f4'); HY,HX=YY[::2,::2].copy(),XX[::2,::2].copy(); up=lambda a:cv2.resize(a,(W,H),interpolation=1)
def _ruido(n,base,oit,sem):
    r=np.random.default_rng(sem); o=np.zeros((n,n),'f4'); a=1
    for k in range(oit):
        c=base*2**k
        if c>n: break
        g=np.pad(r.random((c,c)).astype('f4'),2,mode='wrap'); s=n//c; o+=a*cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)[2*s:2*s+n,2*s:2*s+n]; a*=.55
    return ((o-o.mean())/o.std()*.19+.5).clip(0,1)
N1,N2,N3=_ruido(1024,4,7,1),_ruido(1024,8,6,2),_ruido(1024,16,5,3)
def nz(N,sc,dx=0,dy=0,k=2): return cv2.warpAffine(N,np.float32([[sc*k/2,0,dx],[0,sc*k/2,dy]]),(W//k,H//k),flags=1|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
# ---------- pintura com profundidade
class Pintura:
    def __init__(s,f,tom=None,vida=None,cel=40):  # cel = largura de uma pessoa no mapa de profundidade
        im=cv2.imread(f'arte/{f}.png' if os.path.exists(f'arte/{f}.png') else f'arte/{f}.jpg'); d=np.load(f'arte/{f}_d.npy').astype('f4'); s.h,s.w=im.shape[:2]; s.im=im if tom is None else (tom(im.astype('f4')/255,cv2.resize(d,(s.w,s.h))).clip(0,1)*255).astype('u1'); s.m2=cv2.resize(s.im,None,fx=.5,fy=.5,interpolation=3)
        k=d.shape[1]/s.w; s.k=k; s.d=cv2.GaussianBlur(cv2.dilate(d,np.ones((3,3),'u1')),(0,0),1.1); yy=np.arange(d.shape[0])/d.shape[0]
        s.v=np.zeros_like(d) if vida is None else cv2.GaussianBlur(vida(d,yy[:,None]).astype('f4'),(0,0),4)
        r=np.random.default_rng(5); q=cv2.resize(r.random((d.shape[0]//cel+2,d.shape[1]//cel+2)).astype('f4')*6.28,(d.shape[1],d.shape[0]),interpolation=cv2.INTER_CUBIC); s.fase=q
    def ver(s,cx,cy,z,t=0,px=0,py=0,ab=.0,foco=.5,amp=5.,rot=0.,ven=1.):
        """cx,cy centro na pintura; z pixels de tela por pixel; px,py deslocam a câmera (paralaxe, px de tela);
        ab abre a profundidade ao aproximar; amp = tamanho do movimento da gente. Devolve imagem e profundidade de tela"""
        X,Y=(HX-W/2)/z,(HY-H/2)/z
        if rot: a=math.radians(rot); X,Y=X*math.cos(a)+Y*math.sin(a),-X*math.sin(a)+Y*math.cos(a)
        u,v=cx+X,cy+Y; rd=lambda A,u,v:cv2.remap(A,(u*s.k).astype('f4'),(v*s.k).astype('f4'),1,borderMode=cv2.BORDER_REPLICATE)
        if px or py or ab:
            for _ in range(4): D=rd(s.d,u,v)-foco; e=1/(1+ab*D); u=.5*u+.5*(cx+X*e-px*D/z); v=.5*v+.5*(cy+Y*e-py*D/z)
        if amp and s.v.any():
            g=rd(s.v,u,v)*amp/z; f=rd(s.fase,u,v); u=u+g*(np.sin(t*2.1*ven+f)+.4*np.sin(t*3.7*ven+f*2)); v=v+g*.75*np.sin(t*3.2*ven+f*1.5)
        D=rd(s.d,u,v); M=s.im if z>.62 else s.m2; q=1 if z>.62 else .5; U,V=up((u*q).astype('f4')),up((v*q).astype('f4')); return cv2.remap(M,U,V,1 if z<1.3 else 2,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255,up(D)
def tela(cx,cy,z,x,y): return (x-cx)*z+W/2,(y-cy)*z+H/2       # ponto da pintura -> tela (sem paralaxe)
# ---------- objetos
def cola(F,im,a,M,luz=1.,al=1.,tras=None,mip=True):
    """cola objeto (im BGR 0..1, a alfa) com matriz 2x3 ou 3x3; tras = máscara do que fica na frente dele"""
    if mip:
        M=np.vstack([M,[0,0,1]]) if M.shape[0]==2 else M; s=math.sqrt(abs(np.linalg.det(M[:2,:2])))+1e-6
        while s<.55 and min(im.shape[:2])>32: im=cv2.resize(im,None,fx=.5,fy=.5,interpolation=3); a=cv2.resize(a,(im.shape[1],im.shape[0]),interpolation=3); M=M@np.diag([2.,2.,1.]); s*=2
    M=np.float64(M); M=np.vstack([M,[0,0,1]]) if M.shape[0]==2 else M; w=cv2.warpPerspective(a,M,(W,H),flags=1)*al; w=w if tras is None else w*(1-tras); c=cv2.warpPerspective(im,M,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE); F*=1-w[...,None]; F+=c*w[...,None]*luz; return w
def afim(w,h,x,y,k=1.,rot=0.,sx=1.,sy=1.):                    # centro do objeto em x,y
    a=math.radians(rot); R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])@np.diag([k*sx,k*sy]); return np.c_[R,np.array([x,y])-R@[w/2,h/2]]
def plano3d(w,h,x,y,k,rx=0,ry=0,rz=0,f=2200.,px=.5,py=.5):
    """retângulo w*h girando no espaço em torno do ponto (px,py) dele, que fica em x,y na tela"""
    a,b,c=[math.radians(v) for v in(rx,ry,rz)]; Rx=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Ry=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Rz=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    P=np.array([[0,0],[w,0],[w,h],[0,h]],float); Q=np.c_[(P-[w*px,h*py])*k,np.zeros(4)]@(Rz@Ry@Rx).T; s=f/np.maximum(f+Q[:,2],60); return cv2.getPerspectiveTransform(np.float32(P),np.float32(np.c_[x+Q[:,0]*s,y+Q[:,1]*s]))
def sombra(F,x,y,rx,ry,f=.5): F*=1-f*np.exp(-(((XX-x)/rx)**2+((YY-y)/ry)**2))[...,None]
# ---------- luz, fumaça, fogo
def brilho(F,x,y,r,cor,amt): F+=up(np.exp(-((HX-x)**2+(HY-y)**2)/(2*r*r)))[...,None]*np.array(cor,'f4')*amt
def fumaca(F,t,den,cor=(.55,.58,.62),sc=.9,vx=20,vy=-60,masc=None,limiar=.45,seed=0):
    """nuvem de fumaça andando; masc limita o lugar"""
    n=nz(N1,sc,seed*97-vx*t,seed*53-vy*t)*.62+nz(N2,sc*1.3,seed*31-vx*1.7*t,-vy*1.5*t)*.38; l=nz(N2,sc*.8,seed*11-vx*t+40,-vy*t+55); a=ss(limiar,limiar+.33,n)*den
    a=up(a); a=(a if masc is None else a*masc).clip(0,1)[...,None]; F*=1-a; F+=a*(np.array(cor,'f4')*(.55+.95*up(l))[...,None])
def baforada(F,x,y,r,t,den,cor=(.62,.66,.70),seed=0):
    """bola de fumaça de canhão/tiro com raio r"""
    n=nz(N1,1.1,seed*70,seed*40-t*60); d=np.hypot(HX-x,HY-y)/max(r,1); a=up(ss(1.,.25,d+(n-.5)*1.5))*den; l=up(nz(N2,1.2,seed*20+9,-t*50)); F*=1-a[...,None]; F+=a[...,None]*np.array(cor,'f4')*(.6+.8*l)[...,None]
def chama(F,x,y,h,t,amt=1.,seed=0,larg=.34):
    """labareda: base em x,y, altura h"""
    u=(y-HY)/h; n=nz(N2,300/h,seed*90,t*330*(.7+150/max(h,150)))-.5; w=larg*np.clip(1.15-u,0,1.2)**.8*ss(-.12,.16,u); w=np.where(w<.02,1e-9,w); d=np.abs((HX-x)/h+n*.55*np.clip(u+.1,0,1))/np.maximum(w,1e-9); k=up(np.clip(1.25-d-np.clip(u,0,2)*.55,0,1))*(.86+.14*math.sin(t*17+seed))*amt
    F+=k[...,None]**np.array([2.6,1.25,.62],'f4')*np.array([.55,.95,1.5],'f4'); brilho(F,x,y-h*.4,h*1.5,(.03,.16,.42),amt*.5*(.85+.15*math.sin(t*13+seed*2)))
def clarao(F,x,y,t,t0,tam=1.,seed=1,fum=1.):
    """tiro: luz seca + fumaça que cresce e some"""
    u=t-t0
    if u<0 or u>3.2: return
    if fum: baforada(F,x+40*u*tam,y-60*u*tam,(90+210*(1-math.exp(-u*3)))*tam,t,fum*.8*min(1,u*14)*(1-ss(.7,3.1,u)),seed=seed)
    k=math.exp(-u*13)
    if k>.01:
        a=np.arctan2(HY-y,HX-x); d=np.hypot(HX-x,HY-y)/(170*tam); e=np.exp(-d*d*(3.2+1.5*np.sin(a*5+seed)+.7*np.sin(a*9+seed*2))); F+=up(e)[...,None]*np.array([.5,1.1,1.8],'f4')*k*1.6; brilho(F,x,y,420*tam,(.10,.30,.62),k*.9)
def fagulhas(F,t,n,seed,amt=1.,cor=(.18,.55,1.),sobe=150,cx=(0,W),base=H,sz=2.6,cai=False):
    r=np.random.default_rng(seed); L=np.zeros((H//2,W//2),'f4'); x0=r.uniform(*cx,n); vi=r.uniform(2,5,n); ph=r.uniform(0,9,n); sp=r.uniform(.5,1.6,n); z=r.uniform(.5,1.6,n)*sz
    for i in range(n):
        u=((t+ph[i])/vi[i])%1; dy=u*vi[i]*sobe*sp[i]*1.6; y=base+40-dy if not cai else dy-40; x=x0[i]+34*math.sin(t*1.3*sp[i]+ph[i]*3)+u*60*math.sin(ph[i]); b=math.sin(u*math.pi)*(.6+.4*math.sin(t*9*sp[i]+ph[i]))
        if b>0: cv2.circle(L,(int(x*4),int(y*4)),int(max(1,z[i]*4)),float(b),-1,cv2.LINE_AA,3)
    F+=up(L+1.6*cv2.GaussianBlur(L,(0,0),6))[...,None]*np.array(cor,'f4')*amt
def queimar(F,B,q,cx,cy,t,R=1500,rug=560,seed=0,masc=None):
    """F pega fogo a partir de cx,cy e revela B. masc: só queima onde F existe"""
    d=np.hypot(HX-cx,HY-cy); n=nz(N1,.8,seed*97,seed*53)*.62+nz(N3,1.5,seed*31,9)*.38; f=up(q*(R+rug)-d-n*rug); fl=up(nz(N3,2.2,t*60,t*90)); c=ss(-120,-8,f); o=F*(1-c[...,None]*np.array([.97,.92,.84],'f4')); h=ss(-3,5,f)[...,None]; o=o*(1-h)+B*h
    e=np.exp(-((f+2)/10)**2)*(.6+1.*fl)+.4*np.exp(-np.abs(f+4)/36)*(.3+fl); return o+(e*1.2*min(1,q*12)*(1-ss(.93,1,q)))[...,None]*np.array([.10,.50,1.3],'f4')
def borrao(F,dx=0,dy=0,n=9):
    """rastro de movimento de câmera rápida"""
    if abs(dx)+abs(dy)<6: return F
    k=.5; S=cv2.resize(F,None,fx=k,fy=k,interpolation=3); L=int(max(abs(dx),abs(dy))*k)|1; K=np.zeros((L,L),'f4')
    for i in np.linspace(-.5,.5,L*2): K[int(round((L-1)/2+i*(L-1)*(dy/max(abs(dx),abs(dy))))),int(round((L-1)/2+i*(L-1)*(dx/max(abs(dx),abs(dy)))))]=1
    return up(cv2.filter2D(S,-1,K/K.sum(),borderType=cv2.BORDER_REPLICATE))
def desfoque(F,r): 
    if r<1: return F
    k=4 if r>7 else 2; return up(cv2.GaussianBlur(cv2.resize(F,(W//k,H//k),interpolation=3),(0,0),r/k))
# ---------- texto
_F={};_T={}
def _tx(s,f,z):
    if (s,f,z) not in _T:
        if (f,z) not in _F: _F[(f,z)]=ImageFont.truetype(f'{AQUI}/fontes/{f}.ttf',z)
        b=_F[(f,z)].getbbox(s); im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40)); ImageDraw.Draw(im).text((20-b[0],20-b[1]),s,font=_F[(f,z)],fill=255); _T[(s,f,z)]=np.asarray(im)
    return _T[(s,f,z)]
def texto(F,s,x,y,z,t,t0,t1=999,f='fell',cor=(.80,.93,1.),d=.5,escuro=.6,brilha=.35):
    """texto claro com sombra; entra da esquerda p/ direita na hora da palavra"""
    if t<t0 or t>t1+.45: return
    a=_tx(s,f,z); h,w=a.shape; k=1+.02*(t-t0); m=a.astype('f4')/255*ss(0,1,(ease(t0,t0+d,t)*1.25-np.linspace(0,1,w))/.25)[None]*(1-ss(t1,t1+.45,t)); m=cv2.warpAffine(m,np.float32([[k,0,x-w*k/2],[0,k,y-h*k/2]]),(W,H),flags=1); S=cv2.resize(m,(W//4,H//4),interpolation=3)
    F*=1-escuro*up(np.clip(cv2.GaussianBlur(S,(0,0),13)*2.4,0,1))[...,None]; F+=up(cv2.GaussianBlur(S,(0,0),5))[...,None]*np.array(cor,'f4')*brilha; F*=1-m[...,None]; F+=m[...,None]*np.array(cor,'f4')
# ---------- acabamento e saída
VIG=1-.40*np.clip(np.hypot((XX-W/2)/(W*.80),(YY-H/2)/(H*.68)),0,1.3)**2.6
GRAO=cv2.GaussianBlur(np.random.default_rng(0).normal(0,1,(H+900,W+900)).astype('f4'),(0,0),.8)*.020
def final(quadro,t):
    F=quadro(t)*VIG[...,None]; b=cv2.GaussianBlur(np.maximum(cv2.resize(F,(W//4,H//4),interpolation=3)-.72,0),(0,0),9); F=F+up(b)*.55; g=np.random.default_rng(int(t*FPS)).integers(0,900,2); F=F+GRAO[g[0]:g[0]+H,g[1]:g[1]+W][...,None]; F=np.where(F>.8,.8+.2*np.tanh((F-.8)/.2),F); return (np.clip(F,0,1)*255).round().astype('u1')
class Tempo:
    def __init__(s,f='timing.json'): s.T=json.load(open(f)); s.dur=s.T['dur']
    def i(s,k): return s.T[k]['s']
    def f(s,k): return s.T[k]['e']
    def p(s,k,w,n=0,fim=False):
        c=[x for x in s.T[k]['w'] if x[0].startswith(w)]
        if len(c)<=n: raise KeyError(f'palavra {w} não está no bloco {k}: '+' '.join(x[0] for x in s.T[k]['w']))
        return c[n][2 if fim else 1]
def rodar(quadro,dur):
    """cenas.py folha saida.jpg t1 t2.. | cenas.py trecho.mp4 ini fim | cenas.py video saida.mp4"""
    a=sys.argv
    if a[1]=='folha':
        z=[]
        for t in a[3:]: im=cv2.resize(final(quadro,float(t)),(360,640),interpolation=3); [cv2.putText(im,t,(8,24),0,.7,c,w) for c,w in(((0,0,0),4),((255,)*3,2))]; z.append(im)
        cv2.imwrite(a[2],np.hstack(z)); return
    if a[1]=='video':                                          # divide em pedaços e usa todos os núcleos
        from concurrent.futures import ThreadPoolExecutor as E
        N=round(dur*FPS); n=16; os.makedirs('r',exist_ok=True); c=[(f'r/{i:02d}.mp4',N*i//n,N*(i+1)//n) for i in range(n)]
        with E(os.cpu_count()) as e: list(e.map(lambda x:subprocess.run([sys.executable,a[0],*map(str,x)],check=True),c))
        open('r/l.txt','w').write(''.join(f"file '{os.path.abspath(x[0])}'\n" for x in c)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','r/l.txt','-c','copy',a[2]],check=True); return
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','14','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',a[1]],stdin=subprocess.PIPE)
    for i in range(int(a[2]),int(a[3])): p.stdin.write(final(quadro,i/FPS).tobytes())
    p.stdin.close(); p.wait()
