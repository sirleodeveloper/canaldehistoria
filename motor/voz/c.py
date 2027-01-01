# narrador grave: referência Kokoro (pt-BR) -> f0 e formantes mais baixos -> Chatterbox
import os,sys,json,time,warnings; warnings.filterwarnings('ignore'); os.environ['HF_HUB_DISABLE_XET']='1'
import torch,soundfile as sf,numpy as np,pyworld as pw
torch.set_num_threads(3); _l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,'map_location':'cpu'})
def grave(src,dst,kf=.86,ks=.93):
  y,sr=sf.read(src); y=y.astype(float); f0,t=pw.harvest(y,sr,f0_floor=55,f0_ceil=320); sp=pw.cheaptrick(y,f0,t,sr); ap=pw.d4c(y,f0,t,sr); n=sp.shape[1]; i=np.arange(n)/ks; m=i<n-1
  w=lambda a: np.stack([np.interp(np.minimum(i,n-1),np.arange(n),r) for r in a]); z=pw.synthesize(f0*kf,np.ascontiguousarray(np.exp(w(np.log(sp+1e-16)))),np.ascontiguousarray(np.clip(w(ap),0,1)),sr); sf.write(dst,z/np.abs(z).max()*.8,sr)
if __name__=='__main__':
  from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
  m=C.from_pretrained(device='cpu'); T={'x':'Depois daquela noite, os gigantes do céu nunca mais voltaram.','y':'E desapareceu em pouco mais de trinta segundos.'}
  for n in('santa_onyx','alex_onyx'):
    grave(f'nv/k_{n}.wav',f'nv/ref_{n}.wav'); 
    for ex in (.5,):
      m.prepare_conditionals(f'nv/ref_{n}.wav',exaggeration=ex)
      for k,t in T.items():
        torch.manual_seed(11); s=time.time(); w=m.generate(t,language_id='pt',exaggeration=ex,cfg_weight=.5,temperature=.65); sf.write(f'nv/t_{n}_{k}.wav',w[0].numpy(),m.sr); print(n,k,round(time.time()-s),flush=True)
