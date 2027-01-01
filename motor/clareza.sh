# transcreve mix.wav para saber se a voz se entende por cima do som. Rodar na pasta do vídeo.
~/tools/voicestudio/.venv/bin/python -c "
import faster_whisper as f
m=f.WhisperModel('small',compute_type='int8'); s,_=m.transcribe('${1:-mix.wav}',language='pt',beam_size=3)
for x in s: print(round(x.start,1),x.text)" 2>&1 | grep -v -i warn | tail -20
