#!/usr/bin/env python3
"""Gera a página de revisão de um rascunho a partir do artigo-pt.md do repositório articles.

Uso:
    python3 scripts/publicar_rascunho.py <artigo-pt.md> <slug> <fontes.json> [--versao V] [--data D]

O artigo-pt.md é a fonte; esta página é derivada. O script:
- tira os comentários HTML (notas de trabalho) e o blockquote de cabeçalho (meta do rascunho);
- tira as tags <aprovado></aprovado> e <aprovado_final></aprovado_final>, que marcam parágrafos já
  fechados pelo autor, e para com erro se elas estiverem desequilibradas;
- tira "(título provisório)" do título e põe um aviso de rascunho no topo;
- troca "As fontes completas estão nos comentários." (convenção do LinkedIn) por um link para a
  lista de fontes no fim da página;
- marca a página com noindex, porque é um texto em revisão.

Escreve articles/<slug>/index.html. A lista de articles/index.html é mantida à mão.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent

PAGE = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title_text} (rascunho)</title>
<link rel="stylesheet" href="../estilo.css">
</head>
<body>
<main>
<p class="voltar"><a href="../">← Rascunhos em revisão</a></p>
<aside class="rascunho" role="note">
<strong>Rascunho em revisão</strong> ({versao}, {data}). Este texto ainda pode mudar. Leia como
rascunho e mande seus comentários ao autor.
</aside>
<article>
<h1>{title_html}</h1>
{body}
<section id="fontes">
<h2>Fontes</h2>
<ul>
{fontes}
</ul>
</section>
</article>
</main>
</body>
</html>
"""


def limpar(md: str) -> tuple[str, str]:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    # Estas tags marcam parágrafos que o autor já fechou; são marca de trabalho, não saem.
    for tag in ("aprovado", "aprovado_final"):
        abre, fecha = md.count(f"<{tag}>"), md.count(f"</{tag}>")
        if abre != fecha:
            raise SystemExit(f"tags <{tag}> desequilibradas: {abre} abrem, {fecha} fecham")
        md = re.sub(f"</?{tag}>", "", md)
    linhas = md.splitlines()
    titulo = ""
    corpo = []
    for linha in linhas:
        if not titulo and linha.startswith("# "):
            titulo = linha[2:].strip()
            continue
        if linha.startswith(">") and not corpo:
            continue  # blockquote de cabeçalho, antes de qualquer prosa
        if not corpo and not linha.strip():
            continue
        corpo.append(linha)
    titulo = re.sub(r"^\(título provisório\)\s*", "", titulo)
    texto = "\n".join(corpo).strip() + "\n"
    antigo = "As fontes completas\nestão nos comentários."
    texto = texto.replace(antigo, 'As fontes estão <a href="#fontes">no fim da página</a>.')
    texto = re.sub(r"As fontes completas\s+estão nos comentários\.",
                   'As fontes estão <a href="#fontes">no fim da página</a>.', texto)
    return titulo, texto


def fonte_li(f: dict) -> str:
    rotulo = html.escape(f["citacao"])
    if f.get("url"):
        return f'<li><a href="{html.escape(f["url"], quote=True)}">{rotulo}</a></li>'
    return f"<li>{rotulo}</li>"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("artigo", type=Path)
    ap.add_argument("slug")
    ap.add_argument("fontes", type=Path)
    ap.add_argument("--versao", default="rascunho")
    ap.add_argument("--data", default="")
    a = ap.parse_args()

    titulo, texto = limpar(a.artigo.read_text(encoding="utf-8"))
    if not titulo:
        print("sem título '# ' no artigo", file=sys.stderr)
        return 1
    if "nos comentários" in texto:
        print("o texto ainda manda o leitor para 'os comentários'", file=sys.stderr)
        return 1
    corpo = markdown.markdown(texto, extensions=["extra", "sane_lists"])
    fontes = json.loads(a.fontes.read_text(encoding="utf-8"))
    saida = ROOT / "articles" / a.slug / "index.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(PAGE.format(
        title_text=html.escape(titulo),
        title_html=html.escape(titulo),
        versao=html.escape(a.versao),
        data=html.escape(a.data),
        body=corpo,
        fontes="\n".join(fonte_li(f) for f in fontes),
    ), encoding="utf-8")
    print(saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
