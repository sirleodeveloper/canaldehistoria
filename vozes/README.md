# Vozes do canal

As `voz_N.wav` são vozes sintéticas originais, criadas com o VoxCPM2 (Apache-2.0, uso comercial permitido) só a partir de
descrição em texto. Não copiam a voz de ninguém. Os arquivos `voz_N.wav` são o que mantém a voz igual em
todos os vídeos: não apagar.

Narrar um roteiro (um parágrafo por linha, números por extenso):

`~/tools/voxcpm/.venv/bin/python vozes/narrar.py vozes/voz_2_refinada.wav roteiro.txt narracao.wav`

Leva cerca de 5 segundos de processamento para cada segundo de áudio, sem placa de vídeo.
Instalação: `bash .claude/skills/instalar-motores.sh`.

**Voz do canal: `voz_canal.wav`** (texto falado em `voz_canal.txt`). É uma cópia, feita com o VoxCPM2, da voz do vídeo de
referência do perfil @sopedi.ia no TikTok. O dono do canal perguntou ao perfil, que respondeu que a voz foi gerada por IA e
autorizou o uso. Essa autorização é um relato do dono do canal; vale guardar um print da conversa. As regras acima
("não copiam a voz de ninguém") valem só para os arquivos `voz_N.wav`.

Pronúncia: se um nome sair com a sílaba forte errada, marcar o acento no roteiro. Exemplo real: "Paris" saía "Páris",
e "París" resolveu. Nomes estrangeiros vão escritos como se fala (Nequér, Camíle Demulã).

**Voz antiga: `voz_2_refinada.wav`** (usada no vídeo do Hindenburg). É a voz 2 com uma base mais limpa (menos sopro); a `voz_2.wav` original fica guardada.

Para sair com menos chiado: duas ou três frases por linha, porque frase curta sozinha sai pior. Gerar duas ou três
sementes (último número do comando) e ficar com a mais limpa. Não passar redutor de ruído por rede neural: cria estalos.
