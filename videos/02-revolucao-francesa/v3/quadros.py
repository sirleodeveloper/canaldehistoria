"""Quadros parados da v3 (colagem 2D). uso: python3 quadros.py [nomes...]"""
from base import *
import sys
V2=str(D.parent/'arte')+'/'; REC=str(D/'rec')+'/'
def caixa(i,c=.5):
    ys,xs=np.where(i[...,3]>c); return i[ys.min():ys.max()+1,xs.min():xs.max()+1]
def area(i,y0,y1,x0,x1): return i[int(y0):int(y1),int(x0):int(x1)]

# ---------- 1 mapa
def mapa(x0,x1,y0,y1,w,fora=.50):
    """trecho do mapa de 1806 em jornal; canal vermelho apaga as fitas laranja das dobras"""
    m=area(ler('mapa.jpg'),y0,y1,x0,x1); k=area(ler('franca.png')[...,:1],y0/2,y1/2,x0/2,x1/2)
    m=tam(m,w=w); h=m.shape[0]; k=cv2.resize(k[...,0] if k.ndim==3 else k,(w,h)); k=cv2.GaussianBlur(k,(0,0),1.5)
    g=np.clip((m[...,0]-.25)/.66,0,1)**1.25; f=np.array([.16,.12,.09])+(np.array([.97,.90,.72])-np.array([.16,.12,.09]))*g[...,None]
    o=f*(fora+(1-fora)*k[...,None]); gg=(f@np.array([.3,.59,.11]))[...,None]; o=o*(.45+.55*k[...,None])+gg*fora*1.05*np.array([.95,.93,.88])*(.55*(1-k[...,None]))
    o=meiotom(o.astype('f4'),5,.28*1.0); c,_=cv2.findContours((k>.5).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    t=np.zeros((h,w),'u1'); cv2.drawContours(t,c,-1,255,max(4,w//190),cv2.LINE_AA); t[:8]=t[-8:]=0; t[:,:8]=t[:,-8:]=0; t=t.astype('f4')/255*(.7+.5*ruido(h,w,14,4,2))
    t=np.clip(t,0,1)[...,None]*.92; return (o*(1-t)+np.array(VERM)/255*t).astype('f4')
def pincelada(w,h,s=1,cor=(178,26,22)):
    """mancha de guache feita de passadas de pincel"""
    r=np.random.default_rng(s); a=np.zeros((h,w),'f4'); n=7
    for i in range(n):
        y=h*(.18+.64*i/(n-1)); m=np.sin(np.pi*(i+.8)/(n+.6)); x0,x1=w*(.5-.44*m+r.uniform(-.03,.03)),w*(.5+.44*m+r.uniform(-.03,.03)); e=h*.075
        for j in range(46):
            d=(j/45-.5)*2; yy=y+d*e+r.normal(0,1); f=r.uniform(.55,1); p=np.array([[x,yy+np.sin(x/w*3+i)*h*.02] for x in np.linspace(x0+abs(d)*18+r.uniform(0,26),x1-abs(d)*18-r.uniform(0,40),18)])
            b=np.zeros_like(a); cv2.polylines(b,[np.int32(p*8)],False,f,2,cv2.LINE_AA,3); a=np.maximum(a,b)
    a=np.clip(cv2.GaussianBlur(a,(0,0),1.1)*1.25,0,1)*(.80+.25*ruido(h,w,9,s,2)); c=np.ones((h,w,3),'f4')*np.array(cor,'f4')/255*(.86+.28*ruido(h,w,16,s+4,3))[...,None]
    return np.dstack([np.clip(c,0,1),np.clip(a,0,1)])
def q1a():
    t=jornal(11,.62,'ab',-1.2,desce=420); m=cartao(mapa(40,3420,230,3464,1000),20,2); cola(t,gira(m,1.2),540,900)
    cola(t,tira('França',150,ang=-3,mx=64),540,300); salva(t,'01a-mapa-franca')
def q1b():
    t=jornal(12,.5,'ef',2); z=mapa(1180,2520,300,2340,1180,.6); cola(t,gira(cartao(z,20,3),-1.5),540,940)
    k=1180/1340; x,y=540+(1850-1850)*k,940+(1166-1320)*k; cola(t,pincelada(430,370,4),x,y,None); cola(t,texto('Paris',150,CREME,gasto=.15),x+4,y+2,None)
    salva(t,'01b-paris-pintada')
def q1c():
    t=jornal(12,.5,'ef',2); z=mapa(1180,2520,300,2340,1180,.6); z=cv2.GaussianBlur(z,(0,0),3)*.82; cola(t,gira(cartao(z,20,3),-1.5),540,940)
    k=1180/1340; cola(t,pincelada(430,370,4),540,940+(1166-1320)*k,None)
    b=papel(44,900,620,(.97,.90,.75)); c=cartao(b,14,8); cola(t,gira(c,-2.5),540,930,(14,24,26,.55))
    cola(t,gira(texto('julho de',92,TINTA),-2.5),532,775,None); cola(t,gira(texto('1789',330,(158,28,24),gasto=.25),-2.5),548,975,None); salva(t,'01c-data-1789')

# ---------- 2 balanca
def moeda_deitada(w,s=0,ach=.34):
    m=tam(ler(V2+'moeda.png'),w=w); m=gira(m,s*67%360); m=tam(caixa(m),w=w); h=int(w*ach); f=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA); e=max(4,w//15); o=np.zeros((h+e,w,4),'f4')
    b=f.copy(); b[...,:3]=np.array([.42,.28,.08]); l=(.55+.55*np.sin(np.arange(w)/w*np.pi))[None,:,None]
    for k in range(e,0,-1):
        q=b.copy(); q[...,:3]*=l*(1.25 if k%3 else .8); a=q[...,3:]; o[k:k+h]=o[k:k+h]*(1-a)+q*a
    a=f[...,3:]; o[:h]=o[:h]*(1-a)+f*a; o[...,3]=np.clip(o[...,3],0,1); return o
def quente(i,k=1.):
    o=i.copy(); o[...,:3]=np.clip(i[...,:3]*np.array([1.05,.98,.86])*k,0,1); return o
def q2():
    t=jornal(21,.5,'ac',-2); b=np.ones((900,1010,3),'f4')*np.array([.66,.17,.13],'f4')*(.86+.28*ruido(900,1010,10,5,4))[...,None]; cola(t,gira(cartao(np.clip(b,0,1),6,31),2),540,1010)
    i=ler(REC+'balanca.png'); i[...,3]=np.clip(i[...,3]*1.15-.06,0,1); i=caixa(i); i=tam(i,w=980); H,W=i.shape[:2]; X,Y=540-W/2,1010-H/2+20
    # prato: centros medidos na foto
    pe=(X+W*.192,Y+H*.895); pd=(X+W*.808,Y+H*.89)
    cola(t,recorte(quente(i,1.12),9,2),540,Y+H/2)
    r=np.random.default_rng(8); base=pe[1]-8; col=[(-62,15),(0,21),(60,17),(-104,8),(-34,17),(30,18),(100,10),(-74,7),(-6,10),(56,8),(92,3),(-40,4),(22,3)]
    for j,(dx,n) in enumerate(col):
        y=base+(-10 if j<3 else 2 if j<7 else 12 if j<11 else 20)
        for k in range(n): cola(t,quente(moeda_deitada(88,j*13+k*5),1.15),pe[0]+dx+r.normal(0,3),y-k*12,(2,4,4,.35))
    p=caixa(ler(REC+'pao.png')); n,l,s,_=cv2.connectedComponentsWithStats((p[...,3]>.5).astype('u1')); p=tam(p,w=330)
    cola(t,quente(recorte(p,7,4),1.12),pd[0],pd[1]-p.shape[0]/2+6,(4,8,8,.4))
    for(x,y,a,w)in((pe[0]-30,Y+150,25,120),(pe[0]+70,Y-60,-30,135),(pe[0]-90,Y-170,60,150)): cola(t,gira(recorte(quente(tam(ler(V2+'moeda.png'),w=w),1.1),7,1),a),x,y)
    cola(t,tira('um pão',118,ang=3),735,385); cola(t,tira('um dia de trabalho',76,CREME,(.16,.12,.10),-2),540,1590); salva(t,'02-balanca-pao')

# ---------- 3 moeda e rei
def q3a():
    t=jornal(31,.6,'dc',1.5); m=ler(V2+'moeda.png')
    for x,y,w,a in((170,330,200,40),(905,1560,240,-60),(150,1610,170,100),(930,300,150,15)): cola(t,gira(recorte(quente(tam(m,w=w)),9,2),a),x,y)
    g=quente(tam(m,w=980),1.06)
    for k,(dy,f) in enumerate(((-250,.16),(-165,.24),(-85,.34))):
        q=gira(g,-14+k*3); q=q.copy(); q[...,3]*=f; cola(t,q,540,960+dy,None)
    cola(t,gira(recorte(g,16,3),-5),540,985,(26,44,40,.6)); salva(t,'03a-moeda-cai')
def q3b():
    t=jornal(31,.6,'dc',1.5); cola(t,gira(recorte(tam(ler(V2+'medalhao.png'),w=1010),16,3),-1.5),540,900,(26,44,40,.6)); cola(t,tira('Luís XVI',140,ang=-3,mx=60),540,1520); salva(t,'03b-moeda-vira-rei')

# ---------- 4 mao assinando
def mao():
    i=ler('mao.jpg'); E=4; h,w=i.shape[:2]; P=lambda l:np.int32([((200+x/3.5)*E,(190+y/3.5)*E) for x,y in l])
    pena=[(180,160),(190,122),(235,135),(300,180),(355,190),(440,255),(490,305),(560,325),(630,380),(690,415),(760,490),(805,545),(818,540),(836,590),(880,640),(935,692),(930,720),(870,690),(832,650),(780,640),(700,590),(630,588),(575,550),(560,515),(525,500),(480,445),(400,400),(365,350),(305,325),(250,270),(205,215)]
    punho=[(455,725),(500,690),(560,655),(640,640),(700,618),(735,625),(735,648),(800,655),(880,682),(940,692),(1000,722),(1060,775),(1120,840),(1172,905),(1183,960),(1215,985),(1268,1072),(1240,1062),(1205,1040),(1180,1060),(1130,1050),(1050,1030),(960,1042),(890,1065),(770,1078),(680,1080),(632,1078),(632,1120),(610,1160),(540,1183),(480,1172),(440,1180),(415,1150),(370,1150),(325,1120),(322,1080),(332,1035),(298,1010),(302,985),(350,930),(385,890),(405,830),(430,770)]
    g=cv2.resize(i,(w*E,h*E),interpolation=cv2.INTER_LANCZOS4); a=np.zeros(g.shape[:2],'u1'); cv2.fillPoly(a,[P(pena)],255,cv2.LINE_AA); cv2.fillPoly(a,[P(punho)],255,cv2.LINE_AA)
    g=np.clip(g,0,1); g=np.clip(g+.35*(g-cv2.GaussianBlur(g,(0,0),5)),0,1); g=np.clip(g**.82*1.06,0,1); return caixa(np.dstack([g,cv2.GaussianBlur(a.astype('f4')/255,(0,0),1.2)]),.3)
def decreto(w=1000,h=1500):
    d=papel(61,w,h,(.96,.89,.74)); 
    cola(d,texto('Versalhes, 11 de julho de 1789',66,fonte=BELLE,gasto=.1),w/2,170,None); cola(d,texto('Necker',250,gasto=.2),w/2,400,None); cola(d,texto('está demitido',130,VERM,BELLE,gasto=.1),w/2,610,None); return d
def assinatura(px=190): return texto('Louis',px,(30,24,40),BELLE,gasto=.05)
def q4(ret=False):
    t=jornal(41,.5,'bf',-2); cola(t,gira(cartao(decreto(),14,6,True),-3),520,880,(16,26,26,.5)); cola(t,gira(assinatura(),-5),375,1085,None)
    m=gira(mao(),180); m=gira(m,-8); m=tam(caixa(m),w=800); hh,ww=m.shape[:2]
    # ponta da pena = pixel mais a esquerda do recorte
    ys,xs=np.where(m[...,3]>.5); j=xs.argmin(); px,py=xs[j],ys[j]; cx,cy=505-px+ww/2,1118-py+hh/2
    mg=np.zeros((A,L,4),'f4'); mg[...,:3]=np.array([.20,.13,.10])*(.8+.4*ruido(A,L,7,9,3))[...,None]; M=np.zeros((A,L),'u1')
    bx,by=cx-ww/2,cy-hh/2; return_=(bx,by,ww,hh)
    cv2.fillPoly(M,[np.int32([(bx+ww*.80,by+hh*.10),(bx+ww*.78,by+hh*.50),(1180,by+hh*.95),(1180,by-hh*.12)])],255,cv2.LINE_AA); mg[...,3]=cv2.GaussianBlur(M.astype('f4')/255,(0,0),1)
    cola(t,recorte(mg,12,3),540,A/2); cola(t,recorte(m,11,5),cx,cy,(14,24,20,.5))
    if ret: return t
    salva(t,'04-rei-assina-demissao')

# ---------- 5 rachadura
def q5a():
    t=q4(True); r=np.random.default_rng(5); cx,cy=470,1060; out=np.zeros_like(t)+np.array([.42,.05,.04],'f4')*(.7+.6*ruido(A,L,40,3))[...,None]
    n=15; an=np.sort(np.linspace(0,2*np.pi,n,endpoint=False)+r.uniform(-.16,.16,n)); R=[0,150,390,760,1500]; J=np.array([[(cx+rr*(1+r.uniform(-.16,.16))*np.cos(a+r.uniform(-.07,.07)),cy+rr*(1+r.uniform(-.16,.16))*np.sin(a+r.uniform(-.07,.07))) for a in an] for rr in R])
    for k in range(len(R)-1):
        for i in range(n):
            p=np.array([J[k,i],J[k+1,i],J[k+1,(i+1)%n],J[k,(i+1)%n]]); c=p.mean(0); v=(c-(cx,cy)); v/=np.linalg.norm(v)+1e-6; g=(9+9*k)*r.uniform(.6,1.3); M=cv2.getRotationMatrix2D(tuple(map(float,c)),r.normal(0,1.5+.7*k),1); M[:,2]+=v*g
            m=np.zeros((A,L),'u1'); cv2.fillPoly(m,[np.int32(p*16)],255,cv2.LINE_AA,4); q=np.dstack([t*(1+r.normal(0,.07)),m.astype('f4')/255]); q[...,:3]*=q[...,3:]; q=cv2.warpAffine(q,M,(L,A),flags=cv2.INTER_LINEAR); a=q[...,3:]
            s=cv2.GaussianBlur(cv2.warpAffine(a[...,0],np.float32([[1,0,7],[0,1,12]]),(L,A)),(0,0),9)[...,None]; out=out*(1-.55*s); 
            b=np.clip(a[...,0]-cv2.erode(a[...,0],np.ones((5,5))),0,1)[...,None]; out=out*(1-a)+q[...,:3]; out=out*(1-.75*b)+np.array([.98,.95,.88])*.75*b
    salva(out.astype('f4'),'05a-tela-racha')
def q5b():
    b=np.ones((A,L,3),'f4')*np.array([.60,.10,.08],'f4')*(.84+.30*ruido(A,L,9,5,4))[...,None]; b*=(.86+.28*ruido(A,L,300,7))[...,None]; t=np.clip(b,0,1); j=jornal(52,.6,'ad',3); yy,xx=np.mgrid[0:A,0:L].astype('f4')
    for s,sg in((1,1),(2,-1)):
        r=ruido(A,L,120,s*9,5)*150+ruido(A,L,16,s*7,2)*14; d=(430+.16*xx-yy-r) if sg>0 else (yy-1610+.10*xx-r+110); a=np.clip(d,0,1); br=np.clip(d+26,0,1)
        cola(t,np.dstack([np.ones((A,L,3),'f4')*np.array([.97,.94,.87],'f4'),br]),540,960,(0,14*sg,20,.55)); cola(t,np.dstack([j,a]),540,960,None)
    cola(t,texto('É o',170,CREME,gasto=.18),540,800,None); cola(t,texto('estopim',290,(250,240,215),gasto=.22),540,1010,None); salva(t,'05b-e-o-estopim')

# ---------- 6 Desmoulins
def q6():
    t=jornal(62,.66,'ab',-3); b=np.ones((1290,900,3),'f4')*np.array([.64,.14,.11],'f4')*(.85+.3*ruido(1290,900,10,5,4))[...,None]; cola(t,gira(cartao(np.clip(b,0,1),6,13),5),560,860)
    d=tam(ler('desmoulins.jpg'),w=850); d=sepia(d,1,1.08,(.10,.07,.05),(.97,.89,.74)); cola(t,gira(cartao(d,24,17),-2),530,850,(18,30,28,.55))
    cola(t,tira('Camille Desmoulins',96,ang=-2),540,1440); cola(t,tira('às armas!',120,CREME,(.60,.10,.08),2),600,1590); salva(t,'06-camille-desmoulins')

# ---------- 7 fuzil e polvora
def fuzil():
    """tira a sombra cinza da foto que ficou dentro e embaixo do guarda-mato"""
    f=ler(V2+'fuzil.png'); a=f[...,3]; g=cinza(f); sat=f[...,:3].max(2)-f[...,:3].min(2); m=np.zeros(a.shape,'u1'); m[217:256,565:768]=((sat<.07)&(g>.34))[217:256,565:768]; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),'u1')); m=cv2.dilate(m,np.ones((3,3),'u1'))*(g>.30)
    b=((sat<.10)&(g>.36)).astype('u1'); b[:194]=0; b[:,:1000]=0; a*=(1-m)*(1-b); f[...,3]=np.where(a>.35,a,0); return f
