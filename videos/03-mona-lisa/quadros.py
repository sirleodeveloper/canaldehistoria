"""Quadros parados do vídeo 3 (roubo da Mona Lisa). uso: quadros.py [nomes...]"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'motor'))
import colagem; from colagem import *
PRETO=(.16,.12,.10); VM=(.60,.10,.08); MARFIM=(250,240,215)
colagem.PAG.update(a=('p_sun23.jpg',(.05,.97,.02,.30)),b=('p_sun23.jpg',(.05,.97,.30,.57)),c=('p_star13.jpg',(.30,.80,.14,.38)),d=('p_star13.jpg',(.47,.79,.38,.74)))
def rec(n): return caixa(ler(str(D/'rec'/n)))
def quente(i,k=1.): o=i.copy(); o[...,:3]=np.clip(i[...,:3]*np.array([1.05,.98,.86])*k,0,1); return o
def foto(i,cont=1.15): return sepia(i,1,cont,(.10,.07,.05),(.98,.91,.76))
def mona(w): m=tam(ler('mona.jpg'),w=w); return np.clip(m**.86*1.06,0,1)
def moldura(w,quadro=True):
    """moldura italiana de verdade (Met), esticada para a proporção do quadro"""
    f=rec('moldura.png'); H,W=f.shape[:2]; h=round(w*1.40); k=w/W; c=round(.20*w); t=tam(f,w=w); hh=t.shape[0]
    o=np.zeros((h,w,4),'f4'); o[:c]=t[:c]; o[-c:]=t[-c:]; o[c:h-c]=cv2.resize(t[c:hh-c],(w,h-2*c),interpolation=cv2.INTER_CUBIC); o=np.clip(o,0,1)
    if quadro:
        x0,y0=round(.135*w),round(.13*w); m=mona(w-2*x0); mh=h-2*y0; j=(m.shape[0]-mh)//2
        m=m[max(0,j):max(0,j)+mh] if j>=0 else cv2.resize(m,(m.shape[1],mh)); b=np.zeros_like(o); b[y0:y0+m.shape[0],x0:x0+m.shape[1],:3]=m; b[y0:y0+m.shape[0],x0:x0+m.shape[1],3]=1
        a=o[...,3:]; o=np.dstack([o[...,:3]*a+b[...,:3]*(1-a),np.maximum(a,b[...,3:])[...,0]])
    return o
def ladrao(h):
    """homem de costas (Paris, 1914) com o paletó pintado de branco: vira o jaleco"""
    i=ler(str(D/'rec/homem_rec.png')); H,W=i.shape[:2]; P=lambda l:np.int32([((x-91)/.493*8,(y-4)/.493*8) for x,y in l]); m=np.zeros((H,W),'u1')
    cv2.fillPoly(m,[P([(168,126),(240,126),(300,150),(300,412),(262,412),(100,420),(100,215),(140,150)])],255,cv2.LINE_AA,3); m=cv2.GaussianBlur(m.astype('f4')/255,(0,0),1.5)[...,None]
    i[...,:3]=cv2.inpaint((i[...,:3]*255).astype('u1'),cv2.fillPoly(np.zeros((H,W),'u1'),[np.int32([((x-91)/.493,(y-4)/.493) for x,y in((228,299),(266,306),(266,322),(228,312))])],255),9,cv2.INPAINT_TELEA).astype('f4')/255; g=cinza(i); g=cv2.GaussianBlur(cv2.medianBlur((g*255).astype('u1'),7).astype('f4')/255,(0,0),1.2); j=np.clip(.52+1.75*g,0,.97)[...,None]*np.array([1,.97,.90],'f4'); o=foto(i,1.1); o[...,:3]=o[...,:3]*(1-m)+j*m; return tam(caixa(o),h=h)
def anel(t,x,y,r,s=1,cor=VM):
    """círculo de lápis vermelho"""
    a=np.linspace(-.4,2*np.pi+.5,90); q=np.array([[x+(r+6*np.sin(3*u+s)+u*2)*np.cos(u),y+(r*.92+5*np.cos(2*u+s)+u*2)*np.sin(u)] for u in a]); z=np.zeros((A,L),'u1'); cv2.polylines(z,[np.int32(q*8)],False,255,11,cv2.LINE_AA,3)
    z=z.astype('f4')/255*(.72+.4*ruido(A,L,6,s,2)); cola(t,np.dstack([np.ones((A,L,3),'f4')*np.array(cor,'f4'),np.clip(z,0,1)]),540,960,None)
def parede(w): i=tam(ler('parede.jpg'),w=w); i=np.clip(i+.5*(i-cv2.GaussianBlur(i,(0,0),2.5)),0,1); return meiotom(foto(i,1.2),5,.18)
def manchete(n,y0,y1,x0,x1,w,s=3):
    i=ler(n); H,W=i.shape[:2]; i=tam(area(i,y0*H,y1*H,x0*W,x1*W),w=w); g=np.clip((cinza(i)-.12)/.72,0,1)[...,None]; o=np.array([.13,.10,.08])+(np.array([.95,.89,.74])-np.array([.13,.10,.08]))*g
    return cartao((o*(.92+.14*ruido(*o.shape[:2],40,s))[...,None]).astype('f4'),10,s)

def q1a():
    t=jornal(11,.55,'ab',-1.5); cola(t,guache(1000,1320,VM,5),540,880) ; cola(t,gira(recorte(quente(moldura(900),1.08),13,3),-1.5),540,850,(24,40,36,.6)); cola(t,tira('Mona Lisa',150,ang=-3,mx=64),540,1600); salva(t,'01a-mona-lisa')
def q1b():
    t=jornal(11,.55,'ab',-1.5); cola(t,guache(1000,1320,VM,5),540,880); cola(t,gira(recorte(quente(moldura(900,False),1.08),13,3),-1.5),540,850,(24,40,36,.6))
    cola(t,gira(texto('um',130,CREME),-3),540,710,None); cola(t,gira(texto('ROUBO',152,MARFIM),-3),540,860,None); salva(t,'01b-moldura-vazia')
def q2a():
    t=jornal(21,.5,'ba',2); i=ler('louvre.jpg'); H,W=i.shape[:2]; c=tam(area(i,.05*H,.93*H,.03*W,.56*W),w=1000); cola(t,gira(cartao(np.clip(quente(c,1.05),0,1),24,7),-1.5),540,870,(18,30,28,.55))
    cola(t,tira('Paris, 1911',140,ang=-3,mx=60),470,330); cola(t,gira(cartao(papel(4,560,250,(.97,.90,.75)),10,6),4),660,1420,(14,24,22,.5)); cola(t,gira(texto('FECHADO',118,VERM),4),660,1428,None)
    cv2.circle(t,(660,1322),11,(.25,.2,.16),-1,cv2.LINE_AA); salva(t,'02a-louvre-fechado')
def q2b():
    p=parede(1500); t=jornal(22,.5,'ab',1); x=(1500-L)//2; k=p[:A,x:x+L]; t[:k.shape[0]]=k; cola(t,quente(moldura(430),1.05),540,690,(12,22,20,.6)); l=ladrao(1500); cola(t,recorte(l,13,3),690,1330,(-24,20,34,.55)); salva(t,'02b-homem-de-jaleco')
def q2c():
    t=jornal(23,.6,'dc',-2); cola(t,guache(760,1500,(.78,.62,.34),9),560,900); m=gira(recorte(quente(moldura(440),1.05),10,3),-9); cola(t,recorte(ladrao(1480),13,3),600,960,(-20,24,30,.5)); cola(t,m,345,900,(-12,20,20,.55)); cola(t,tira('7 da manhã',130,ang=-3,mx=56),540,1620); salva(t,'02c-sai-com-o-quadro')
def q3a():
    t=jornal(31,.55,'bc',1.5); i=ler('beroud.jpg'); i=np.clip(i+.35*(i-cv2.GaussianBlur(i,(0,0),2)),0,1); H,W=i.shape[:2]; c=tam(area(i,.10*H,.985*H,.38*W,.90*W),w=990); cola(t,gira(cartao(np.clip(c,0,1),24,7),1.2),540,900,(18,30,28,.55)); cola(t,tira('o dia seguinte'.capitalize(),118,ang=-3,mx=56),540,1640); salva(t,'03a-o-pintor')
def q3b():
    t=jornal(32,.5,'ab',-1.5); p=parede(1010); H=p.shape[0]; c=p[:1380]; g=cartao(c,22,9); cola(t,gira(g,-1),540,830,(18,30,28,.55)); k=1010/640; x0,y0=540-505,830-690
    for j,(x,y) in enumerate(((249,317),(343,317),(219,443),(366,431))): anel(t,x0+x*k,y0+y*k,62,j)
    cola(t,tira('4 ganchos',150,CREME,VM,-3,mx=60),540,1625); salva(t,'03b-quatro-ganchos')
def q4a():
    t=jornal(41,.5,'cd',2); cola(t,gira(manchete('j_world.jpg',.13,.48,.215,.51,760),3),610,470,(14,24,24,.5))
    f=cartao(papel(8,720,980,(.93,.86,.70)),14,8); cola(t,gira(f,-4),560,1130,(18,30,28,.55)); s=ler(str(D/'rec/peruggia.png'))
    z=np.zeros((620,620,4),'f4'); z[...,:3]=.10*np.array([1.2,1,.9]); m=np.zeros((620,620),'u1'); cv2.ellipse(m,(310,215),(112,142),0,0,360,255,-1,cv2.LINE_AA); cv2.fillPoly(m,[np.int32([(262,320),(358,320),(366,385),(500,430),(560,520),(572,620),(48,620),(60,520),(120,430),(254,385)])],255,cv2.LINE_AA); z[...,3]=cv2.GaussianBlur(m.astype('f4')/255,(0,0),2)
    cola(t,gira(z,-4),545,1020,None); cola(t,gira(texto('?',330,MARFIM),-4),540,980,None); cola(t,gira(texto('PICASSO',128,VERM),-4),580,1460,None); cola(t,tira('Suspeito',110,CREME,PRETO,3),690,1690); salva(t,'04a-suspeito-picasso')
def q4b():
    p=parede(1500); x=(1500-L)//2; t=jornal(42,.5,'ab'); k=p[230:A+230,x:x+L]; t[:k.shape[0]]=k; t*=.96; i=ler('multidao.jpg'); H,W=i.shape[:2]; c=foto(tam(area(i,.36*H,.93*H,.07*W,.62*W),w=1240),1.15)
    h,w=c.shape[:2]; r=ruido(h,w,120,4,4)*70+ruido(h,w,14,5,2)*12; yy=np.mgrid[0:h,0:w][0]; a=np.clip(yy-r-26,0,1); b=np.clip(yy-r,0,1); cola(t,np.dstack([np.ones((h,w,3),'f4')*np.array([.97,.94,.87],'f4'),b]).astype('f4'),540,A-h/2+30,(0,-14,24,.55)); cola(t,np.dstack([c,a]).astype('f4'),540,A-h/2+30,None)
    salva(t,'04b-fila-para-ver-nada')
def q5a():
    t=jornal(51,.6,'ba',-2); cola(t,guache(880,1180,VM,5),560,860); v=tam(foto(ler(str(D/'rec/peruggia.png')),1.15),w=1020); cola(t,recorte(caixa(v),15,3),540,880,(22,32,32,.55)); cola(t,tira('Vincenzo Peruggia',102,ang=-3,mx=48),540,1560); salva(t,'05a-peruggia')
def bau(w): b=ler(str(D/'rec/bau.png')); b=sepia(b,1,1.35,(.11,.06,.03),(.93,.70,.44)); return tam(caixa(b),w=w)
def q5b():
    t=jornal(52,.55,'cd',2); cola(t,guache(1000,1060,(.80,.66,.40),9),540,960); b=bau(980); h,w=b.shape[:2]; cx,cy=540,1090; cola(t,recorte(b,13,3),cx,cy,(18,30,30,.6))
    R=ruido(A,L,60,7,4); yy,xx=np.mgrid[0:A,0:L].astype('f4'); d=1-np.sqrt(((xx-440)/255)**2+((yy-1085)/185)**2); a=np.clip((d-(R-.5)*.35)*120,0,1); br=np.clip((d+.10-(R-.5)*.35)*120,0,1)
    cola(t,np.dstack([np.ones((A,L,3),'f4')*np.array([.97,.94,.87],'f4'),br]),540,960,(4,8,10,.5)); m=mona(560); z=np.zeros((A,L,3),'f4')+.05; y=1085-240; z[y:y+m.shape[0],160:720]=m[:A-y]; s=1-.45*np.clip(1-d/.25,0,1); cola(t,np.dstack([z*s[...,None],a]).astype('f4'),540,960,None)
    cola(t,tira('2 anos',190,ang=-3,mx=70),540,440); salva(t,'05b-dois-anos-no-bau')
def q5c():
    t=jornal(52,.55,'cd',2); cola(t,guache(1000,1060,(.80,.66,.40),9),540,960); p=tam(foto(caixa(ler(str(D/'rec/policial_rec.png'))),1.2),h=1180); cola(t,recorte(p,13,3),640,800,(20,26,30,.55)); cola(t,recorte(bau(760),12,3),420,1310,(18,30,30,.6)); cola(t,tira('Nada.',180,CREME,PRETO,-4,mx=70),690,1610); salva(t,'05c-a-policia-nao-acha')
def q6a():
    t=jornal(61,.5,'ab',2); i=ler('florenca.jpg'); H,W=i.shape[:2]; c=tam(area(i,.04*H,.80*H,.34*W,.80*W),w=1010); cola(t,gira(cartao(np.clip(quente(c,1.1),0,1),24,7),-1.5),540,820,(18,30,28,.55)); cola(t,gira(recorte(quente(moldura(430),1.06),11,3),7),735,1230,(18,30,28,.6)); cola(t,tira('Florença, 1913',122,ang=-3,mx=56),480,350); salva(t,'06a-florenca')
def q6b():
    t=jornal(62,.55,'cd',-2); cola(t,gira(tam(cartao(ler('puck.jpg')[130:2560,170:1790],30,4),w=640),6),740,560,(16,26,26,.55)); cola(t,gira(manchete('j_star.jpg',.02,.36,.02,.56,620,5),-5),340,900,(16,26,26,.55)); cola(t,gira(manchete('j_ken.jpg',.05,.215,.0,.60,940,7),2),560,1400,(16,26,26,.55)); salva(t,'06b-o-mundo-inteiro')
def q6c():
    t=jornal(63,.6,'ab',1.5); m=ler('mona.jpg'); H,W=m.shape[:2]; c=np.clip(tam(area(m,.10*H,.56*H,.22*W,.22*W+.46*H*.60),w=980)**.84*1.08,0,1); cola(t,gira(cartao(c,26,5),-1.2),540,930,(22,36,34,.6)); salva(t,'06c-o-sorriso')
F={k[1:]:v for k,v in list(globals().items()) if k[0]=='q' and k[1:2].isdigit()}
if __name__=='__main__':
    cv2.setNumThreads(1)
    for k in sys.argv[1:] or F: F[k]()
