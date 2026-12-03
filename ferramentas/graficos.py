"""Recursos visuais compartilhados pelos geradores de capas e de vídeos."""

from contextlib import suppress

from PIL import Image, ImageFont, ImageOps

from ferramentas.config import ASSETS

FUNDO = "#2b2024"
VINHO = "#792930"
CREME = "#f7e8e7"
BRANCO = "#fefefe"

SERIFADAS = ("Gelasio[wght].ttf", "georgia.ttf", "Georgia.ttf", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf")
SEM_SERIFA = ("DMSans[opsz,wght].ttf", "arial.ttf", "Arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf")


def achar_fonte(caminho: str | None, candidatas: tuple, opcao: str) -> str:
    """Usa o arquivo informado ou a primeira fonte instalada da lista."""
    for candidata in [caminho] if caminho else candidatas:
        try:
            ImageFont.truetype(candidata, 20)
            return candidata
        except OSError:
            continue
    raise SystemExit(f"Fonte indisponível. Informe um arquivo .ttf com {opcao}.")


def fonte(caminho: str, tamanho: int, peso: int | None = None) -> ImageFont.FreeTypeFont:
    """Carrega a fonte e, se for variável, aplica o peso pedido."""
    carregada = ImageFont.truetype(caminho, tamanho)
    if peso:
        eixos = [peso] if "Gelasio" in caminho else [14, peso]
        with suppress(OSError):  # fonte estática: vale o peso do próprio arquivo
            carregada.set_variation_by_axes(eixos)
    return carregada


def quebrar_texto(draw, texto: str, fonte_texto, largura: int) -> str:
    """Quebra o texto em linhas que cabem na largura."""
    linhas, linha = [], ""
    for palavra in texto.split():
        tentativa = f"{linha} {palavra}".strip()
        if linha and draw.textlength(tentativa, font=fonte_texto) > largura:
            linhas.append(linha)
            linha = palavra
        else:
            linha = tentativa
    linhas.append(linha)
    return "\n".join(linhas)


def foto_lateral(foto: str, tamanho: tuple[int, int], centro=(0.6, 0.5), opacidade=0.3) -> Image.Image:
    """Recorte da foto tingido de vinho, usado no lado direito das artes."""
    recorte = ImageOps.fit(Image.open(ASSETS / "img" / foto).convert("RGB"), tamanho, centering=centro)
    return Image.blend(recorte, Image.new("RGB", recorte.size, "#53242d"), opacidade)
