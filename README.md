# PodoVip — prévia de apresentação

Site demonstrativo de portfólio e agendamento para a PodoVip (podologia em Campinas e Barueri).
É uma página estática (HTML, CSS e JavaScript, sem build) marcada como `noindex`.

## Abrir

- Direto: abra `index.html` no navegador.
- Servidor local: `python3 -m http.server 8080` na pasta do projeto e acesse `http://localhost:8080`.
- Publicação: qualquer hospedagem estática (Vercel, Netlify, GitHub Pages). O `vercel.json`
  envia `X-Robots-Tag: noindex` e o `robots.txt` bloqueia buscadores.

## Onde alterar

| O quê | Onde |
|---|---|
| Telefone/WhatsApp (geral e por unidade) | `assets/js/config.js` → `marca.whatsappPadrao` e `unidades[].whatsapp` |
| Endereços das unidades | `assets/js/config.js` → `unidades` |
| Serviços (lista de cuidados) | `assets/js/config.js` → `servicos` |
| Orientações de cuidados | `assets/js/config.js` → `orientacoes` |
| Mensagens que abrem no WhatsApp | `assets/js/config.js` → `mensagens` |
| Logo | coloque o arquivo em `assets/img/` e informe o caminho em `marca.logo` (vazio = logo em texto) |
| Foto da marca (seção "A PodoVip") | `index.html`, bloco `brand-media` (comentário indica o espaço da foto real) |
| Imagens do pé (abertura e cartões) | `assets/img/pe-*.webp` e `unha-macro-card-*.webp` |
| Cores e fontes | topo de `assets/css/site.css` (`:root`) |

## A interação "Toque na unha"

As imagens da abertura vêm de um único modelo 3D renderizado (Blender/Cycles):
`pe-geral-*.webp` é a vista geral e `pe-macro-2200.webp` é um recorte em alta resolução
do mesmo enquadramento. A aproximação é uma transformação CSS do palco até a unha; no meio
do movimento o recorte nítido aparece por cima, no lugar exato. Não usa WebGL nem vídeo.

Se trocar as imagens, atualize `--nx` / `--ny` (posição da unha, de 0 a 1) em
`assets/css/site.css` (o JavaScript lê esses mesmos valores) e a posição do recorte em `.stage-macro`.

## Refazer os renders (opcional)

`tools/render/` guarda o modelo procedural do pé e a cena. Requer Python 3.13 com
`pip install bpy scikit-image pillow`:

```
python sdf_foot.py 0.045          # gera a malha do pé e das unhas
python render.py -- "$(cat master.json | python -c 'import json,sys;c=json.load(sys.stdin);c.update(res=[2500,2000],samples=96,out="geral.png");print(json.dumps(c))')"
python post.py geral.png ../../assets/img/pe-geral 900,1400,2000
```
