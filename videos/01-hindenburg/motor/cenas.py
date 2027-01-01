import film as f
from film import *
INK=(.07,.12,.2); CRE=(.80,.91,.98)
# tempos-chave
tB=s_('b')+.15; tC0=e_('b')-.25; tC1=s_('c')+1.0
tD0=s_('d')-.45; tD1=w_('d','cabines')-.1
tE0=s_('e')-.55; tE1=s_('e')+.95
tF=s_('f')-.75; tG=e_('g')+.75; tH=s_('h')-.75; tG2=1e9; tE2=w_('h','esqueleto')-.95; tI=s_('i')-.9
tJ0=s_('j')-.7; tJ1=s_('j')+.7; tK0=s_('k')-.55; tK1=s_('k')+1.0
SPK=w_('j','maçaneta')+.12
KF=[(0,(430,620,1.55)),(2.3,(540,960,1.)),(tC0,(540,935,1.)),(tC1,(560,-1700,1.)),(tD0,(620,-1700,1.)),(tD1,(1950,-1745,1.)),(tE0,(1965,-1735,1.03)),(tE1,(3300,-1700,1.)),
    (tF+2,(3300,-1690,1.03)),(tI,(5000,960,1.06)),(tJ0,(5000,985,1.)),(tJ1,(6300,960,1.)),(tK0,(6300,960,1.04)),(tK1,(6300,-500,1.)),(DUR,(6390,-580,1.))]
def cam(t):
    for (a,p),(b,q) in zip(KF[:-1],KF[1:]):
        if t<=b:
            u=ease(a,b,t); return Cam(*[lerp(x,y,u) for x,y in zip(p,q)])
    return Cam(*KF[-1][1])
# ---- gente: duas camadas prontas
def _gente():
    r=np.random.default_rng(8); n=97; viv=np.zeros(n,bool); viv[r.permutation(n)[:62]]=True; L=[np.full((1400,1080,3),255,'u1') for _ in'ab']; T=np.full((1400,1080),255,'u1'); k=.66
    for i in range(n):
        ro,co=divmod(i,11); off=44 if ro==8 else 0; x=int(58+co*88+off+r.uniform(-5,5)); y=int(8+ro*148+r.uniform(-4,4)); im,tm=des(f'g{r.integers(8)}'); im=cv2.resize(im,None,fx=k,fy=k,interpolation=3); tm=cv2.resize(tm,(im.shape[1],im.shape[0]),interpolation=1)
        h,w=im.shape[:2]; A=L[0 if viv[i] else 1][y:y+h,x:x+w]; np.minimum(A,im,out=A); Q=T[y:y+h,x:x+w]; np.minimum(Q,(i/n*215+tm/255*36).astype('u1'),out=Q)
    D['vivos']=(L[0],T); D['mortos']=(L[1],T)
_gente()
def parte(n,nome,fn):
    im,tm=des(n); im=im.copy(); fn(im); D[nome]=(im,tm)
