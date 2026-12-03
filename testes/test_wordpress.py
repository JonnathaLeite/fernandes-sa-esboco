"""Verificações do tema WordPress e da exportação dos artigos."""

import shutil
import subprocess
import xml.dom.minidom

import pytest

from ferramentas.wordpress.artigos import exportar
from ferramentas.wordpress.tema import construir_tema


@pytest.fixture(scope="module")
def tema(tmp_path_factory):
    return construir_tema(tmp_path_factory.mktemp("wp") / "fernandes-sa")


def test_arquivos_obrigatorios(tema):
    for nome in ("style.css", "functions.php", "index.php", "header.php", "footer.php", "screenshot.jpg"):
        assert (tema / nome).exists(), nome
    assert "Theme Name: Fernandes & Sá Advocacia" in (tema / "style.css").read_text(encoding="utf-8")


def test_modelos_para_cada_pagina(tema):
    for nome in ("front-page", "page-servicos", "page-profissionais", "page-duvidas", "page-contato", "home", "single"):
        assert (tema / f"{nome}.php").exists(), nome


def test_sem_marcadores_nem_links_estaticos(tema):
    for arquivo in tema.rglob("*.php"):
        texto = arquivo.read_text(encoding="utf-8")
        assert "{{" not in texto, arquivo.name
        assert not any(f'href="{p}.html' in texto for p in ("index", "servicos", "contato", "blog")), arquivo.name


@pytest.mark.skipif(not shutil.which("php"), reason="PHP não instalado")
def test_php_sem_erros_de_sintaxe(tema):
    for arquivo in tema.rglob("*.php"):
        resultado = subprocess.run(["php", "-l", str(arquivo)], capture_output=True, text=True)
        assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def test_exportacao_dos_artigos(tmp_path):
    arquivo = exportar(tmp_path / "artigos.xml")
    documento = xml.dom.minidom.parse(str(arquivo))
    itens = documento.getElementsByTagName("item")
    assert len(itens) >= 3
    for item in itens:
        assert item.getElementsByTagName("wp:post_type")[0].firstChild.data == "post"
        assert item.getElementsByTagName("content:encoded")[0].firstChild.data.strip()
