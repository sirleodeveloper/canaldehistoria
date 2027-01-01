import cv2,numpy as np
from scipy.interpolate import PchipInterpolator as P
im=cv2.imread('../med/windows.jpg'); h,w=im.shape[:2]; g=cv2.cvtColor(im,6)
TOP=np.array([(88,76),(245,47),(400,26),(560,15),(720,12),(900,14),(1060,23),(1200,39),(1320,65),(1410,96),(1475,133),(1526,173)],float)
BOT=np.array([(20,102),(110,125),(210,165),(275,210),(350,226),(500,250),(700,271),(900,283),(1080,289),(1200,286),(1330,271),(1430,243),(1490,212),(1526,173)],float)
x=np.arange(88,1526); t=P(*TOP.T)(x); xb=np.arange(20,1526); b=P(*BOT.T)(xb)
hull=np.r_[np.c_[[20],[100]],np.c_[x,t],np.c_[xb,b][::-1]]
ss=4; m=np.zeros((h*ss,w*ss),'u1'); f=lambda p:cv2.fillPoly(m,[(np.array(p)*ss).astype(np.int32)],255)
f(hull); f([(250,50),(212,28),(170,13),(150,10),(57,8),(66,76),(140,80)]); f([(22,101),(2,168),(60,180),(112,187),(124,183),(210,165)]); f([(112,186),(120,213),(140,216),(240,219),(277,210),(210,160)])
m=cv2.resize(m,(w,h),interpolation=3).astype('f4')/255
for a,b_,c,d in [(432,240,500,284),(768,270,838,320)]:
    r=np.clip((140-g[b_:d,a:c].astype('f4'))/45,0,1); m[b_:d,a:c]=np.maximum(m[b_:d,a:c],r)
m=cv2.GaussianBlur(m,(0,0),.7); np.save('ship_geo.npy',np.array([TOP,BOT],dtype=object),allow_pickle=True)
cv2.imwrite('shipmask.png',(m*255).astype('u1'))
v=im*m[...,None]+np.array([150,200,225])*(1-m[...,None]); cv2.imwrite('cut.jpg',v[:340])
