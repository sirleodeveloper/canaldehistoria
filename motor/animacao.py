"""Movimento da colagem 2D (peças em colagem.py). O anima.py do vídeo escreve as cenas e chama roda(quadro,marcas).
Uso na pasta do vídeo: anima.py marcas | anima.py folha saida.jpg t1 t2.. | anima.py video v.mp4 | anima.py r/NN.mp4 ini fim (refaz um pedaço)"""
import colagem,sys,subprocess,os,json,math,shutil
from colagem import *
from functools import lru_cache as guarda
cv2.setNumThreads(1); FPS=30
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
    colagem.L,colagem.A=1440,2560
    try: return Cam(jornal(s,f,cols,ang,desce=desce),False)
    finally: colagem.L,colagem.A=L,A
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
# ---------------------------------------------------------------- câmera, lápis, carimbo, passo
def W(F,c,x,y,cam=(540,960,1.,0.),k=1.,rot=0.,**a):
    """põe a camada pela câmera: (centro x, centro y, zoom, giro)"""
    cx,cy,z,r=cam; q=math.radians(-r); dx,dy=(x-cx)*z,(y-cy)*z; return poe(F,c,540+dx*math.cos(q)-dy*math.sin(q),960+dx*math.sin(q)+dy*math.cos(q),k*z,rot+r,**a)
def risco(F,P,q,cor=(.60,.10,.08),e=11,s=1):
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
# ---------------------------------------------------------------- filme
_g=np.random.default_rng(77).normal(0,.017,(A+300,L+300,1)).astype('f4'); _v=(1-((XX/L-.5)**2*1.1+(YY/A-.5)**2)*.55)[...,None]
def roda(quadro,marcas):
    a=sys.argv; n=24
    def acaba(t): r=np.random.default_rng(int(t*15)).integers(0,300,2); return (np.clip((quadro(t)*(1+_g[r[0]:r[0]+A,r[1]:r[1]+L]))*_v,0,1)*255+.5).astype('u1')
    if a[1]=='marcas': json.dump(marcas,open('marcas.json','w'),indent=0)
    elif a[1]=='folha':
        z=[]
        for t in a[3:]: i=cv2.resize(cv2.cvtColor(acaba(float(t)),cv2.COLOR_RGB2BGR),(360,640),interpolation=3); [cv2.putText(i,t,(8,24),0,.7,c,w) for c,w in(((0,0,0),4),((255,)*3,2))]; z.append(i)
        cv2.imwrite(a[2],np.hstack(z))
    elif a[1]=='video':
        from concurrent.futures import ThreadPoolExecutor as E
        N=round(DUR*FPS); os.makedirs('r',exist_ok=True); c=[(f'r/{i:02d}.mp4',N*i//n,N*(i+1)//n) for i in range(n)]
        with E(4) as e: list(e.map(lambda x:subprocess.run([sys.executable,'anima.py',*map(str,x)],check=True),c))
        junta(a[2],c)
    elif a[1].endswith('.mp4'):
        P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{L}x{A}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','15','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',a[1]],stdin=subprocess.PIPE)
        for i in range(int(a[2]),int(a[3])): P.stdin.write(acaba(i/FPS).tobytes())
        P.stdin.close(); P.wait()
def junta(s,c): open('r/l.txt','w').write(''.join(f"file '{x[0][2:]}'\n" for x in c)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','r/l.txt','-c','copy',s],check=True)
