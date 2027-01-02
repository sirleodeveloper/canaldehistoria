"""Colagem de papel reutilizável: fundo de jornal gasto, recortes de tesoura, tiras e meio-tom. 1080x1920.
Rodar na pasta do vídeo (arte/, rec/, quadros/). Cada vídeo preenche PAG com os recortes de jornal dele: PAG['a']=(arquivo,(y0,y1,x0,x1))."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
D=Path.cwd(); M_=Path(__file__).parent; L,A=1080,1920
FELL=str(M_/'fontes/dmserif.ttf'); BELLE=str(M_/'fontes/belle.ttf')
TINTA=(38,28,20); VERM=(158,28,24); CREME=(236,222,192)

def ler(n):
    i=cv2.imread(str(n if '/' in str(n) else D/'arte'/n),-1)
    if i.ndim==2: i=cv2.cvtColor(i,cv2.COLOR_GRAY2BGR)
    return cv2.cvtColor(i,cv2.COLOR_BGRA2RGBA if i.shape[2]==4 else cv2.COLOR_BGR2RGB).astype('f4')/255
def rgba(i,a=None):
    if i.shape[2]==4: return i
    return np.dstack([i,np.ones(i.shape[:2],'f4') if a is None else a.astype('f4')])
def tam(i,w=None,h=None):
    k=w/i.shape[1] if w else h/i.shape[0]
    return np.clip(cv2.resize(i,(max(1,round(i.shape[1]*k)),max(1,round(i.shape[0]*k))),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC),0,1)
def ruido(h,w,esc,s,oct=4):
    r=np.random.default_rng(s); o=np.zeros((h,w),'f4'); t=0
    for k in range(oct):
        e=max(1,esc/2**k); g=r.random((int(h/e)+3,int(w/e)+3)).astype('f4'); a=.55**k
        o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); t+=a
    return o/t
def cinza(i): return i[...,:3]@np.array([.3,.59,.11],'f4')

def papel(s=1,w=L,h=A,tom=(1.0,.885,.69)):
    """papel velho: manchas, fibras, dobras e borda escurecida"""
    n=ruido(h,w,420,s); f=ruido(h,w,5,s+1,2); m=ruido(h,w,90,s+2)
    v=.93+.16*(n-.5)+.05*(f-.5)-.18*np.clip(m-.62,0,1)
    yy,xx=np.mgrid[0:h,0:w].astype('f4'); d=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))
    v*=1-.30*np.exp(-d/110*(0.6+n))
    for p,e in((h*.335,0),(h*.668,0),(w*.5,1)):
        q=(yy if e==0 else xx)-p-6*(n-.5); v*=1-.10*np.exp(-np.abs(q)/2.2)+0*q; v+=.035*np.exp(-np.abs(q-6)/8)
    o=v[...,None]*np.array(tom,'f4'); o[...,2]*=1-.10*n; return np.clip(o,0,1)
PAG={}
def coluna(k,w):
    """coluna de texto impresso real (Desmoulins, 1789), so a tinta"""
    n,c=PAG[k]; i=cinza(ler(n)); H,W=i.shape; i=i[int(c[0]*H):int(c[1]*H),int(c[2]*W):int(c[3]*W)]
    fundo=cv2.GaussianBlur(cv2.dilate(i,np.ones((15,15))),(0,0),25); t=np.clip((fundo-i)/fundo*1.9-.12,0,1)
    l=np.where((t>.35).sum(1)>t.shape[1]*.05)[0]; c=np.where((t>.35).sum(0)>t.shape[0]*.05)[0]; t=t[l[0]:l[-1],c[0]:c[-1]]
    return cv2.resize(t,(w,round(t.shape[0]*w/t.shape[1])),interpolation=cv2.INTER_AREA)
def jornal(s=1,forca=.55,cols='ab',ang=0,tom=(1.0,.885,.69),desce=0):
    p=papel(s,L,A,tom); W,H=L+320,A+380; t=np.zeros((H,W),'f4'); n=len(cols); g=46; cw=(W-60-(n-1)*g)//n
    for i,k in enumerate(cols):
        c=coluna(k,cw); y=-desce-i*90; x=30+i*(cw+g)
        while y<H:
            a=max(0,y); b=min(H,y+c.shape[0]); 
            if b>a: t[a:b,x:x+cw]=c[a-y:b-y]
            y+=c.shape[0]+40
        if i: t[:,x-g//2-1:x-g//2+2]=.75
    M=cv2.getRotationMatrix2D((W/2,H/2),ang,1); M[:,2]+=(L/2-W/2,A/2-H/2); t=cv2.warpAffine(t,M,(L,A),flags=cv2.INTER_AREA)
    t*=forca*(.65+.6*ruido(A,L,160,s+9)); return p*(1-t[...,None]*np.array([.80,.84,.86],'f4'))

def meiotom(i,p=7,f=.5,ang=.5):
    """mistura reticula de jornal na luminancia, guardando a cor"""
    g=cinza(i); h,w=g.shape; yy,xx=np.mgrid[0:h,0:w].astype('f4'); c,s=np.cos(ang),np.sin(ang)
    u=(xx*c+yy*s)*np.pi/p; v=(-xx*s+yy*c)*np.pi/p; r=(np.cos(u)*np.cos(v)+1)/2
    b=np.clip((g-(1-r)*.0-r*.92-.02)*3.2+.55,0,1); k=(g*(1-f)+(.10+.88*b)*f)/np.maximum(g,.04)
    o=i.copy(); o[...,:3]=np.clip(i[...,:3]*k[...,None],0,1); return o
def sepia(i,f=1.,cont=1.1,esc=(.13,.09,.06),cla=(.95,.89,.75)):
    g=np.clip((cinza(i)-.5)*cont+.5,0,1)[...,None]; e=np.array(esc,'f4')+(np.array(cla,'f4')-np.array(esc,'f4'))*g
    o=i.copy(); o[...,:3]=i[...,:3]*(1-f)+e*f; return o
def recorte(i,b=12,s=0,cor=(.97,.95,.90)):
    """borda branca de tesoura, um pouco irregular"""
    i=rgba(i); P=b+6; i=cv2.copyMakeBorder(i,P,P,P,P,cv2.BORDER_CONSTANT,value=(0,0,0,0)); a=i[...,3]
    m=(a>.5).astype('u1'); n,lb,st,_=cv2.connectedComponentsWithStats(m)
    for k in range(1,n):
        if st[k,4]<st[1:,4].max()*.02: m[lb==k]=0
    d=cv2.distanceTransform(1-m,cv2.DIST_L2,5)+ (ruido(*a.shape,60,s,2)-.5)*b*.8
    e=cv2.GaussianBlur(np.clip(b-d+.5,0,1),(0,0),.8); q=np.clip(cv2.GaussianBlur(a*m,(0,0),.6),0,1)[...,None]
    return np.dstack([i[...,:3]*q+np.array(cor,'f4')*(1-q),np.maximum(e,q[...,0])])
def cartao(i,b=22,s=0,rasga=True):
    """retangulo de papel com margem branca e borda rasgada"""
    h,w=i.shape[:2]; o=np.ones((h+2*b,w+2*b,3),'f4')*np.array([.95,.92,.84],'f4'); o*=.95+.1*ruido(h+2*b,w+2*b,6,s,2)[...,None]; o[b:b+h,b:b+w]=i[...,:3]
    H,W=o.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype('f4'); d=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy))
    a=np.clip(d-(ruido(H,W,34,s+3,4)*b*.9 if rasga else 1),0,1); return np.dstack([np.clip(o,0,1),a])
def caixa(i,c=.5):
    ys,xs=np.where(i[...,3]>c); return i[ys.min():ys.max()+1,xs.min():xs.max()+1]
def area(i,y0,y1,x0,x1): return i[int(y0):int(y1),int(x0):int(x1)]
def guache(w,h,cor=(.60,.10,.08),s=5,raio=8):
    """cartão pintado"""
    return cartao(np.clip(np.ones((h,w,3),'f4')*np.array(cor,'f4')*(.85+.3*ruido(h,w,10,s,4))[...,None],0,1),raio,s+8)
def gira(i,ang,esc=1.):
    h,w=i.shape[:2]; c,s=abs(np.cos(np.radians(ang))),abs(np.sin(np.radians(ang))); W,H=int((w*c+h*s)*esc)+4,int((w*s+h*c)*esc)+4
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,esc); M[:,2]+=(W/2-w/2,H/2-h/2); q=i.copy(); q[...,:3]*=q[...,3:]
    q=cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_AREA if esc<.7 else cv2.INTER_CUBIC); q=np.clip(q,0,1); q[...,:3]/=np.maximum(q[...,3:],1e-3); return np.clip(q,0,1)
def cola(t,i,cx,cy,som=(10,16,18,.45),modo=None):
    """cola centrado em cx,cy com sombra suave"""
    i=rgba(i); h,w=i.shape[:2]; x,y=round(cx-w/2),round(cy-h/2)
    def area(a,x,y):
        h,w=a.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(t.shape[1],x+w),min(t.shape[0],y+h)
        return None if x1<=x0 or y1<=y0 else (slice(y0,y1),slice(x0,x1)),(slice(y0-y,y1-y),slice(x0-x,x1-x))
    if som:
        dx,dy,r,f=som; P=3*r; s=cv2.GaussianBlur(cv2.copyMakeBorder(i[...,3],P,P,P,P,cv2.BORDER_CONSTANT),(0,0),r); q=area(s,x+dx-P,y+dy-P)
        if q[0]: t[q[0]]*=1-f*s[q[1]][...,None]*np.array([.9,.95,1],'f4')
    q=area(i,x,y)
    if q[0]: a=i[q[1]][...,3:]; c=i[q[1]][...,:3]; t[q[0]]=t[q[0]]*(1-a)+(t[q[0]]*c if modo=='mult' else c)*a
    return t
def texto(s,px,cor=TINTA,fonte=FELL,esp=0,gasto=.35,seed=3):
    f=ImageFont.truetype(fonte,px); ls=s.split('\n'); d=ImageDraw.Draw(Image.new('L',(9,9))); bb=[d.textbbox((0,0),l,font=f) for l in ls]
    lh=int(px*(1.02+esp)); W=max(b[2]-b[0] for b in bb)+40; H=lh*len(ls)+int(px*.5); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
    for k,(l,b) in enumerate(zip(ls,bb)): d.text(((W-(b[2]-b[0]))/2-b[0],k*lh+px*.08),l,font=f,fill=255)
    a=np.asarray(im,'f4')/255; a=a*(1-min(gasto,.07)*np.clip((ruido(H,W,7,seed,2)-.52)*5,0,1)); return np.dstack([np.ones((H,W,3),'f4')*np.array(cor,'f4')/255,a])
def tira(s,px,cor=TINTA,fundo=(.95,.91,.80),ang=-2,fonte=FELL,seed=5,mx=44,my=12,esp=0):
    t=texto(s,px,cor,fonte,esp); a=t[...,3]>.2; ys,xs=np.where(a); t=t[ys.min():ys.max()+1,xs.min():xs.max()+1]; h,w=t.shape[:2]; H,W=h+2*my+26,w+2*mx
    b=np.ones((H,W,3),'f4')*np.array(fundo,'f4')*(.93+.13*ruido(H,W,8,seed,3))[...,None]; yy,xx=np.mgrid[0:H,0:W].astype('f4')
    r=ruido(H,W,26,seed+1,4); d=np.minimum(np.minimum(xx*.8,(W-1-xx)*.8),np.minimum(yy,H-1-yy)*1.6); al=np.clip(d-r*13,0,1)
    o=np.dstack([np.clip(b,0,1),al]); cola(o[...,:3],t,W/2,H/2,None); return gira(o,ang)
def final(t,s=77):
    t=t*(.975+.05*np.random.default_rng(s).random((A,L,1)).astype('f4')); yy,xx=np.mgrid[0:A,0:L].astype('f4'); v=((xx/L-.5)**2*1.1+(yy/A-.5)**2)*.55
    return np.clip(t*(1-v[...,None]),0,1)
def salva(t,n): cv2.imwrite(str(D/'quadros'/f'{n}.jpg'),cv2.cvtColor((final(t)*255).round().astype('u1'),cv2.COLOR_RGB2BGR),[1,94]); print(n,flush=True)
