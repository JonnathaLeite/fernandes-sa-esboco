"""Gera o tema WordPress com o mesmo visual e conteúdo do site estático.

As páginas institucionais viram modelos do tema (front-page.php, page-servicos.php...).
Os artigos do blog passam a ser posts do WordPress, publicados pelo painel.

Uso:
    python -m ferramentas.wordpress.tema [--saida dist/wordpress/fernandes-sa]
"""

import argparse
import shutil
from hashlib import sha1
from pathlib import Path

from ferramentas.config import ASSETS, DIST, FONTE, MENU, PAGINAS_EXTRAS, SCRIPTS, URL_SITE
from ferramentas.site import componentes
from ferramentas.site.construir import valores_comuns
from ferramentas.site.destinos import DestinoWordPress
from ferramentas.site.documentos import documentos, parte, preencher

DESTINO = DestinoWordPress()
VERSAO_TEMA = "1.0.0"
PASTA_PADRAO = DIST / "wordpress" / "fernandes-sa"
PASTA_MODELOS = FONTE / "wordpress"

LISTA_HOME = "<?php get_template_part( 'partes/lista-artigos', null, array( 'quantidade' => 3 ) ); ?>"
LISTA_RELACIONADOS = (
    "<?php get_template_part( 'partes/lista-artigos', null, array( 'quantidade' => 2, 'excluir' => get_the_ID() ) ); ?>"
)

# Campos do artigo preenchidos pelo WordPress em tempo de execução.
CAMPOS_DO_ARTIGO = {
    "data": "<?php echo esc_attr( get_the_date( 'Y-m-d' ) ); ?>",
    "data_extenso": "<?php echo esc_html( get_the_date( 'j \\d\\e F \\d\\e Y' ) ); ?>",
    "autor": "<?php the_author(); ?>",
    "leitura": "<?php echo esc_html( fs_tempo_leitura() ); ?>",
    "imagem_destaque": "<?php fs_imagem_do_artigo( 'artigo-capa' ); ?>",
    "corpo": "<?php the_content(); ?>",
    "relacionados": LISTA_RELACIONADOS,
}


def _versao() -> str:
    """Muda sempre que CSS ou JS mudam, para o navegador baixar a versão nova."""
    soma = sha1()
    for arquivo in sorted(ASSETS.glob("css/*.css")) + sorted(ASSETS.glob("js/*.js")):
        soma.update(arquivo.read_bytes())
    return soma.hexdigest()[:8]


def _capa(valores: dict, titulo: str, sobretitulo: str, chamada: str, foto: str) -> str:
    dados = {**valores, "titulo": titulo, "sobretitulo": sobretitulo, "chamada": chamada, "capa": foto}
    return preencher(parte("capa-pagina"), dados)


def _modelo_de_pagina(descricao: str, corpo: str) -> str:
    return f"""<?php
/**
 * {descricao}
 *
 * @package FernandesSa
 */

get_header();
?>
<main id="conteudo">
{corpo}
</main>
<?php
get_footer();
"""


def _capa_da_pagina(valores: dict, meta: dict) -> str:
    if not meta.get("capa"):
        return ""
    return _capa(valores, meta["titulo"], meta["sobretitulo"], meta["chamada"], meta["capa"])


def _paginas_php(paginas: dict) -> str:
    """Lista PHP `'slug' => 'Título'` das páginas criadas na ativação do tema."""
    titulos = {chave: rotulo for chave, rotulo, _, _ in MENU}
    titulos["inicio"] = "Início"
    for chave, _, _ in PAGINAS_EXTRAS:
        titulos[chave] = paginas[chave].meta["titulo"]
    return "\n".join(f"\t'{chave}' => '{titulo}'," for chave, titulo in titulos.items())


def _gravar(arquivo: Path, conteudo: str) -> None:
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(conteudo, encoding="utf-8")


def construir_tema(saida: Path = PASTA_PADRAO) -> Path:
    if saida.exists():
        shutil.rmtree(saida)
    shutil.copytree(ASSETS, saida / "assets")

    valores = valores_comuns(DESTINO, "")
    valores["cabecalho"] = preencher(parte("cabecalho"), valores)
    valores["rodape"] = preencher(parte("rodape"), valores)

    paginas = {pagina.caminho.stem: pagina for pagina in documentos("paginas")}

    # Páginas institucionais viram modelos fixos; a lista do blog é o home.php.
    for chave, pagina in paginas.items():
        if chave == "blog":
            continue
        capa = _capa_da_pagina(valores, pagina.meta)
        conteudo = preencher(pagina.corpo, {**valores, "ultimas_noticias": LISTA_HOME})
        nome = "front-page.php" if chave == "index" else f"page-{chave}.php"
        _gravar(saida / nome, _modelo_de_pagina(f"Página: {pagina.meta['titulo']}.", f"{capa}\n{conteudo}"))

    capa_do_blog = _capa_da_pagina(valores, paginas["blog"].meta)
    capas = {
        "home.php": capa_do_blog,
        "index.php": capa_do_blog,
        "single.php": _capa(
            valores,
            "<?php the_title(); ?>",
            "<?php echo esc_html( fs_tema_do_artigo() ); ?>",
            "<?php echo esc_html( get_the_excerpt() ); ?>",
            "documentos.webp",
        ),
        "page.php": _capa(valores, "<?php the_title(); ?>", "Fernandes &amp; Sá Advocacia", "", "arquitetura.webp"),
        "404.php": _capa(
            valores,
            "Página não encontrada",
            "Erro 404",
            "O endereço pode ter mudado ou não existe mais.",
            "arquitetura.webp",
        ),
    }
    extras = {
        **valores,
        "versao": _versao(),
        "versao_tema": VERSAO_TEMA,
        "url_site": URL_SITE,
        "paginas_php": _paginas_php(paginas),
        "scripts_php": ", ".join(f"'{nome}'" for nome in SCRIPTS),
        "dados_estruturados": componentes.dados_estruturados(),
        "artigo": preencher(parte("artigo"), {**valores, **CAMPOS_DO_ARTIGO}),
    }
    for modelo in sorted(PASTA_MODELOS.rglob("*")):
        destino = saida / modelo.relative_to(PASTA_MODELOS)
        if modelo.is_dir():
            continue
        if modelo.suffix in {".php", ".css"}:
            texto = preencher(modelo.read_text(encoding="utf-8"), {**extras, "capa": capas.get(modelo.name, "")})
            _gravar(destino, texto)
        else:
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(modelo, destino)
    return saida


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera o tema WordPress a partir de fonte/.")
    parser.add_argument("--saida", type=Path, default=PASTA_PADRAO)
    args = parser.parse_args()
    pasta = construir_tema(args.saida.resolve())
    print(f"tema gerado em {pasta}")


if __name__ == "__main__":
    main()
