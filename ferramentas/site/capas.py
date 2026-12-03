"""Gera as capas dos artigos do blog e a imagem de compartilhamento do site.

As capas usam o campo `titulo_capa` de cada artigo em `fonte/blog/`. O trecho
entre asteriscos fica em dourado: `*Pente-fino* do INSS`.

Uso:
    python -m ferramentas.site.capas [--serif-font arquivo.ttf] [--sans-font arquivo.ttf]
"""

import argparse
import re

from PIL import Image, ImageDraw

from ferramentas.config import ASSETS, ESCRITORIO
from ferramentas.graficos import BRANCO, CREME, FUNDO, SEM_SERIFA, SERIFADAS, VINHO, achar_fonte, fonte, foto_lateral
from ferramentas.site.documentos import documentos

DOURADO = "#d9b77e"
CAPA = (1200, 675)
COMPARTILHAMENTO = (1200, 630)


def _palavras_com_destaque(titulo: str) -> list[tuple[str, bool]]:
    palavras = []
    for indice, trecho in enumerate(re.split(r"\*", titulo)):
        palavras += [(palavra, indice % 2 == 1) for palavra in trecho.split()]
    return palavras


def _linhas(draw, palavras, fonte_titulo, largura) -> list[list[tuple[str, bool]]]:
    linhas, atual = [], []
    for palavra in palavras:
        tentativa = " ".join(p for p, _ in atual + [palavra])
        if atual and draw.textlength(tentativa, font=fonte_titulo) > largura:
            linhas.append(atual)
            atual = [palavra]
        else:
            atual.append(palavra)
    linhas.append(atual)
    return linhas


def desenhar_capa(titulo: str, rotulo: str, foto: str, serif: str, sans: str, tamanho=CAPA) -> Image.Image:
    largura, altura = tamanho
    lado = int(largura * 0.42)
    imagem = Image.new("RGB", tamanho, FUNDO)
    imagem.paste(foto_lateral(foto, (lado, altura)), (largura - lado, 0))
    draw = ImageDraw.Draw(imagem)
    draw.rectangle((0, 0, 12, altura), fill=VINHO)

    pequena = fonte(sans, 22, 600)
    draw.text((64, 56), f"@{ESCRITORIO.instagram_usuario}", font=pequena, fill=CREME)
    draw.text((64, 120), rotulo.upper(), font=pequena, fill=DOURADO)

    titulo_fonte = fonte(serif, 66)
    y = 170
    for linha in _linhas(draw, _palavras_com_destaque(titulo), titulo_fonte, largura - lado - 120):
        x = 64
        for palavra, destaque in linha:
            draw.text((x, y), palavra, font=titulo_fonte, fill=DOURADO if destaque else BRANCO)
            x += draw.textlength(palavra + " ", font=titulo_fonte)
        y += 80

    draw.rectangle((64, altura - 110, 120, altura - 106), fill=DOURADO)
    draw.text((64, altura - 86), "FERNANDES & SÁ  •  ADVOCACIA", font=pequena, fill=CREME)
    return imagem


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera as capas do blog e a imagem de compartilhamento.")
    parser.add_argument("--serif-font")
    parser.add_argument("--sans-font")
    args = parser.parse_args()
    serif = achar_fonte(args.serif_font, SERIFADAS, "--serif-font")
    sans = achar_fonte(args.sans_font, SEM_SERIFA, "--sans-font")

    pasta = ASSETS / "img" / "blog"
    pasta.mkdir(parents=True, exist_ok=True)
    for artigo in documentos("blog"):
        rotulo = f"Artigo · {artigo.meta['tema']}"
        capa = desenhar_capa(artigo.meta["titulo_capa"], rotulo, artigo.meta["foto"], serif, sans)
        capa.save(pasta / f"{artigo.caminho.stem}.webp", quality=84)
        print("capa:", artigo.caminho.stem)

    imagem = desenhar_capa(
        "Direito *Previdenciário* em Ji-Paraná", ESCRITORIO.nome, "arquitetura.webp", serif, sans, COMPARTILHAMENTO
    )
    imagem.save(ASSETS / "img" / "compartilhar.webp", quality=84)
    print("imagem de compartilhamento atualizada")


if __name__ == "__main__":
    main()
