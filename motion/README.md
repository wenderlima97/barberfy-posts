# Motion da Barberfy

Vídeos em motion feitos com telas reais do app (dados de demonstração).

1. Rode o site local (`npx vite --port 8080` no repo thebarberfy).
2. `mock.js` finge o Supabase com dados de demonstração; `cap6.js` (cliente) e `cap7.js` (painel) capturam as telas em `shots/`.
3. Cada vídeo é um HTML 1080x1920 com `render(t)`; `node render.js v1-comissao.html saida.mp4` gera o vídeo a 30 fps.
4. Trilha: `python3 ../tools/audio.py saida.mp4.timeline.json audio.wav` e junte com ffmpeg (ver tools/make-reel.sh).
