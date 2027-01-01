# Vozes do canal

Vozes sintéticas originais, criadas com o VoxCPM2 (Apache-2.0, uso comercial permitido) só a partir de
descrição em texto. Não copiam a voz de ninguém. Os arquivos `voz_N.wav` são o que mantém a voz igual em
todos os vídeos: não apagar.

Narrar um roteiro (um parágrafo por linha, números por extenso):

`~/tools/voxcpm/.venv/bin/python vozes/narrar.py vozes/voz_1.wav roteiro.txt narracao.wav`

Leva cerca de 5 segundos de processamento para cada segundo de áudio, sem placa de vídeo.
Instalação: `bash .claude/skills/instalar-motores.sh`.
