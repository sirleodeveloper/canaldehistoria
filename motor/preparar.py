# funções para preparar pinturas: ampliar (Real-ESRGAN leve) e profundidade (Depth Anything V2 small). Python do VoxCPM.
import numpy as np,cv2,torch,torch.nn as nn
from pathlib import Path
T=Path.home()/'tools'
class SR(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        s.body=nn.ModuleList(b+[nn.Conv2d(nf,3*up*up,3,1,1)]); s.up=up
    def forward(s,x):
        o=x
        for m in s.body: o=m(o)
        return nn.functional.pixel_shuffle(o,s.up)+nn.functional.interpolate(x,scale_factor=s.up,mode='nearest')
def ampliar(im,k=2.,mistura=.8,bloco=256):
    """im BGR uint8 -> ampliada k vezes (até 4)"""
    d=torch.load(T/'sr.pth',map_location='cpu'); m=SR(); m.load_state_dict(d.get('params',d.get('params_ema',d))); m.eval(); h,w=im.shape[:2]; p=12; O=np.zeros((h*4,w*4,3),'f4'); x=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REFLECT)[...,::-1].astype('f4')/255
    with torch.inference_mode():
        for i in range(0,h,bloco):
            for j in range(0,w,bloco):
                a,b=min(bloco,h-i),min(bloco,w-j); t=torch.from_numpy(x[i:i+a+2*p,j:j+b+2*p].copy()).permute(2,0,1)[None]; O[i*4:(i+a)*4,j*4:(j+b)*4]=m(t)[0].permute(1,2,0).numpy()[p*4:(p+a)*4,p*4:(p+b)*4]
    O=cv2.resize(O[...,::-1].clip(0,1),(round(w*k),round(h*k)),interpolation=cv2.INTER_AREA); B=cv2.resize(im,(O.shape[1],O.shape[0]),interpolation=cv2.INTER_CUBIC)/255.; return ((O*mistura+B*(1-mistura))*255).round().clip(0,255).astype('u1')
_s=None
def profundidade(im,lado=770):
    """0 longe .. 1 perto, mesmo tamanho da imagem reduzida a no máx. 1400"""
    global _s
    import onnxruntime as ort
    if _s is None: o=ort.SessionOptions(); o.intra_op_num_threads=3; _s=ort.InferenceSession(str(T/'depth.onnx'),o)
    h,w=im.shape[:2]; k=lado/max(h,w); a,b=[max(14,round(v*k/14)*14) for v in(h,w)]; x=(cv2.resize(im,(b,a),interpolation=cv2.INTER_AREA)[...,::-1]/255.-[.485,.456,.406])/[.229,.224,.225]
    d=_s.run(None,{_s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('f4')})[0][0]; lo,hi=np.percentile(d,[.5,99.5]); d=((d-lo)/(hi-lo)).clip(0,1); q=1400/max(h,w); return cv2.resize(d,(round(w*q),round(h*q)),interpolation=cv2.INTER_CUBIC).clip(0,1).astype('f4')
