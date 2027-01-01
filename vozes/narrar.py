# uso: narrar.py VOZ.wav texto.txt saida.wav [semente]
# VOZ.wav é uma voz sintética original; VOZ.txt, ao lado, é a transcrição dela. Um parágrafo por bloco.
import sys,time,torch,numpy as np,soundfile as sf
from pathlib import Path
from voxcpm import VoxCPM
def main(jobs,seed=1):
    torch.set_num_threads(4)
    m=VoxCPM.from_pretrained(str(Path.home()/'tools/voxcpm/model'),load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate
    for voz,txt,out in jobs:
        t=time.time(); ref=Path(voz).with_suffix('.txt').read_text('utf8').strip(); parts=[]
        for p in [x.strip() for x in Path(txt).read_text('utf8').split('\n') if x.strip()]:
            torch.manual_seed(seed)
            parts+=[m.generate(text=p,prompt_wav_path=voz,prompt_text=ref,reference_wav_path=voz,cfg_value=2.0,inference_timesteps=10),np.zeros(int(sr*.45),'f4')]
        sf.write(out,np.concatenate(parts[:-1]),sr); print('pronto',out,round(time.time()-t),'s',flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='--lote': main([tuple(j.split(',')) for j in a[1:]])
    else: main([tuple(a[:3])],int(a[3]) if len(a)>3 else 1)