def q7a():
    t=jornal(71,.62,'ce',-2); f=fuzil(); f=quente(caixa(f),1.18); g=gira(f,58,.575); cola(t,recorte(g,10,4),545,930,(22,34,26,.5))
    cola(t,tira('30 mil fuzis',118,ang=-3),540,1560); salva(t,'07a-fuzil-no-jornal')
def q7b():
    t=jornal(71,.62,'ce',-2); f=fuzil(); f=quente(f[:,:1500],1.25); g=tam(f,h=1010); g=gira(g,10); cola(t,recorte(g,13,4),690,930,(22,34,26,.5))
    # pederneira bate e so sai faisca: o tiro falha
    r=np.random.default_rng(4); z=np.zeros((A,L,4),'f4'); cx,cy=585,620
    for k in range(26):
        a=np.radians(r.uniform(-165,-15)); d0,d1=r.uniform(40,90),r.uniform(120,270); p=[(int((cx+np.cos(a)*d)*8),int((cy+np.sin(a)*d)*8)) for d in(d0,d1)]; cv2.line(z,p[0],p[1],(.86,.34,.08,1) if k%3 else (.98,.72,.22,1),int(r.integers(3,8)),cv2.LINE_AA,3)
    cola(t,recorte(z,7,2),540,960,(4,6,6,.3)) if 0 else cola(t,z,540,960,(4,6,6,.35)); cola(t,tira('clique...',150,ang=-4,mx=60),540,1480); salva(t,'07b-gatilho-falha')
