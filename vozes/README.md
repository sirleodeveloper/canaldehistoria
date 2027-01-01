# Vozes do canal

Vozes sintéticas originais, criadas com o VoxCPM2 (Apache-2.0, uso comercial permitido) só a partir de
descrição em texto. Não copiam a voz de ninguém. Os arquivos `voz_N.wav` são o que mantém a voz igual em
todos os vídeos: não apagar.

Narrar um roteiro (um parágrafo por linha, números por extenso):

`~/tools/voxcpm/.venv/bin/python vozes/narrar.py vozes/voz_2_refinada.wav roteiro.txt narracao.wav`

Leva cerca de 5 segundos de processamento para cada segundo de áudio, sem placa de vídeo.
Instalação: `bash .claude/skills/instalar-motores.sh`.

**Voz do canal: `voz_2_refinada.wav`.** É a voz 2 com uma base mais limpa (menos sopro); a `voz_2.wav` original fica guardada.

Para sair com menos chiado: duas ou três frases por linha, porque frase curta sozinha sai pior. Gerar duas ou três
sementes (último número do comando) e ficar com a mais limpa. Não passar redutor de ruído por rede neural: cria estalos.
