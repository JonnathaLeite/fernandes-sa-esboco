"""Monta o site estático a partir de `fonte/`.

Uso:
    python -m ferramentas.site.construir                  # gera na raiz (GitHub Pages)
    python -m ferramentas.site.construir --saida dist/site  # pasta pronta para a hospedagem
"""

import argparse
import shutil
from datetime import date
from hashlib import sha1
from html import escape
from pathlib import Path

from ferramentas.config import (
    ASSETS,
    DESENVOLVEDOR_NOME,
    DESENVOLVEDOR_URL,
    ESCRITORIO,
    HOSPEDAGEM,
    RAIZ,
    SCRIPTS,
    URL_SITE,
)
from ferramentas.site import componentes
from ferramentas.site.destinos import DestinoEstatico, links_das_paginas, menu
from ferramentas.site.documentos import documentos, icones, parte, preencher

DESTINO = DestinoEstatico()
# Copiados como estão para a pasta publicada (inclui a verificação do Google Search Console).
ARQUIVOS_PUBLICOS = ["assets", ".nojekyll", "google4e9ca6d4ebbeda3e.html"]


def _versao(arquivo: Path) -> str:
    """Impressão digital do arquivo, para o navegador não usar uma versão antiga em cache."""
    return sha1(arquivo.read_bytes()).hexdigest()[:8]


def _tags_de_recursos(raiz: str) -> dict:
    css = ASSETS / "css" / "estilo.css"
    scripts = "\n".join(
        f'<script src="{raiz}assets/js/{nome}.js?v={_versao(ASSETS / "js" / f"{nome}.js")}" defer></script>'
        for nome in SCRIPTS
    )
    return {"v_css": _versao(css), "scripts": scripts}


def valores_comuns(destino, raiz: str, ativo: str = "") -> dict:
    """Marcadores disponíveis em todas as partes e páginas."""
    valores = {
        "raiz": raiz,
        "assets": destino.assets(raiz),
        "menu": menu(destino, raiz, ativo),
        "ano": date.today().year,
        "escritorio": ESCRITORIO.nome,
        "escritorio_html": escape(ESCRITORIO.nome),
        "whatsapp_url": escape(ESCRITORIO.whatsapp_url()),
        "whatsapp_duvida_url": escape(ESCRITORIO.whatsapp_url("Olá! Vim pelo site e tenho uma dúvida previdenciária.")),
        "whatsapp_artigo_url": escape(
            ESCRITORIO.whatsapp_url("Olá! Li o artigo do blog e gostaria de conversar sobre o meu caso.")
        ),
        "whatsapp_exibicao": ESCRITORIO.whatsapp_exibicao,
        "email": escape(ESCRITORIO.email),
        "instagram_url": escape(ESCRITORIO.instagram_url),
        "instagram_usuario": ESCRITORIO.instagram_usuario,
        "endereco_linha1": escape(ESCRITORIO.endereco_linha1),
        "endereco_linha2": escape(ESCRITORIO.endereco_linha2),
        "endereco_completo": escape(ESCRITORIO.endereco_completo),
        "horario_texto": escape(ESCRITORIO.horario_texto),
        "horario_fim_de_semana": escape(ESCRITORIO.horario_fim_de_semana),
        "hora_abre": int(ESCRITORIO.abre.split(":")[0]),
        "hora_fecha": int(ESCRITORIO.fecha.split(":")[0]),
        "rota_google_maps": escape(ESCRITORIO.rota_google_maps),
        "rota_waze": escape(ESCRITORIO.rota_waze),
        "mapa_incorporado": escape(ESCRITORIO.mapa_incorporado),
        "hospedagem": HOSPEDAGEM,
        "credito": componentes.credito_desenvolvedor(DESENVOLVEDOR_NOME, DESENVOLVEDOR_URL),
        **componentes.valores_das_sociedades(),
        **componentes.valores_dos_textos(),
        **links_das_paginas(destino, raiz),
        **icones(),
    }
    valores["mapa"] = preencher(parte("mapa"), valores)
    valores["mapa_botoes"] = preencher(parte("mapa-botoes"), valores)
    valores["servicos_em_cards"] = componentes.servicos_em_cards(destino, raiz)
    valores["servicos_completos"] = componentes.servicos_completos(destino, raiz)
    valores["duvidas"] = componentes.secao_duvidas(destino, raiz, valores)
    valores["duvidas_destaque"] = componentes.duvidas_destaque(destino, raiz)
    valores["capa_slides"] = componentes.capa_slides(destino, raiz)
    valores["profissionais"] = componentes.profissionais(destino, raiz)
    return valores


def _endereco_publico(caminho: str) -> str:
    """Endereço oficial da página: a pasta, sem "index.html" (ex.: .../servicos/)."""
    return URL_SITE + caminho.removesuffix("index.html")


