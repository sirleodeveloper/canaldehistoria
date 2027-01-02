# Motor do canal

Peças prontas para fazer um vídeo novo sem recomeçar do zero. Cada vídeo mora em `videos/NN-nome/`.

| Passo | Peça | Como roda (dentro da pasta do vídeo) |
|---|---|---|
| 1. Voz | `gravar.py` | `~/tools/voxcpm/.venv/bin/python ../../motor/gravar.py roteiro.json voz/tomadas 2 4 6` |
| 2. Montar a voz | `montar_voz.py` | `~/tools/voxcpm/.venv/bin/python ../../motor/montar_voz.py roteiro.json voz/tomadas pausas.json` cria `voz/narracao.wav` e `timing.json` |
| 3. Pinturas | `preparar.py` | `ampliar(imagem, vezes)` e `profundidade(imagem)`; salvar em `arte/nome.png` e `arte/nome_d.npy` |
| 4. Cenas | `take.py` | `cenas.py` do vídeo importa tudo daqui (modelo mais novo: `videos/02-revolucao-francesa/v2/cenas.py`); `folha.sh 1 2.5 4` mostra esses instantes em `fo.jpg` |
| 5. Sons | `buscar_som.py`, `som.py` | `buscar_som.py "musket shot"` lista sons CC0 do Freesound; `trilha.py` do vídeo mistura em `mix.wav` a -14 LUFS |
| 6. Vídeo | `take.py` | `python3 cenas.py video v.mp4` |
| 7. Conferência | `salto.py`, `tira.py`, `clareza.sh` | cortes secos, tira de quadros e voz entendida por cima do som |

## 3D e fumaça
| Peça | Para quê | Como roda |
|---|---|---|
| `mundo3d.py` | cena 3D no Blender (modelo, luz, câmera, névoa) | `AM=6 ESC=80 DP=FAST DQ=BALANCED ~/tools/blender/.venv/bin/python v2/mundo.py cena ini fim pasta [passo]` |
| `baforada.py` | fumaça e explosão volumétricas | `~/tools/sep/.venv/bin/python motor/baforada.py explosao saida` |
| `fumaca3d.py` | chama (`fogo`) por simulação de gás | igual ao de cima |
| `fumaca/` | biblioteca pronta: `canhao`, `explosao`, `poeira`, `nuvem`, `fogo` | `Fum('.../fumaca/explosao').cola(F, segundos, x, y, largura)` |

Em `take.py`: `Seq` cola quadros 3D, `Fum` cola fumaça, `reluz` ilumina o relevo da pintura, `letra` escreve letra a letra, `Cacos` quebra a tela.
A voz do canal é `vozes/voz_canal.wav`, já usada por padrão em `gravar.py`.

Ordem: voz, tempos (`v2/tempos.py`), prévia 3D em baixa com `C3=v2/r3d_pre/`, folhas de conferência, 3D final, vídeo.

## Colagem de papel em 2D (modelo mais rápido, sem Blender)
Modelo: `videos/04-praga-da-danca/` (o mais novo). `motor/colagem.py` tem as peças e `motor/animacao.py` os movimentos; no vídeo, `quadros.py` monta os quadros parados para aprovação, `anima.py` anima, `trilha.py` faz o som. Rodar na pasta do vídeo com `PYTHONPATH=../../motor`; `olha.sh` monta a folha de conferência em paralelo.

| Função | Para quê |
|---|---|
| `papel`, `jornal`, `cartao`, `tira` (`colagem.py`) | fundo de jornal gasto, cartão e tira com texto |
| `recorte`, `meiotom`, `sepia` (`colagem.py`) | borda branca de tesoura e impressão antiga |
| `bate` (`animacao.py`) | papel que cai na mesa com sombra e pancada |
| `poe`, `chao`, `letreiro`, `impacto` (`animacao.py`) | colar peça, mover a mesa, letra, tremida |
| `W`, `risco`, `treme`, `carimbo`, `andar` (`animacao.py`) | câmera, lápis vermelho, tremida, carimbo, passo |
| `pano`, `folha`, `perto` (`animacao.py`) | transições: câmera corre, folha rasgada cobre, mergulho |

Ordem: voz, `quadros.py` para aprovar, `python3 anima.py marcas`, `python3 anima.py folha saida.jpg 1 2.5 4`, `python3 trilha.py`, `OMP_NUM_THREADS=1 python3 anima.py video v.mp4`.

## Regras aprendidas
- Boneco articulado: `partes`, `boneca` e `danca` em `videos/04-praga-da-danca/anima.py` movem braços, pernas e tronco de uma figura de gravura na batida da música (`bt`). `LI` lista as cenas com hora e transição.
- A música pode contar a história: freia e some quando a fala pede silêncio (`trecho` em `trilha.py`).
- Fala com emoção: gravar só aquela frase, sem `prompt_wav_path`/`prompt_text`, com a direção entre parênteses no começo do texto. Aprovada no final da Revolução Francesa (tom de má notícia): `(Serious, somber, restrained male narrator delivering terrible news. Low pitch, calm, slow, falling intonation, no excitement)Não, majestade... É uma revolução.` Gravar várias sementes e transcrever cada uma. A resposta inteira sai de uma tomada só: juntar duas muda o tom no meio e tira a seriedade.
- Letra do canal: DM Serif Display (`fontes/dmserif.ttf`), sem desgaste forte, sempre com inicial maiúscula; palavra de impacto em CAIXA ALTA. Nada de letra antiga irregular ou cursiva.
- A imagem chega junto com a fala dela: nunca antes, e sem repetir em texto depois.
- Vírgula depois de "não" vira pausa estranha na voz: escrever sem ela no roteiro ("Não majestade, é...").
- Aprovar os quadros parados antes de animar evita refazer o vídeo inteiro.
- Tensão que termina com a frase: corta a trilha no fim da última sílaba (`Z` em `v3/trilha.py`).
- Antes de gerar fumaça nova, olhar `fumaca/`. Mudar cor, tamanho, giro e espelho já dá outra cara.
- Fumaça e Blender juntos: cada processo de fumaça com uma linha só (`NT=1`, o padrão). Com quatro, fica dez vezes mais lento.
- Simulação em malha pequena vira bola lisa. Para nuvem e explosão, usar `baforada.py`.
- Chama precisa da base fora da tela ou escondida atrás de algo.
- Ponto 3D que passa atrás da câmera inverte na tela: parar de seguir antes.
- Sílaba forte errada na voz: escrever com acento no roteiro ("París") resolve.
- Gravar a voz e renderizar ao mesmo tempo deixa os dois lentos. Fazer um de cada vez.
- Trecho com erro não pede vídeo inteiro: `python3 cenas.py r/03.mp4 303 405` refaz só aquele pedaço e o `ffmpeg` junta de novo por `r/l.txt`.
- Transição é sempre um objeto da própria cena (moeda, carta, fuzil, fumaça, vela). Sem fundo preto e sem corte.
- Mascarar movimento por tamanho de pessoa (`cel` em `Pintura`): valor baixo demais "derrete" o rosto.
- Grito, tiro ou estalo entra depois da palavra importante, nunca em cima.
- Nada de corpos ou ferimentos: enquadrar acima deles.
- Só arte em domínio público ou CC0, com a origem anotada em `FONTES.md`.
