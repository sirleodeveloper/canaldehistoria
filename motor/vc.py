import torch,time,json,os,soundfile as sf,numpy as np
torch.set_num_threads(4)
_l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,'map_location':'cpu'})
ref=np.concatenate([np.concatenate([sf.read(f'vl/{k}.wav')[0],np.zeros(4000)]) for k in ('c','j','q')]); sf.write('ref_voice.wav',ref,24000)
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
m=C.from_pretrained(device='cpu'); m.prepare_conditionals('ref_voice.wav',exaggeration=.55)
L=json.load(open('lines.json'))
L['i']='Seis de maio de mil novecentos e trinta e sete. Nova Jérsei.'
for take in (0,1):
  for k,t in L.items():
    f=f'vc/{k}_{take}.wav'
    if os.path.exists(f): continue
    torch.manual_seed(11+take*7); s=time.time(); w=m.generate(t,language_id='pt',exaggeration=.55,cfg_weight=.45,temperature=.7); sf.write(f,w[0].numpy(),m.sr); print(k,take,round(w.shape[1]/m.sr,1),round(time.time()-s),flush=True)
