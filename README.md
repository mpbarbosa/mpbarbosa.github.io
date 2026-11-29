# mpbarbosa.github.io

Site do GitHub Pages em https://mpbarbosa.github.io/.

`articles/` publica **rascunhos de artigos em revisão**, para que outras pessoas leiam e comentem
antes da versão final. As páginas levam `noindex`, para não aparecerem em buscadores.

A fonte de cada rascunho é o `artigo-pt.md` no repositório `articles`, que é privado e guarda as
notas de trabalho. Aqui só entra a página gerada, nunca as notas.

## Republicar um rascunho

```bash
python3 scripts/publicar_rascunho.py ../articles/hackertube-workflow/artigo-pt.md hackertube \
  articles/hackertube/fontes.json --versao v0.4 --data 29/11/2026
```

O script tira os comentários HTML e o cabeçalho de trabalho, põe o aviso de rascunho e a lista de
fontes (`articles/<slug>/fontes.json`), e escreve `articles/<slug>/index.html`. A lista de
`articles/index.html` é mantida à mão.