def polvora(w,h,n,s=3):
    r=np.random.default_rng(s); o=np.zeros((h,w,4),'f4')
    x=np.clip(r.normal(.5,.17,n),0.02,.98); u=r.random(n)**.8; alt=np.exp(-((x-.5)/.17)**2); y=.90-u*alt*.66+r.normal(0,.012,n); k=np.argsort(y)
    for i in k:
        c=.07+.16*r.random()+.10*(1-u[i]); e=r.integers(2,6); p=(int(x[i]*w),int(y[i]*h)); q=np.array([p+np.array([np.cos(a),np.sin(a)])*e*r.uniform(.6,1.2) for a in np.linspace(0,6.28,6)[:-1]]); cv2.fillPoly(o,[np.int32(q*8)],(c*1.05,c,c*.95,1),cv2.LINE_AA,3)
    return np.clip(o,0,1)
def q7c():
    t=jornal(72,.6,'fd',2); b=np.ones((820,980,3),'f4')*np.array([.84,.74,.52],'f4')*(.88+.24*ruido(820,980,9,5,4))[...,None]; cola(t,gira(cartao(np.clip(b,0,1),8,23),-2),540,960)
    cola(t,polvora(620,300,6000),690,1205,(6,10,10,.45)); p=quente(caixa(ler(REC+'polvorinho.png')),1.05); p=p[:,::1]; p=tam(p,w=900); g=recorte(gira(p,-62),12,4); cola(t,g,430,770,(18,30,26,.5)); ys,xs=np.where(g[...,3]>.5); j=ys.argmax(); bx,by=430-g.shape[1]/2+xs[j],770-g.shape[0]/2+ys[j]; r=np.random.default_rng(2)
    for k in range(70): q=r.random(); cv2.circle(t,(int(bx+(690-bx)*q+r.normal(0,5+10*q)),int(by+(1225-by)*q)),int(r.integers(2,5)),(.13,.11,.10),-1,cv2.LINE_AA)
    cola(t,tira('falta a pólvora',124,CREME,(.16,.12,.10),-3),540,1580); salva(t,'07c-falta-polvora')

