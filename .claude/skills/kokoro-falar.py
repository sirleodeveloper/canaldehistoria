import sys,soundfile as sf
from pathlib import Path
from kokoro_onnx import Kokoro
# uso: falar.py VOZ VELOCIDADE texto.txt saida.wav   (vozes pt-BR: pm_alex, pm_santa, pf_dora)
d=Path(__file__).parent; k=Kokoro(str(d/'kokoro-v1.0.onnx'),str(d/'voices-v1.0.bin'))
a,sr=k.create(Path(sys.argv[3]).read_text('utf8').strip(),voice=sys.argv[1],speed=float(sys.argv[2]),lang='pt-br'); sf.write(sys.argv[4],a,sr)
