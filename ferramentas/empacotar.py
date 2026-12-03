"""Gera os pacotes de publicação em dist/.

    dist/site-estatico.zip       conteúdo para a pasta public_html da hospedagem
    dist/tema-wordpress.zip      tema para Aparência > Temas > Adicionar novo > Enviar tema
    dist/artigos-iniciais.xml    artigos do blog para Ferramentas > Importar > WordPress

Uso:
    python -m ferramentas.empacotar
"""

import shutil
from pathlib import Path

from ferramentas.config import DIST
from ferramentas.site.construir import construir_site
from ferramentas.wordpress.artigos import exportar
from ferramentas.wordpress.tema import construir_tema


def _zipar(pasta: Path, arquivo_zip: Path, com_pasta_raiz: bool) -> Path:
    """Compacta `pasta`. Com `com_pasta_raiz`, o zip guarda a própria pasta (exigência do WordPress)."""
    base = pasta.parent if com_pasta_raiz else pasta
    destino = shutil.make_archive(
        str(arquivo_zip.with_suffix("")),
        "zip",
        root_dir=base,
        base_dir=pasta.name if com_pasta_raiz else ".",
    )
    return Path(destino)


def empacotar() -> list[Path]:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    site = DIST / "site"
    construir_site(site)
    tema = construir_tema(DIST / "wordpress" / "fernandes-sa")

    return [
        _zipar(site, DIST / "site-estatico.zip", com_pasta_raiz=False),
        _zipar(tema, DIST / "tema-wordpress.zip", com_pasta_raiz=True),
        exportar(DIST / "artigos-iniciais.xml"),
    ]


def main() -> None:
    for arquivo in empacotar():
        print(f"{arquivo.relative_to(DIST.parent)}  ({arquivo.stat().st_size / 1_048_576:.1f} MB)")


if __name__ == "__main__":
    main()
