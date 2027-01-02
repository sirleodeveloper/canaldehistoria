# Skills do projeto

| Skill | Origem | Licença |
|---|---|---|
| `voicestudio` | github.com/debpalash/VoiceStudio | AGPL-3.0 |
| `openverse-audio` | github.com/LUCIANCRISTIANGHITA/claude-skills | Apache-2.0 |
| `real-sfx` | github.com/Clipwing/skills | sem licença declarada no repositório |
| `earshot`, `real-sound` | github.com/Leonxlnx/earshot | MIT |
| `huashu-art-motion` | github.com/alchaincyf/huashu-art-motion | MIT |
| `claude-drawing-skill` | github.com/cloveric/claude-drawing-skill | MIT |
| `caveman` | github.com/JuliusBrussee/caveman | Apache-2.0 |
| `grill-me`, `grilling` | github.com/mattpocock/skills | MIT |
| `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling` | github.com/heygen-com/hyperframes | Apache-2.0 |
| `vox` | github.com/melvynx/video-agent-skills | MIT |
| `map-animation` | github.com/iart-ai/map-animation-skills | MIT |
| `find-skills` | github.com/vercel-labs/skills | MIT |

Alterações locais: descrição do `claude-drawing-skill` encurtada (era de 31 mil caracteres);
`openverse-audio` ajustado para funcionar atrás de proxy; galerias de demonstração removidas.

## Motores (fora do repositório, reinstalar em cada máquina nova)

`bash .claude/skills/instalar-motores.sh` instala o EarShot, o VoiceStudio e o Kokoro em `~/tools`.

Narração em português (Kokoro, Apache-2.0, vozes `pm_alex`, `pm_santa`, `pf_dora`):
`~/tools/kokoro/.venv/bin/python ~/tools/kokoro/falar.py pm_alex 0.92 texto.txt saida.wav`.
Nomes estrangeiros: escrever como se fala ("Nova Jérsei", "Ríndemburg").
O MOSS-TTS-Nano foi testado em português e embolou as palavras.

HyperFrames envia estatísticas de uso; para desligar: `export HYPERFRAMES_NO_TELEMETRY=1`.
