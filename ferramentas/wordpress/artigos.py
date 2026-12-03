"""Exporta os artigos de fonte/blog/ no formato de importação do WordPress (WXR).

No painel: Ferramentas > Importar > WordPress, e escolher o arquivo gerado.

Uso:
    python -m ferramentas.wordpress.artigos [--saida dist/artigos-iniciais.xml]
"""

import argparse
import html
import re
import unicodedata
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

from ferramentas.config import DIST, URL_SITE
from ferramentas.site.construir import carregar_artigos

ARQUIVO_PADRAO = DIST / "artigos-iniciais.xml"


def _cdata(texto: str) -> str:
    return "<![CDATA[" + texto.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def _slug(texto: str) -> str:
    base = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")


def _sem_quebras(corpo: str) -> str:
    """Junta as linhas do HTML: o WordPress transforma quebra de linha solta em <br>."""
    return re.sub(r"\s*\n\s*", " ", corpo.strip())


def _item(numero: int, artigo: dict) -> str:
    data = datetime.fromisoformat(artigo["data"]).replace(hour=9)
    tema = html.unescape(artigo["tema"])
    return f"""
  <item>
    <title>{_cdata(html.unescape(artigo["titulo"]))}</title>
    <pubDate>{format_datetime(data)}</pubDate>
    <dc:creator>{_cdata("admin")}</dc:creator>
    <content:encoded>{_cdata(_sem_quebras(artigo["corpo"]))}</content:encoded>
    <excerpt:encoded>{_cdata(html.unescape(artigo["resumo"]))}</excerpt:encoded>
    <wp:post_id>{numero}</wp:post_id>
    <wp:post_date>{_cdata(data.strftime("%Y-%m-%d %H:%M:%S"))}</wp:post_date>
    <wp:post_date_gmt>{_cdata(data.strftime("%Y-%m-%d %H:%M:%S"))}</wp:post_date_gmt>
    <wp:comment_status>{_cdata("closed")}</wp:comment_status>
    <wp:ping_status>{_cdata("closed")}</wp:ping_status>
    <wp:post_name>{_cdata(artigo["slug"])}</wp:post_name>
    <wp:status>{_cdata("publish")}</wp:status>
    <wp:post_parent>0</wp:post_parent>
    <wp:menu_order>0</wp:menu_order>
    <wp:post_type>{_cdata("post")}</wp:post_type>
    <wp:is_sticky>0</wp:is_sticky>
    <category domain="category" nicename="{_slug(tema)}">{_cdata(tema)}</category>
  </item>"""


def exportar(arquivo: Path = ARQUIVO_PADRAO) -> Path:
    artigos = carregar_artigos()
    temas = sorted({html.unescape(a["tema"]) for a in artigos})
    categorias = "".join(
        f"""
  <wp:category>
    <wp:term_id>{i}</wp:term_id>
    <wp:category_nicename>{_cdata(_slug(tema))}</wp:category_nicename>
    <wp:category_parent>{_cdata("")}</wp:category_parent>
    <wp:cat_name>{_cdata(tema)}</wp:cat_name>
  </wp:category>"""
        for i, tema in enumerate(temas, start=1)
    )
    itens = "".join(_item(1000 + i, artigo) for i, artigo in enumerate(reversed(artigos)))
    xml = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0"
  xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:wfw="http://wellformedweb.org/CommentAPI/"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:wp="http://wordpress.org/export/1.2/">
<channel>
  <title>Fernandes &amp; Sá Advocacia</title>
  <link>{escape(URL_SITE)}</link>
  <description>Artigos do blog</description>
  <language>pt-BR</language>
  <wp:wxr_version>1.2</wp:wxr_version>
  <wp:base_site_url>{escape(URL_SITE)}</wp:base_site_url>
  <wp:base_blog_url>{escape(URL_SITE)}</wp:base_blog_url>
  <wp:author>
    <wp:author_id>1</wp:author_id>
    <wp:author_login>{_cdata("admin")}</wp:author_login>
    <wp:author_display_name>{_cdata("Equipe Fernandes & Sá")}</wp:author_display_name>
  </wp:author>{categorias}{itens}
</channel>
</rss>
"""
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(xml, encoding="utf-8")
    return arquivo


def main() -> None:
    parser = argparse.ArgumentParser(description="Exporta os artigos para importação no WordPress.")
    parser.add_argument("--saida", type=Path, default=ARQUIVO_PADRAO)
    args = parser.parse_args()
    print(f"artigos exportados em {exportar(args.saida.resolve())}")


if __name__ == "__main__":
    main()