def _destino_da_pagina(nome: str) -> tuple[str, str]:
    """(arquivo gerado, raiz relativa). Cada página fica numa pasta própria: servicos/index.html."""
    if nome == "index":
        return "index.html", ""
    return f"{nome}/index.html", "../"


def _limpar_paginas_antigas(saida: Path) -> None:
    """Remove páginas .html do formato antigo (servicos.html, blog/artigo.html) da raiz publicada."""
    for antigo in [*saida.glob("*.html"), *saida.glob("blog/*.html")]:
        if antigo.name != "index.html" and not antigo.name.startswith("google"):
            antigo.unlink()


def _sitemap(caminhos: list[str]) -> str:
    """Mapa do site para os buscadores (Google Search Console)."""
    urls = "".join(f"  <url><loc>{escape(_endereco_publico(c))}</loc></url>\n" for c in caminhos)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'


def _robots() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {URL_SITE}sitemap.xml\n"


def _montar_pagina(meta: dict, conteudo: str, raiz: str, caminho: str, extras: dict) -> str:
    valores = {**valores_comuns(DESTINO, raiz, meta.get("menu", "")), **_tags_de_recursos(raiz), **extras}
    valores.update(
        url=_endereco_publico(caminho),
        titulo_pagina=meta.get("titulo_pagina") or f"{meta['titulo']} | {escape(ESCRITORIO.nome)}",
        descricao=meta["descricao"],
        imagem=URL_SITE + meta.get("imagem", "assets/img/compartilhar.webp"),
        dados_estruturados=componentes.dados_estruturados(),
    )
    valores["capa"] = (
        preencher(parte("capa-pagina"), {**valores, **meta, "capa": componentes._img(meta["capa"])})
        if meta.get("capa")
        else ""
    )
    valores["conteudo"] = preencher(conteudo, valores)
    valores["cabecalho"] = preencher(parte("cabecalho"), valores)
    valores["rodape"] = preencher(parte("rodape"), valores)
    return preencher(parte("base"), valores) + "\n"


def carregar_artigos() -> list[dict]:
    artigos = [{**doc.meta, "slug": doc.caminho.stem, "corpo": doc.corpo} for doc in documentos("blog")]
    return sorted(artigos, key=lambda artigo: artigo["data"], reverse=True)


def construir_site(saida: Path = RAIZ) -> list[Path]:
    """Gera todas as páginas em `saida` e devolve os arquivos criados."""
    artigos = carregar_artigos()
    gerados = []

    def gravar(caminho: str, html: str) -> None:
        arquivo = saida / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(html, encoding="utf-8")
        gerados.append(arquivo)

    _limpar_paginas_antigas(saida)
    for pagina in documentos("paginas"):
        caminho, raiz = _destino_da_pagina(pagina.caminho.stem)
        listas = {
            "ultimas_noticias": componentes.lista_artigos(artigos[:3], raiz),
            "todos_artigos": componentes.lista_artigos(artigos, raiz),
        }
        gravar(caminho, _montar_pagina(pagina.meta, pagina.corpo, raiz, caminho, listas))

    for artigo in artigos:
        caminho = f"blog/{artigo['slug']}/index.html"
        outros = [a for a in artigos if a["slug"] != artigo["slug"]][:2]
        extras = {
            **artigo,
            "data_extenso": componentes.data_por_extenso(artigo["data"]),
            "imagem_destaque": componentes.capa_do_artigo(artigo["slug"], "../../"),
            "relacionados": componentes.lista_artigos(outros, "../../"),
        }
        meta = {
            **artigo,
            "menu": "blog",
            "imagem": f"assets/img/blog/{artigo['slug']}.webp",
            # Topo dos artigos usa a mesma foto do escritório da página do Blog.
            "capa": "capa-blog.webp",
            "sobretitulo": artigo["tema"],
            "chamada": artigo["resumo"],
            "descricao": artigo["resumo"],
        }
        gravar(caminho, _montar_pagina(meta, parte("artigo"), "../../", caminho, extras))

    publicas = sorted(str(a.relative_to(saida)) for a in gerados if a.suffix == ".html")
    publicas.remove("index.html")
    (saida / "sitemap.xml").write_text(_sitemap(["index.html", *publicas]), encoding="utf-8")
    (saida / "robots.txt").write_text(_robots(), encoding="utf-8")

    if saida.resolve() != RAIZ.resolve():
        for item in ARQUIVOS_PUBLICOS:
            origem = RAIZ / item
            if origem.is_dir():
                shutil.copytree(origem, saida / item, dirs_exist_ok=True)
            elif origem.exists():
                shutil.copy2(origem, saida / item)
    return gerados


def main() -> None:
    parser = argparse.ArgumentParser(description="Monta o site estático a partir de fonte/.")
    parser.add_argument("--saida", type=Path, default=RAIZ, help="Pasta de destino (padrão: raiz do projeto).")
    args = parser.parse_args()
    gerados = construir_site(args.saida.resolve())
    print(f"{len(gerados)} páginas geradas em {args.saida}")


if __name__ == "__main__":
    main()
