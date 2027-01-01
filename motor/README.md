# Motor de vídeo

- `render.mjs`: desenha os quadros no navegador e grava o vídeo. Uso: `node render.mjs <pasta> <saida.mp4> <quadro inicial> <quadro final>`. Divida em 4 partes para ir mais rápido.
- `snap.mjs`: tira quadros avulsos para conferência e grava `cues.json`, com o instante de cada efeito sonoro.
- `sheet.py`: junta os quadros numa folha de contato.
- `vc.py`, `tl.py`: narração e linha do tempo por palavra.
- `mix.py`: efeitos sintetizados, música, voz e volume final (−14 LUFS).

Antes de renderizar, dentro da pasta do vídeo: `npm install` e `npx esbuild film.js --bundle --format=esm --outfile=bundle.js`.

Os scripts em Python esperam uma pasta de trabalho com `snd/`, `voice.wav`, `cues.json` e `timing.json`. O vídeo pronto não fica no Git por causa do tamanho.
