"""Blocos de HTML gerados a partir de dados (serviços, perguntas, artigos).

Cada função recebe o destino (estático ou WordPress) para montar links e
caminhos de arquivos do jeito que aquele destino exige.
"""

import json
from datetime import date
from hashlib import sha1
from html import escape
from pathlib import Path

from ferramentas.config import ESCRITORIO, SOCIEDADES, URL_SITE
from ferramentas.conteudo.perguntas import DESTAQUES, PERGUNTAS, TEMAS, VIDEOS_PRONTOS
from ferramentas.conteudo.profissionais import PROFISSIONAIS
from ferramentas.conteudo.servicos import SERVICOS
from ferramentas.conteudo.textos import FOTOS_DO_BANNER, TEXTOS
from ferramentas.site.documentos import parte, preencher

PASTA_IMG = Path(__file__).resolve().parents[2] / "assets" / "img"


def _img(nome: str) -> str:
    """Nome da imagem com impressão digital (?v=), para o navegador trocar a foto
    assim que ela mudar, em vez de mostrar a versão antiga guardada em cache."""
    arquivo = PASTA_IMG / nome
    if not arquivo.exists():
        return nome
    return f"{nome}?v={sha1(arquivo.read_bytes()).hexdigest()[:8]}"


MESES = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]  # fmt: skip


def data_por_extenso(iso: str) -> str:
    dia = date.fromisoformat(iso)
    return f"{dia.day} de {MESES[dia.month - 1]} de {dia.year}"


def resolver_link(destino, raiz: str, alvo: str) -> str:
    """Converte `pagina:servicos#revisoes` ou `artigo:slug` no endereço do destino."""
    tipo, _, resto = alvo.partition(":")
    caminho, _, ancora = resto.partition("#")
    sufixo = f"#{ancora}" if ancora else ""
    if tipo == "pagina":
        return destino.url(caminho, raiz) + sufixo
    if tipo == "artigo":
        return destino.url_artigo(caminho, raiz) + sufixo
    return alvo


# Textos e blocos editáveis no WordPress -------------------------------------


def valores_dos_textos() -> dict[str, str]:
    """Marcadores `t_<chave>`; textos com várias linhas viram itens de lista."""
    valores = {}
    for chave, (_, _, texto) in TEXTOS.items():
        if "\n" in texto:
            valores[f"t_{chave}"] = "".join(f"<li>{escape(linha)}</li>" for linha in texto.splitlines())
        else:
            valores[f"t_{chave}"] = escape(texto)
    return valores


# Mesma regra do CSS: celular, ou tablet em pé, recebe a versão vertical da foto.
TELA_ESTREITA = "(max-width: 680px), (orientation: portrait) and (max-width: 1100px)"


def capa_slides(destino, raiz: str) -> str:
    """Só a primeira foto carrega com a página; as outras são baixadas pelo capa.js
    depois que a página termina de abrir, para o site abrir mais rápido."""
    img = destino.assets(raiz) + "img/"
    slides = []
    for i, foto in enumerate(FOTOS_DO_BANNER):
        celular = img + _img(f"banner-{foto}-celular.webp")
        computador = img + _img(f"banner-{foto}.webp")
        if i == 0:
            slides.append(
                '<picture class="capa-slide is-ativo">'
                f'<source media="{TELA_ESTREITA}" srcset="{celular}" />'
                f'<img src="{computador}" alt="" fetchpriority="high" /></picture>'
            )
        else:
            slides.append(
                '<picture class="capa-slide">'
                f'<source media="{TELA_ESTREITA}" data-srcset="{celular}" />'
                f'<img data-src="{computador}" alt="" decoding="async" /></picture>'
            )
    return "\n".join(slides)


def duvidas_destaque(destino, raiz: str) -> str:
    perguntas = {p["slug"]: p for p in PERGUNTAS}
    return "".join(
        f"""<li>
  <a href="{destino.url("duvidas", raiz)}#{slug}">
    <span aria-hidden="true">▶</span>
    {escape(perguntas[slug]["pergunta"])}
  </a>
</li>"""
        for slug in DESTAQUES
    )


def profissionais(destino, raiz: str) -> str:
    sociedades = {soc.chave: soc for soc in SOCIEDADES}
    blocos = []
    for pessoa in PROFISSIONAIS:
        detalhes = ""
        if pessoa["area"]:
            detalhes += f'<p class="perfil-area">{escape(pessoa["area"])}</p>'
        if pessoa["sociedade"]:
            sociedade = sociedades[pessoa["sociedade"]]
            detalhes += f'<p class="perfil-sociedade">{escape(sociedade.nome)} · CNPJ {sociedade.cnpj}</p>'
        if pessoa["apresentacao"]:
            detalhes += f"<p>{escape(pessoa['apresentacao'])}</p>"
        if pessoa["formacao"]:
            itens = "".join(f"<li>{escape(item)}</li>" for item in pessoa["formacao"])
            detalhes += f'<ul class="perfil-formacao">{itens}</ul>'
        blocos.append(f"""<article class="perfil" id="{pessoa["slug"]}">
  <img class="perfil-foto" src="{destino.assets(raiz)}img/{_img(pessoa["foto"])}" alt="{escape(pessoa["nome"])}" width="720" height="900" loading="lazy" />
  <div class="perfil-texto">
    <p class="eyebrow">{escape(pessoa["cargo"])}</p>
    <h2>{escape(pessoa["nome"])}</h2>
    {detalhes}
  </div>
</article>""")
    return "\n".join(blocos)


