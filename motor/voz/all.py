import sys; sys.path.insert(0,'nv'); from c import *
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
m=C.from_pretrained(device='cpu'); m.prepare_conditionals('nv/ref_santa_onyx.wav',exaggeration=.55)
L=json.load(open('lines.json')); L['c']='O nome dele era Rindemburg. A maior máquina voadora já construída.'; L['k']='Quatro minutos depois.'; L['o']='Saiu correndo. Sem nenhum ferimento.'
for q in (0,1):
  for k,t in L.items():
    f=f'nv/l/{k}_{q}.wav'
    if os.path.exists(f): continue
    torch.manual_seed(31+q*9); w=m.generate(t,language_id='pt',exaggeration=.55,cfg_weight=.5,temperature=.68); sf.write(f,w[0].numpy(),m.sr); print(k,q,round(w.shape[1]/m.sr,1),flush=True)
print('FIM')
