# Motion da Barberfy

Vídeos em motion feitos com telas reais do app (dados de demonstração).

## Padrão aprovado: v6 (30/11/2026)
Todo reel novo parte de `v6-comissao.html` (painel do dono) ou `v6-cliente.html` (agendamento do cliente).
- Efeitos em `fx4.js` (marcador, bokeh, odômetro, reflexo, luz) e `fx5.js` (lâminas, ondas de toque, item que salta, quadrados, barra de etapas, digitando).
- Ritmo: `warp.js` com `installWarp([[início, fim, fator]], 1.08)`, para dar pausa onde há texto. Duração de 20 a 30 s.
- Regras: texto sempre dentro do quadro; texto sai da tela antes de cada cortina; conferir cada destaque no momento do toque; logo `a3/simbolo-transp.png`.
- Som: `audio4.py` (sóbrio, sem notas). Gera duas faixas: com trilha e só efeitos.

## Passo a passo
1. Rode o site local (`npx vite --port 8080` no repo thebarberfy).
2. `mock.js` finge o Supabase com dados de demonstração; `cap6.js` (cliente) e `cap7.js` (painel) capturam as telas.
3. `node render.js v6-cliente.html saida-silent.mp4` gera o vídeo a 30 fps e `saida-silent.mp4.timeline.json`.
4. `python3 audio4.py saida-silent.mp4.timeline.json com-trilha.wav so-efeitos.wav`.
5. Junte com ffmpeg: `-c:v copy -c:a aac -af loudnorm=I=-14:TP=-1:LRA=11`.

Versões antigas (v1 a v4) ficam só como histórico.
