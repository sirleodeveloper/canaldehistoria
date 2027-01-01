# Motor do canal

Peças prontas para fazer um vídeo novo sem recomeçar do zero. Cada vídeo mora em `videos/NN-nome/`.

| Passo | Peça | Como roda (dentro da pasta do vídeo) |
|---|---|---|
| 1. Voz | `gravar.py` | `~/tools/voxcpm/.venv/bin/python ../../motor/gravar.py roteiro.json voz/tomadas 2 4 6` |
| 2. Montar a voz | `montar_voz.py` | `~/tools/voxcpm/.venv/bin/python ../../motor/montar_voz.py roteiro.json voz/tomadas pausas.json` cria `voz/narracao.wav` e `timing.json` |
| 3. Pinturas | `preparar.py` | `ampliar(imagem, vezes)` e `profundidade(imagem)`; salvar em `arte/nome.png` e `arte/nome_d.npy` |
| 4. Cenas | `take.py` | `cenas.py` do vídeo importa tudo daqui; `folha.sh 1 2.5 4` mostra esses instantes em `fo.jpg` |
| 5. Sons | `buscar_som.py`, `som.py` | `buscar_som.py "musket shot"` lista sons CC0 do Freesound; `trilha.py` do vídeo mistura em `mix.wav` a -14 LUFS |
| 6. Vídeo | `take.py` | `python3 cenas.py video v.mp4` |
| 7. Conferência | `salto.py`, `tira.py`, `clareza.sh` | cortes secos, tira de quadros e voz entendida por cima do som |

## Regras aprendidas
- Gravar a voz e renderizar ao mesmo tempo deixa os dois lentos. Fazer um de cada vez.
- Trecho com erro não pede vídeo inteiro: `python3 cenas.py r/03.mp4 303 405` refaz só aquele pedaço e o `ffmpeg` junta de novo por `r/l.txt`.
- Transição é sempre um objeto da própria cena (moeda, carta, fuzil, fumaça, vela). Sem fundo preto e sem corte.
- Mascarar movimento por tamanho de pessoa (`cel` em `Pintura`): valor baixo demais "derrete" o rosto.
- Grito, tiro ou estalo entra depois da palavra importante, nunca em cima.
- Nada de corpos ou ferimentos: enquadrar acima deles.
- Só arte em domínio público ou CC0, com a origem anotada em `FONTES.md`.