def _mar(a): v=ss(2600,1750,np.arange(2600,dtype='f4'))[None,:,None]; a[:]=(255-(255-a.astype('f4'))*v).astype('u1')
parte('mar1','mar1',_mar); parte('mar2','mar2',_mar)
parte('mao','dedo',lambda a:a.__setitem__((slice(None),slice(735,None)),255)); parte('mao','trinco',lambda a:a.__setitem__((slice(None),slice(0,735)),255))
def storm(t):
    """foto real da tarde do pouso, saindo de uma aguada de nanquim"""
    u=t-tF; q=ease(s_('f'),tG+.8,t); z=lerp(1.72,2.05,q); cx,cy=lerp(400,425,q),lerp(330,210,q); g=photo('land'); M=np.float32([[z,0,W/2-cx*z],[0,z,H*.5-cy*z]])
    p=cv2.warpAffine(g,M,(W,H),flags=2,borderMode=cv2.BORDER_REPLICATE); p=np.clip(p,0,1); y0,y1=M[1,2],M[1,2]+g.shape[0]*z
    n=up(nz(N1,1.1,u*9,40)*.65+nz(N2,1.3,-u*14,300)*.35); ed=(n-.5)*300; k=ss(y0+30,y0+300,YY+ed)*(1-ss(y1-240,y1-10,YY+ed*.7)); ceu=.05+.40*ss(.25,.85,n)*(1-.55*ss(y1-260,y1+120,YY))
    a=ceu*(1-k)+(p*.80*(.9+.12*n))*k; F=a[...,None]*np.array([.92,.93,.90],'f4'); rel=max(0,math.exp(-((t-s_('f')-1.5)/.07)**2),.8*math.exp(-((t-s_('f')-1.72)/.09)**2),.9*math.exp(-((t-w_('f','tempestade')-.1)/.1)**2)); F=F*(1+rel*.6*(.4+n)[...,None])
    chuva(F,t,1-ss(w_('f','finalmente'),w_('f','desce')+.6,t)*.65); return F,(W/2+(468-cx)*z,H*.5+(138-cy)*z)
def crash(t):
    u=t-tG; f.GR=0; q=1-(1-cl(u/4.2))**2.2; return foto('crash',lerp(1660,1290,q),lerp(700,985,q),lerp(1.55,.965,q),t,1,con=1.12,dis=34)
def crash1(t):
    u=t-tG2; return foto('crash1',lerp(1250,1750,ease(0,3.4,u)),lerp(1000,1030,u/3),lerp(1.0,1.02,u/3),t,1,con=1.1,dis=34)
def wreck(t):
    u=t-tH; z=lerp(2.55,2.25,ease(0,4,u)); return foto('wreck',lerp(1000,640,ease(-.3,4.4,u)),872/2,z,t,.9,con=1.05,dis=16)
def aerea(t):
    q=ease(tE2-.4,tI+1.6,t); return foto('aerea',lerp(600,505,q),lerp(560,715,q),lerp(1.72,1.345,q),t,0,con=1.05)
def fumaca(t,a,b,A,B):
    m=up(nz(N1,.9,0,-t*60)*.6+nz(N3,1.3,50,-t*120)*.4); m=ss(0,1,(ease(a,b,t)*1.5-m)/.5)[...,None]; return A*(1-m)+B*m+(m*(1-m))*np.array([.06,.22,.5],'f4')*.6