# Artigos (somente no site estático; no WordPress os posts vêm do banco) -------


def valores_das_sociedades() -> dict[str, str]:
    """Identificação das sociedades no rodapé, na política de privacidade e em cada perfil."""
    rodape = "".join(
        f'<span>{escape(soc.nome)} · <span class="nowrap">CNPJ {soc.cnpj}</span></span>' for soc in SOCIEDADES
    )
    itens = [
        f"<strong>{escape(soc.razao_social)}</strong>, CNPJ {soc.cnpj}, "
        f"sob responsabilidade do {escape(soc.advogado)} ({soc.oab})"
        for soc in SOCIEDADES
    ]
    lista = "".join(f"<li>{item}{'.' if item is itens[-1] else ';'}</li>" for item in itens)
    valores = {
        "sociedades_rodape": f'<p class="footer-sociedades">{rodape}</p>',
        "sociedades_lista": f"<ul>{lista}</ul>",
    }
    for soc in SOCIEDADES:
        valores[f"sociedade_{soc.chave}"] = f'<p class="perfil-sociedade">{escape(soc.nome)} · CNPJ {soc.cnpj}</p>'
    return valores


def credito_desenvolvedor(nome: str, url: str) -> str:
    """Crédito do rodapé: link para o site de quem desenvolveu, ou só o nome se não houver endereço."""
    if not url:
        return f'<strong class="credito">{escape(nome)}</strong>'
    return f'<a class="credito" href="{escape(url)}" target="_blank" rel="noopener">{escape(nome)}</a>'


def capa_do_artigo(slug: str, raiz: str) -> str:
    return f'<img class="artigo-capa" src="{raiz}assets/img/blog/{slug}.webp" alt="" width="1200" height="675" />'


def cartao_artigo(artigo: dict, raiz: str) -> str:
    link = f"{raiz}blog/{artigo['slug']}/"
    return f"""<article class="post-card">
  <a class="post-card-capa" href="{link}" tabindex="-1" aria-hidden="true">
    <img src="{raiz}assets/img/blog/{artigo["slug"]}.webp" alt="" width="1200" height="675" loading="lazy" />
  </a>
  <div class="post-card-texto">
    <p class="post-card-tema">{escape(artigo["tema"])}</p>
    <h3><a href="{link}">{escape(artigo["titulo"])}</a></h3>
    <p>{escape(artigo["resumo"])}</p>
    <a class="post-card-mais" href="{link}">Leia mais <span aria-hidden="true">»</span></a>
  </div>
  <time datetime="{artigo["data"]}">{data_por_extenso(artigo["data"])}</time>
</article>"""


def lista_artigos(artigos: list[dict], raiz: str) -> str:
    return "\n".join(cartao_artigo(artigo, raiz) for artigo in artigos)


# Dúvidas em vídeo -----------------------------------------------------------


def _arquivos_do_video(slug: str, destino, raiz: str) -> tuple[str, str]:
    """(vídeo, capa) da pergunta. Sem vídeo gravado, o vídeo fica vazio e a capa é a de "Em breve"."""
    base = f"{destino.assets(raiz)}videos/{slug}"
    if slug in VIDEOS_PRONTOS:
        return f"{base}.mp4", f"{base}.webp"
    return "", f"{base}-em-breve.webp"


def _pergunta(numero: int, pergunta: dict, destino, raiz: str) -> str:
    tema = TEMAS[pergunta["tema"]][0]
    video, capa = _arquivos_do_video(pergunta["slug"], destino, raiz)
    respostas = "".join(f"<p>{escape(paragrafo)}</p>" for paragrafo in pergunta["resposta"])
    links = f'<a class="qa-nojs" href="{video}">Assistir ao vídeo</a>' if video else ""
    if pergunta["link"]:
        rotulo, alvo = pergunta["link"]
        externo = ' target="_blank" rel="noopener"' if alvo.startswith("http") else ""
        links += f'<a href="{resolver_link(destino, raiz, alvo)}"{externo}>{escape(rotulo)}</a>'
    if video:
        meta = f'<span class="qa-play" aria-hidden="true">▶</span> {pergunta["duracao"]}'
        roteiro = "".join(
            f"<li><strong>{escape(titulo)}.</strong> {escape(texto)}</li>" for titulo, texto in pergunta["telas"]
        )
        transcricao = f"""<details class="qa-transcript">
      <summary>Ler a transcrição do vídeo</summary>
      <ol>{roteiro}</ol>
    </details>"""
    else:
        meta, transcricao = "Vídeo em breve", ""
    return f"""<details class="qa" id="{pergunta["slug"]}" data-topic="{pergunta["tema"]}" data-video="{video}" data-poster="{capa}">
  <summary>
    <span class="qa-num" aria-hidden="true">{numero:02d}</span>
    <span class="qa-q">{escape(pergunta["pergunta"])}</span>
    <span class="qa-meta">{escape(tema)} · {meta}</span>
  </summary>
  <div class="qa-body">
    {respostas}
    <p class="qa-links">{links}</p>
    {transcricao}
  </div>
</details>"""