# ---------- 8 Bastilha
def q8a():
    t=jornal(81,.55,'ae',1.5); b=ler('bastilha.jpg'); c=area(b,990,3300,1610,4160); c=tam(c,w=1000); c=np.clip((c-.03)*1.10,0,1); cola(t,gira(cartao(c,26,19),-1.5),540,900,(18,30,28,.55)); cola(t,tira('Bastilha',170,ang=-3,mx=64),540,1500); salva(t,'08a-bastilha-pintura')
def q8b():
    t=jornal(81,.13,'ae',1.5); b=ler('bastilha.jpg'); c=area(b,1500,2960,2815,3385); c=tam(c,h=1420); c=np.clip((c-.03)*1.10,0,1); w=c.shape[1]; c=cartao(c,20,29); cola(t,gira(c,1.2),L-w/2-8,930,(-14,26,28,.5))
    cola(t,texto('Falta a\npólvora.\nE ela está\nna Bastilha.',96,esp=.2,gasto=.12),262,900,None); salva(t,'08b-entrada-e-texto')

# ---------- 9
def q9a():
    g=ler('portao.jpg'); c=area(g,470,1072,1125,1522); c=tam(c,h=1560); c=np.clip(c+.5*(c-cv2.GaussianBlur(c,(0,0),4)),0,1); c=sepia(c,1,1.25,(.10,.07,.05),(.98,.91,.76)); c=meiotom(c,5,.22)
    t=jornal(91,.6,'bf',-2); w=c.shape[1]; cola(t,gira(cartao(c,24,41),.8),540,985,(18,30,28,.55)); salva(t,'09a-povo-entrando')
