"""Leitura dos arquivos de `fonte/` e preenchimento de marcadores `{{ nome }}`."""

import re
from dataclasses import dataclass
from pathlib import Path

from ferramentas.config import FONTE

MARCADOR = re.compile(r"{{\s*([\w-]+)\s*}}")
METADADOS = re.compile(r"\A\s*<!--(.*?)-->\s*", re.S)


@dataclass
class Documento:
    meta: dict
    corpo: str
    caminho: Path


def ler_documento(caminho: Path) -> Documento:
    """Separa o bloco de metadados (comentário inicial `chave: valor`) do conteúdo."""
    texto = caminho.read_text(encoding="utf-8")
    bloco = METADADOS.match(texto)
    if not bloco:
        raise ValueError(f"{caminho}: faltam os metadados no início do arquivo.")
    meta = {}
    for linha in bloco.group(1).strip().splitlines():
        chave, _, valor = linha.partition(":")
        meta[chave.strip()] = valor.strip()
    return Documento(meta=meta, corpo=texto[bloco.end() :].strip(), caminho=caminho)


def preencher(modelo: str, valores: dict) -> str:
    """Substitui cada `{{ nome }}`; marcador sem valor é erro, para não publicar lixo."""

    def trocar(achado):
        nome = achado.group(1)
        if nome not in valores:
            raise KeyError(f"Marcador sem valor: {{{{ {nome} }}}}")
        return str(valores[nome])

    return MARCADOR.sub(trocar, modelo)


def parte(nome: str) -> str:
    return (FONTE / "partes" / f"{nome}.html").read_text(encoding="utf-8")


def icones() -> dict:
    """Ícones SVG de `fonte/partes/icones/`, disponíveis como `{{ icone_<nome> }}`."""
    pasta = FONTE / "partes" / "icones"
    return {f"icone_{svg.stem}": svg.read_text(encoding="utf-8").strip() for svg in sorted(pasta.glob("*.svg"))}


def documentos(pasta: str) -> list[Documento]:
    return [ler_documento(caminho) for caminho in sorted((FONTE / pasta).glob("*.html"))]
