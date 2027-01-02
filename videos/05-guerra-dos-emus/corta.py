"""Recorte das fotos com rembg (rodar com ~/tools/rembg/bin/python): fotos reais viram peças de papel (rec/*.png)."""
import cv2,numpy as np,sys,os
from rembg import remove,new_session
from PIL import Image
# nome: (foto, x0,x1,y0,y1 em fração)
P=dict(emu=('emu',.24,.90,.12,.90),atirador=('atirador',.10,.96,.37,.63),caminhao=('caminhao',.09,.92,.17,.97),tanque=('tanque',.17,.72,.40,.90),major=('soldados',.44,.60,.40,.90),soldado1=('soldados',.15,.30,.29,.92),soldado2=('soldados',.32,.46,.39,.90),fazendeiro=('colheita',.24,.60,.20,.90),feixe=('colheita',.38,.90,.24,.95))
s=new_session(os.environ.get('MODELO','isnet-general-use')); T=[]
for n in sys.argv[1:] or P:
    f,x0,x1,y0,y1=P[n]; i=cv2.imread(f'arte/{f}.jpg'); H,W=i.shape[:2]; c=i[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]
    o=np.array(remove(Image.fromarray(c[...,::-1]),session=s,post_process_mask=True)); cv2.imwrite(f'rec/{n}.png',cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA)); a=o[...,3:]/255.; v=o[...,2::-1]*a+np.array([60,160,60])*(1-a); v=cv2.resize(v,(int(600*v.shape[1]/v.shape[0]),600)); cv2.imwrite(f'quadros/_r_{n}.jpg',v); print(n,o.shape,flush=True)
