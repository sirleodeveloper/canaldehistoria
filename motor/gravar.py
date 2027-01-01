# gravar.py roteiro.json pasta_saida [sementes...]  -> uma tomada por bloco e semente (Python do VoxCPM)
# roteiro.json: {"bloco": "texto falado, números por extenso", ...}. Cada bloco com duas ou três frases.
import torch,soundfile as sf,time,json,sys
from pathlib import Path
from voxcpm import VoxCPM
import os; V=Path(os.environ.get('VOZ') or Path(__file__).resolve().parent.parent/'vozes'/'voz_canal.wav'); R=V.with_suffix('.txt').read_text('utf8').strip()
L=json.load(open(sys.argv[1])); O=Path(sys.argv[2]); O.mkdir(exist_ok=True,parents=True); torch.set_num_threads(3)
m=VoxCPM.from_pretrained(str(Path.home()/'tools/voxcpm/model'),load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate
for s in [int(x) for x in sys.argv[3:]] or [2,4,6]:
    for k,T in L.items():
        o=O/f'{k}_{s}.wav'
        if o.exists(): continue
        t=time.time(); torch.manual_seed(s*100+ord(k[0])); a=m.generate(text=T,reference_wav_path=str(V),prompt_wav_path=str(V),prompt_text=R,cfg_value=2.,inference_timesteps=12)
        sf.write(o,a,sr); print('OK',k,s,round(len(a)/sr,1),'s em',round(time.time()-t),flush=True)