def secao_duvidas(destino, raiz: str, valores: dict) -> str:
    perguntas = "\n".join(_pergunta(numero, p, destino, raiz) for numero, p in enumerate(PERGUNTAS, 1))
    filtros = "".join(
        f'<button type="button" data-topic="{chave}" aria-pressed="false">{escape(nome)}</button>'
        for chave, (nome, _) in TEMAS.items()
    )
    return preencher(parte("duvidas"), {**valores, "total": len(PERGUNTAS), "filtros": filtros, "perguntas": perguntas})


# Serviços -------------------------------------------------------------------


def _detalhes_servico(servico: dict, destino, raiz: str) -> str:
    etiquetas = "".join(f"<li>{escape(item)}</li>" for item in servico["para_quem"])
    video, capa = _arquivos_do_video(servico["video"], destino, raiz)
    rotulo_video = "Assistir vídeo explicativo" if video else "Vídeo explicativo (em breve)"
    whatsapp = ESCRITORIO.whatsapp_url(f"Olá! Vim pelo site e gostaria de falar sobre {servico['nome']}.")
    return f"""<p class="servico-resumo">{escape(servico["resumo"])}</p>
<p class="servico-rotulo">Para quem é</p>
<ul class="servico-etiquetas">{etiquetas}</ul>
<p class="servico-ajuda"><strong>Como ajudamos:</strong> {escape(servico["como_ajudamos"])}</p>
<div class="servico-video" hidden></div>
<p class="servico-acoes">
  <a class="button" href="{destino.url("duvidas", raiz)}#{servico["video"]}" data-video-inline="{video}" data-poster="{capa}">
    <span aria-hidden="true">▶</span> {rotulo_video}
  </a>
  <a class="button button-outline" href="{escape(whatsapp)}" target="_blank" rel="noopener">Falar sobre o meu caso</a>
</p>"""


def servicos_em_cards(destino, raiz: str) -> str:
    """Cards da Home: só o nome; o conteúdo abre no lugar ao clicar."""
    cards = [
        f"""<details class="servico-card" name="servicos">
  <summary>
    <h3>{escape(servico["nome"])}</h3>
    <span class="servico-card-sinal" aria-hidden="true"></span>
  </summary>
  <div class="servico-card-corpo">
    {_detalhes_servico(servico, destino, raiz)}
  </div>
</details>"""
        for servico in SERVICOS
    ]
    return '<div class="servicos-resumo">\n' + "\n".join(cards) + "\n</div>"


def servicos_completos(destino, raiz: str) -> str:
    """Página de serviços: índice no topo e um bloco por serviço."""
    indice = "".join(f'<a href="#{s["slug"]}">{escape(s["nome"])}</a>' for s in SERVICOS)
    blocos = "".join(
        f"""<article class="servico" id="{s["slug"]}">
  <h2>{escape(s["nome"])}</h2>
  {_detalhes_servico(s, destino, raiz)}
</article>"""
        for s in SERVICOS
    )
    return f'<nav class="servicos-indice" aria-label="Serviços nesta página">{indice}</nav>\n{blocos}'


# Dados estruturados para buscadores ----------------------------------------


def dados_estruturados() -> str:
    dados = {
        "@context": "https://schema.org",
        "@type": "LegalService",
        "name": ESCRITORIO.nome,
        "description": "Escritório de advocacia em Direito Previdenciário e Seguridade Social.",
        "url": URL_SITE,
        "telephone": "+55 " + ESCRITORIO.whatsapp_exibicao.replace("(", "").replace(")", ""),
        "email": ESCRITORIO.email,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": ESCRITORIO.rua,
            "addressLocality": ESCRITORIO.cidade,
            "addressRegion": ESCRITORIO.uf,
            "postalCode": ESCRITORIO.cep,
            "addressCountry": "BR",
        },
        "openingHoursSpecification": [
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                "opens": ESCRITORIO.abre,
                "closes": ESCRITORIO.fecha,
            }
        ],
        "areaServed": "Ji-Paraná e região, Rondônia",
        "sameAs": [ESCRITORIO.instagram_url],
    }
    return json.dumps(dados, ensure_ascii=False, indent=2)