def frame(t):
    c=cam(t); F=None
    full=tG+1.7<t<tI        # só fotos em tela cheia
    if not full and not (tF+1.9<t<tI):
        F=paper(c); base=F.copy() if t<tC1 else None
        # A: o desenho
        if t<tC1:
            R=np.ones_like(F); draw(R,c,'navio',0,0,q=.10+.9*cl(t/2.5)**.85)
            bq=ease(tB,e_('b')-.15,t)
            if bq>0:
                yw=(YY-H/2)/c.z+c.y; n=up(nz(N3,1.5,0,-t*40)); fr=lerp(1900,90,bq); d=(yw+(n-.5)*210-fr)/1.; keep=1-ss(-6,10,d); ink=1-R.min(2); R=1-(1-R)*keep[...,None]
                corpo=ss(.0,1.,cv2.GaussianBlur(ink[::4,::4],(0,0),7)*2.6).repeat(4,0).repeat(4,1); quei=corpo*(1-keep)*np.exp(-np.maximum(d,0)/520)*.55; R*=1-quei[...,None]*np.array([.9,.72,.5],'f4')
            draw(R,c,'cota',0,0,q=ss(.9,1.9,t),al=1-ss(tB,tB+.8,t)); draw(R,c,'jumbos',0,0,q=cl((t-w_('a','três')+.1)/1.35),al=1-ss(tB+.5,e_('b')-.3,t)); F*=R
            text(F,'245 m',118,960,58,t,1.35,tB,'belle',cam=c)
            if 0<bq<1:
                e=np.exp(-((d+2)/15)**2)*corpo*(.9+1.3*n)+np.exp(-np.abs(d)/80)*corpo*.6; F+=(e*min(1,bq*9)*min(1,(1-bq)*9))[...,None]*np.array([.10,.50,1.3],'f4'); embers(F,t,60,4,min(1,bq*6)*min(1,(1-bq)*5),box=(250,650,0,(lerp(1900,90,bq)-c.y)*c.z+H/2),up_=190)
            text(F,'pouco mais de',560,1060,62,t,w_('b','pouco'),tC0+.35,'belle',cam=c); text(F,'30 segundos',560,1185,128,t,w_('b','trinta'),tC0+.45,cam=c)
        # C: céu, mar, o dirigível real
        if tC0<t<tE1:
            m=t-tC0
            for n,x,y,k,pr in(('nuv1',-180,-2420,1.,.94),('nuv2',640,-1390,1.,1.),('nuv1',1100,-1560,.8,.97),('nuv2',-260,-1500,.8,.95)): draw(F,c,n,x+m*-9+(c.x*pr-c.x)*-1,y,k,q=cl((t-tC0-.3)/1.2))
            b=math.sin(t*1.1)*7
            for n,y,v,k in(('mar1',-1230,14,1.),('mar2',-1060,26,1.15)): draw(F,c,n,-820-m*v+14*math.sin(t*.9+k),y+b*k,k,q=cl((t-tC0-.1)/1.3)*1.0)
        if tC0+.3<t<tD1+.9:
            k=.92; u=t-tC1; xs=lerp(-1750,-120,ease(tC0+.5,tC1+1.1,t))+max(0,t-tC1)*16; fuga=ease(tD0,tD1+.9,t); y=-1890+9*math.sin(t*1.2)-fuga*820
            navio(F,c.M(xs+fuga*3100,y,k,-1.5+1.0*math.sin(t*.8)-fuga*9),sombra=.16)
            if t<tD1+.5: text(F,'Hindenburg',560,-2230,176,t,w_('c','hindenburg')-.1,tD0+.1,cam=c,d=.9)
        # D: por dentro
        if tD0<t<tE1:
            for n,y,wd,lb in(('cabine',-2500,'cabines','cabines'),('mesa',-1965,'restaurante','restaurante'),('piano',-1425,'piano','um piano')):
                t0=w_('d',wd)-.25; draw(F,c,n,1575,y,.84,q=cl((t-t0)/1.15)); 
                text(F,lb,{'cabine':2215,'mesa':1950,'piano':2350}[n],y+{'cabine':22,'mesa':535,'piano':40}[n],66,t,t0+.3,99,'belle',cam=c,d=.6)
        # E: o problema
        if tE0<t<tF+2:
            a=ease(tE0+.1,tE1+.35,t); k=1.13; rot=lerp(-25,-90,a); L=1531*k; r_=math.radians(rot); mx,my=765*k,150*k
            px=lerp(2700,3120,a)-(mx*math.cos(r_)-my*math.sin(r_)); py=lerp(-900,-1690,a)+5*math.sin(t*1.2)-(mx*math.sin(r_)+my*math.cos(r_)); M=c.M(px,py,k,rot)
            rx=ease(w_('e','escondia')+.1,w_('e','duzentos')+.25,t); cf=(t-w_('e','duzentos'))/max(.5,w_('e','hidrogênio')+.25-w_('e','duzentos'))
            pul=1+.10*math.sin(t*5); fs=w_('e','faísca'); pul*=1+.25*ss(fs,fs+.3,t)
            navio(F,M,raio=(lambda u:ss(0,1,(rx*1750-u)/90)) if rx>0 else None,cel=(lambda i:cl(cf*17-i+1)*pul*.95) if cf>0 else None,t=t,sombra=.16)
            text(F,'200 milhões',3572,-1960,92,t,w_('e','duzentos'),tF+.5,cam=c); text(F,'de litros de',3572,-1855,62,t,w_('e','litros'),tF+.5,'belle',cam=c); text(F,'hidrogênio',3572,-1745,106,t,w_('e','hidrogênio')-.05,tF+.5,cam=c,col=(.10,.16,.58))
            if t>fs: P=M@np.array([1330*0+330,150,1]); fagulha(F,P[0],P[1],t,(1-ss(fs+.5,fs+1,t))*ss(fs,fs+.06,t)*.9,1.1)
        # I: as pessoas
        if tI-.1<t<tJ1:
            q=cl((t-s_('i')-.05)/2.2); g=ss(w_('i','sessenta')-.1,w_('i','sessenta')+.9,t); xo,yo=5000-540,960-510
            if g>0: n=up(nz(N1,.9,0,0)); hl=g*(1-ease(tJ0,tJ1-.15,t))*np.exp(-(((XX-W/2-(5000-c.x)*c.z)/470)**4+((YY-1080)/720)**4))*(.45+.5*n); F*=1-hl[...,None]*np.array([.34,.11,-.03],'f4')
            draw(F,c,'mortos',xo,yo,q=q,al=1-.84*g); draw(F,c,'vivos',xo,yo,q=q)
            text(F,'97 pessoas',5000,310,138,t,w_('i','noventa'),w_('i','sessenta')-.5,cam=c); text(F,'62 sobreviveram',5000,310,138,t,w_('i','sessenta')+.05,99,cam=c,col=(.10,.16,.50))
        # J: o choque
        if tJ0<t<tK1:
            a=ease(s_('j')+1.2,SPK,t); rc=math.exp(-max(0,t-SPK)*5)*ss(SPK,SPK+.05,t)*-46 - 40*ss(SPK+.1,SPK+.9,t); dx=lerp(-330,55,a)+rc+4*math.sin(t*2); q=cl((t-tJ0-.35)/1.8)
            draw(F,c,'trinco',5760,560,q=q*1.0); draw(F,c,'dedo',5760+dx,560+3*math.sin(t*1.7),q=q)
            text(F,'eletricidade estática',6300,420,112,t,w_('j','eletricidade')-.05,tK0+.2,cam=c)
            text(F,'causa: nunca provada',6300,1500,70,t,w_('j','causa'),tK0+.2,'belle',cam=c)
            z=max(0,ss(SPK-.10,SPK+.08,t)*(1-ss(SPK+.35,SPK+.75,t))); X,Y=(5760+742-c.x)*c.z+W/2,(560+369-c.y)*c.z+H/2
            if z>0: F*=1-.34*z; fagulha(F,X,Y,t,z*.85,1.25)
        # K: adeus
        if t>tK0:
            u=t-tK0; fd=ease(DUR-2.3,DUR-.3,t); x0=5765+u*20; y0=-850-u*20
            for n,x,y,k in(('nuv1',5700,-1060,1.,),('nuv2',6330,-420,1.),('nuv1',5560,60-330,.85)): draw(F,c,n,x-u*13,y,k,q=cl((t-tK0-.3)/1.3),al=1-ease(DUR-1.6,DUR-.1,t))
            R=np.ones_like(F); draw(R,c,'navio2',x0,y0,.67,q=1,rot=-3+math.sin(t)); 
            if fd>0: n=up(nz(N3,1.5,0,0)); fr=lerp(-260,1400,fd); R=1-(1-R)*ss(-50,90,XX+(n-.5)*260-fr)[...,None]
            F*=R
        F*=VIG[...,None]; dust(F,t,.05)
    # ---- aguada de tempestade tomando a folha
    if tF<t<tG+1.75:
        St,P=storm(t); q=ease(tF,tF+1.9,t)
        if q<1 and F is not None: m,e=bleed(q,760,-60,t,2050); F=F*(1-m[...,None])+St*m[...,None]; F*=1-(e*.5*(1-m))[...,None]
        else: F=St
        text(F,'6 de maio de',540,235,70,t,s_('f')-.05,w_('f','tempestade'),'belle',CRE,dark=.3); text(F,'1937',540,370,200,t,w_('f','mil'),w_('f','tempestade')+.1,col=CRE,dark=.3)
        g=w_('g','então')-.0; z=ss(g,g+.08,t)*(.55+.45*math.sin(t*31)**2)*(1+1.6*ss(tG-.2,tG,t))
        if t>g: F*=1-.28*ss(g,g+.5,t); fagulha(F,P[0],P[1],t,z*.85,lerp(.55,1.1,ss(g,tG,t)))
        if t>tG: b,fl=burn(ease(tG-.25,tG+1.5,t)*1.02,P[0],P[1],t); F=queima(F,crash(t),b,fl)
    elif tG+1.75<=t<tI+1.9:
        if t<tH+1.35: F=crash(t)
        if t>tG2 and t<tH+1.3:
            B=crash1(t)
            if F is None: F=B
            else: m=up(nz(N1,.9,0,-t*60)*.6+nz(N3,1.3,50,-t*120)*.4); m=ss(0,1,(ease(tG2,tG2+1.05,t)*1.5-m)/.5)[...,None]; F=F*(1-m)+B*m+(m*(1-m))*np.array([.1,.45,1.],'f4')*.7
        if t>tH:
            B=wreck(t) if t<tE2+1.1 else None; q=ease(tH,tH+1.3,t)
            if t>tE2: B=aerea(t) if B is None else fumaca(t,tE2,tE2+1.1,B,aerea(t))
            if t>tI:       # a foto vira desenho, o desenho vira papel
                g=B.mean(2); bl=up(cv2.GaussianBlur(g[::2,::2],(0,0),11)); sk=np.clip((g+.07)/(bl+.07),0,1)**2.4*(.52+.48*ss(.0,.20,cv2.GaussianBlur(g,(0,0),3))); pp=paper(c); a=ease(tI,tI+1.0,t); z=1-ease(tI+.55,tI+1.75,t); esb=pp*(1-(1-sk[...,None])*np.array([.86,.78,.66],'f4')*z)
                n=up(nz(N1,1.,20,70)); m=ss(0,1,(a*1.45-n)/.45)[...,None]; G=F if F is not None and t>tI else None; B=B*(1-m)+esb*VIG[...,None]*m
                if F is not None and t>s_('i')-.1: B=B*(F/np.maximum(pp*VIG[...,None],.02)).clip(0,1.02)
                F=B
            elif q<1: f_,fl=burn(q*1.02,620,1500,t,seed=2); F=queima(F,B,f_,fl)
            else: F=B
        k=1-ss(tE2,tE2+.9,t); embers(F,t,90,9,k,up_=170); F*=(1-(1-VIG)*k*.7)[...,None]
    g=np.random.default_rng(int(t*FPS)).integers(0,900,2); F=F+((GRAO[g[0]:g[0]+H,g[1]:g[1]+W])[...,None]); return F
GRAO=cv2.GaussianBlur(np.random.default_rng(0).normal(0,1,(H+900,W+900)).astype('f4'),(0,0),.8)*.022
def final(t):
    F=frame(t); F=np.where(F>.82,.82+.18*np.tanh((F-.82)/.18),F); return (np.clip(F,0,1)*255).round().astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='folha':
        ts=[float(x) for x in sys.argv[3:]]; z=[]
        for t in ts: im=cv2.resize(final(t),(360,640),interpolation=3); cv2.putText(im,f'{t:.1f}',(8,24),0,.7,(0,0,0),4); cv2.putText(im,f'{t:.1f}',(8,24),0,.7,(255,255,255),2); z.append(im)
        cv2.imwrite(sys.argv[2],np.hstack(z))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf',sys.argv[4] if len(sys.argv)>4 else '14','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(final(i/FPS).tobytes())
        p.stdin.close(); p.wait()
