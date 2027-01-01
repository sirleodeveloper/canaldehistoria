import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/canaldehistoria/motor')
from PIL import Image,ImageDraw,ImageFont
r=np.random.default_rng(4); sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); FN='/home/user/canaldehistoria/motor/fontes/'
# fuzil sem a sombra cinza
f=cv2.imread('med/fuzil.jpg')[480:1020,180:3520]; g=f.astype('f4'); sat=g.max(2)-g.min(2); val=g.max(2); a=np.maximum(sm(150,112,val),sm(26,44,sat)*sm(235,200,val)); a=cv2.morphologyEx(a.astype('f4'),cv2.MORPH_CLOSE,np.ones((5,5))); m=(a>.5).astype('u1'); n,l,s,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(s[1:,4]); K=(l==k).astype('u1'); ff=K.copy(); c,_=cv2.findContours(K,cv2.RETR_CCOMP,2)
for x in c:
    if cv2.contourArea(x)<2500: cv2.drawContours(ff,[x],-1,1,-1)
a=cv2.GaussianBlur(cv2.erode(ff,np.ones((3,3))).astype('f4'),(0,0),1); cv2.imwrite('arte/fuzil.png',np.dstack([f,(a*255).astype('u1')]))
# praça
o=cv2.imread('arte/orador.png').astype('f4')/255; d=cv2.resize(np.load('arte/orador_d.npy').astype('f4'),(o.shape[1],o.shape[0])); h,w=d.shape; T=1000; y=np.arange(h)[:,None]/h
p=cv2.imread('arte/promenade.png').astype('f4')/255; fo=cv2.resize(p[40:1180,500:2700],(w,int(1140*w/2200))); pd=cv2.resize(np.load('arte/promenade_d.npy').astype('f4'),(p.shape[1],p.shape[0]))[40:1180,500:2700]; pd=cv2.resize(pd,(w,fo.shape[0]))
C=np.zeros((h+T,w,3),'f4'); D=np.zeros((h+T,w),'f4'); q=min(fo.shape[0],h+T); C[:q]=fo[:q]; D[:q]=pd[:q]*.25; C[q:]=fo[-1:]
L=o.mean(2); hue=cv2.resize(r.random((h//75,w//58)).astype('f4'),(w,h),interpolation=cv2.INTER_NEAREST); hue=cv2.medianBlur((hue*255).astype('u1'),75)/255.
pal=np.array([[.50,.42,.30],[.62,.50,.32],[.34,.34,.66],[.75,.86,.92],[.42,.55,.62],[.30,.40,.58],[.70,.80,.86],[.40,.52,.40]],'f4'); pal=pal/pal.mean(1,keepdims=True); col=cv2.GaussianBlur(pal[(hue*7.99).astype(int)],(0,0),9); sep=np.array([.80,.95,1.10],'f4'); gente=sm(.04,.14,d)*sm(.93,.78,y); tint=sep*(1-.26*gente[...,None])+col*sep*(.26*gente[...,None])
O=(np.clip((L-.06)*1.25,0,1)**.95)[...,None]*tint+np.array([.05,.04,.035]); al=np.maximum(sm(.075,.13,d+.02*(y>.3)),sm(.30,.40,y)); gy,gx=np.mgrid[0:h,0:w]; cab=sm(1.12,.95,np.hypot((gx-1410)/46,(gy-146)/60)); br=np.zeros((h,w),'f4'); cv2.fillPoly(br,[np.int32([(1132,204),(1180,202),(1364,198),(1390,255),(1300,238),(1180,224),(1134,219)])],1); cv2.fillPoly(br,[np.int32([(1374,186),(1440,186),(1492,232),(1500,300),(1350,300),(1352,215)])],1); al=np.maximum(np.maximum(al*sm(.155,.185,y),cab),br); al=cv2.GaussianBlur(al.astype('f4'),(0,0),2)
# mãos erguidas somem do recorte; o homem da mesa fica inteiro
C[T:]=C[T:]*(1-al[...,None])+O*al[...,None]; D[T:]=D[T:]*(1-al)+np.clip(.22+.78*d,0,1)*al
cv2.imwrite('arte/praca.png',(C.clip(0,1)*255).astype('u1')); k=1400/w; np.save('arte/praca_d.npy',cv2.resize(D,None,fx=k,fy=k,interpolation=3).astype('f2')); print('praca',C.shape)
# carta
W,H=1120,1760; n=cv2.resize(r.random((34,22)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC); base=np.array([.68,.84,.93])*(.95+.05*(n-.5))[...,None]*(1+.03*r.normal(0,1,(H,W,1))); im=Image.fromarray((base.clip(0,1)*255).astype('u1')[...,::-1]); dr=ImageDraw.Draw(im); B=lambda z,fn='belle':ImageFont.truetype(FN+fn+'.ttf',z); ink=(52,34,24)
dr.text((W/2,300),'Versalhes, 11 de julho',font=B(74),fill=ink,anchor='mm'); dr.text((W/2,620),'Necker',font=B(250,'fell'),fill=ink,anchor='mm'); dr.text((W/2,880),'está demitido',font=B(148),fill=(140,24,18),anchor='mm'); dr.text((770,1240),'Louis',font=B(160),fill=ink,anchor='mm'); dr.line([(620,1335),(960,1316)],fill=ink,width=5)
q=np.asarray(im)[...,::-1].astype('f4'); q=cv2.GaussianBlur(q,(0,0),.9)
for yy in(H//3-60,2*H//3-60): q[yy-2:yy+2]*=.86; q[yy+2:yy+7]*=1.04
SX,SY=330,1320; Y,X=np.mgrid[0:H,0:W]; R=np.hypot(X-SX,Y-SY); th=np.arctan2(Y-SY,X-SX); rr=122+7*np.sin(th*5+1)+5*np.sin(th*9); M=sm(2,-2,R-rr)[...,None]; z=.75+.35*sm(40,-60,(X-SX)+(Y-SY))+.25*np.exp(-((R-92)/6)**2)-.2*np.exp(-((R-84)/5)**2); S=np.array([26,20,150])*z[...,None]
q=q*(1-.35*np.exp(-np.maximum(np.hypot(X-SX-8,Y-SY-12)-rr,0)**2/200))[...,None]*(1-M)+S*M; s2=Image.fromarray(q.clip(0,255).astype('u1')); ImageDraw.Draw(s2).text((SX,SY+2),'L',font=B(130,'fell'),fill=(20,14,105),anchor='mm'); q=np.asarray(s2)
e=np.minimum(np.minimum(X,W-1-X),np.minimum(Y,H-1-Y))+6*(n-.5); cv2.imwrite('arte/carta.png',np.dstack([q,(sm(0,4,e)*255).astype('u1')]))
for nn in('moeda','medalhao'):
    i=cv2.imread(f'arte/{nn}.png')[...,:3]; Y,X=np.mgrid[0:1400,0:1400]; cv2.imwrite(f'arte/{nn}.png',np.dstack([i[...,:3],(sm(699,695,np.hypot(X-699.5,Y-699.5)+ (4 if nn=='moeda' else 2))*255).astype('u1')]))