def q9b(frase='É uma revolta?',nome='09b-rei-pergunta'):
    g=ler('galeria.jpg'); H,W=g.shape[:2]; c=area(g,60,H-170,W*.5-640,W*.5+740); c=tam(c,h=A)[:,:]; x=(c.shape[1]-L)//2; c=c[:,x:x+L]; c=cv2.GaussianBlur(c,(0,0),1.5); t=(sepia(c,.45,1.0)*.86)[...,:3].copy(); t=meiotom(t,6,.18)
    r=ler(REC+'rei_busto.png'); h,w=r.shape[:2]; a=np.clip((r[...,3]-.5)*2.2,0,1); m=(a>.5).astype('u1'); n,l,s,_=cv2.connectedComponentsWithStats(m); r[...,3]=a*(l==1+s[1:,4].argmax()); r=caixa(r); r=tam(r,w=1260); r=np.clip(r*np.array([1.12,1.10,1.06,1],'f4'),0,1)
    q=np.ones(r.shape[:2],'u1'); ox,oy=560-r.shape[1]/2,A-r.shape[0]+290; cv2.fillPoly(q,[np.int32([(-400-ox,1560-oy),(60-ox,1640-oy),(122-ox,1702-oy),(20-ox,1990-oy),(-400-ox,1990-oy)])],0); r[...,3]*=q; cola(t,recorte(r,15,4),560,A-r.shape[0]/2+290,(18,26,34,.55)); cola(t,tira(frase,126,ang=-3),540,420); salva(t,nome)
def q9c():
    t=jornal(93,.62,'ad',2); cola(t,tira('Não, majestade.',104,CREME,(.16,.12,.10),-3),500,640); b=np.ones((560,1000,3),'f4')*np.array([.60,.10,.08],'f4')*(.84+.30*ruido(560,1000,9,5,4))[...,None]; cola(t,gira(cartao(np.clip(b,0,1),12,9),-2),540,1020,(16,28,28,.55))
    cola(t,gira(texto('É uma',150,CREME,gasto=.15),-2),535,890,None); cola(t,gira(texto('revolução',236,(250,240,215),gasto=.2),-2),540,1070,None); salva(t,'09c-revolucao')
F={k[1:]:v for k,v in list(globals().items()) if k[0]=='q' and k[1:2].isdigit()}
if __name__=='__main__':
    cv2.setNumThreads(1)
    for k in sys.argv[1:] or F: F[k]()
