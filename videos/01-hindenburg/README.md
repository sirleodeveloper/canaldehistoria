# 01 · Hindenburg (versão em pergaminho, 58,9 s)

Uma folha de pergaminho contínua: a câmera passeia, os desenhos são feitos a pena e as fotos reais entram por tinta e fogo.
Render completo em cerca de 5 minutos, sem placa de vídeo.

Dentro de `motor/`:

1. `bash preparar.sh` recria os desenhos (20 s).
2. `bash rend.sh` gera `r/v.mp4`, sem som.
3. `python3 som.py` gera `mix.wav`, a −14 LUFS.
4. `ffmpeg -i r/v.mp4 -i mix.wav -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart hindenburg.mp4`

`bash fs.sh 5 10 20` mostra quadros soltos; `python3 salto.py` procura cortes secos. As cenas seguem `timing.json`,
criado por `voz/junta.py` (rodar com o Python do VoxCPM, dentro de `voz/`) a partir das tomadas em `voz/m/`.
