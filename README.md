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
| Foto do atendimento (cartão "Avaliação podológica") | coloque a foto autorizada em `assets/img/` e informe em `servicos[0].foto` (`config.js`) |
| Imagens do pé (abertura e cena #cuidados) | `assets/img/abertura-*`, `cena-geral-*` e `cena-unha-*` (`-m-` = versão vertical do celular) |
| Cores e fontes | topo de `assets/css/site.css` (`:root`) |

## A cena #cuidados ("Explorar a unha")

Duas imagens do mesmo pé, renderizadas com a mesma luz: `cena-geral-*` (vista em três quartos) e
`cena-unha-*` (close da lateral da unha do dedão). Cada uma tem um recorte 16:9 (computador) e um
9:16 (celular). As duas cobrem a cena como uma foto. Ao tocar no ponto de luz, a vista geral avança
até a unha enquanto o close entra no mesmo ponto (cerca de 0,7 s). Com "reduzir movimento" ativo,
há só a troca suave entre as duas. Não usa 3D no navegador nem vídeo.

A posição da unha em cada imagem fica em `assets/css/site.css`, no bloco `.scene`:
`--nx/--ny` (vista geral) e `--ux/--uy` (close), de 0 a 1. O bloco `@media (max-width: 899px)`
tem os valores das imagens verticais. Se trocar as imagens, atualize esses números.
Os botões Campinas e Barueri usam `mensagens.unha` e o WhatsApp de cada unidade.

## Refazer os renders (opcional)

`tools/render/` guarda o modelo procedural do pé e a cena. Requer Python 3.13 com
`pip install bpy scikit-image pillow`:

```
python sdf_foot.py 0.032                          # malha do pé e das unhas (com as dobras laterais)
for k in desk-geral mob-geral desk-unha mob-unha; do
  python render.py -- "$(cat cena-$k.json)"        # câmera, luz e materiais de cada imagem
done
python export.py                                   # fundo verde profundo + WebP do site
```
