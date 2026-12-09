"""Destinos de publicação.

O mesmo conteúdo de `fonte/` é montado para dois destinos com regras diferentes
de endereço: o site estático (arquivos .html) e o tema WordPress (PHP).
"""

from ferramentas.config import MENU, PAGINAS_EXTRAS

_PAGINAS = {chave: (arquivo, caminho) for chave, _, arquivo, caminho in MENU}
_PAGINAS.update({chave: (arquivo, caminho) for chave, arquivo, caminho in PAGINAS_EXTRAS})


class DestinoEstatico:
    nome = "estatico"

    def url(self, pagina: str, raiz: str) -> str:
        arquivo = _PAGINAS[pagina][0]
        # A Home é o endereço raiz do site (fernandesesa.com.br/), sem "index.html".
        if arquivo == "index.html":
            return raiz or "./"
        return raiz + arquivo

    def url_artigo(self, slug: str, raiz: str) -> str:
        return f"{raiz}blog/{slug}.html"

    def assets(self, raiz: str) -> str:
        return raiz + "assets/"

    def atual(self, pagina: str, ativo: str) -> str:
        return ' aria-current="page"' if pagina == ativo else ""


class DestinoWordPress:
    nome = "wordpress"

    def url(self, pagina: str, raiz: str = "") -> str:
        return f"<?php echo esc_url( home_url( '{_PAGINAS[pagina][1]}' ) ); ?>"

    def url_artigo(self, slug: str, raiz: str = "") -> str:
        # fs_link_artigo() procura o post pelo slug; se não existir, aponta para o blog.
        return f"<?php echo esc_url( fs_link_artigo( '{slug}' ) ); ?>"

    def assets(self, raiz: str = "") -> str:
        return "<?php echo esc_url( get_template_directory_uri() ); ?>/assets/"

    def atual(self, pagina: str, ativo: str = "") -> str:
        # fs_pagina_atual() fica no functions.php do tema e decide em tempo de execução.
        return f"<?php fs_pagina_atual( '{pagina}' ); ?>"


def links_das_paginas(destino, raiz: str) -> dict:
    """Marcadores `{{ url_<pagina> }}` para todas as páginas do site."""
    return {f"url_{pagina}": destino.url(pagina, raiz) for pagina in _PAGINAS}


def menu(destino, raiz: str, ativo: str = "") -> str:
    itens = [
        f'<a href="{destino.url(chave, raiz)}"{destino.atual(chave, ativo)}>{rotulo}</a>'
        for chave, rotulo, _, _ in MENU
    ]
    return "\n".join(itens)
