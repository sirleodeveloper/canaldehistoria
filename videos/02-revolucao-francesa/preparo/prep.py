import sys,cv2,numpy as np; sys.path.insert(0,'/home/user/canaldehistoria/motor'); from preparar import *
def crop(f,x0,y0,x1,y1): i=cv2.imread('med/'+f); h,w=i.shape[:2]; return i[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
J={'padeiro':lambda:crop('padeiro.jpg',.01,.01,.99,.99),'versalhes':lambda:ampliar(crop('versalhes.jpg',.05,.37,.955,.70),2),'promenade':lambda:crop('promenade.jpg',.027,.03,.975,.825),
'noite':lambda:ampliar(crop('noite.tif',.028,.03,.99,.825),2.2),'bastilha':lambda:ampliar(crop('bastilha.jpg',.004,.004,.996,.996),2.2),'thevenin':lambda:crop('thevenin.jpg',.05,.065,.955,.875),
'orador':lambda:ampliar(crop('jeu.tif',.46,.62,.80,.80),2.2)}
for n in sys.argv[1:] or J:
    i=J[n](); cv2.imwrite(f'arte/{n}.png',i); d=profundidade(i); np.save(f'arte/{n}_d.npy',d.astype('f2')); print(n,i.shape,flush=True)
