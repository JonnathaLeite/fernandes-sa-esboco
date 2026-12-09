"""Gera um vídeo curto (e a imagem de capa) para cada pergunta frequente.

Requisitos: Pillow e FFmpeg disponível no terminal.

Uso:
    python -m ferramentas.videos.gerar                 # todas as perguntas
    python -m ferramentas.videos.gerar --apenas bpc    # uma pergunta
    python -m ferramentas.videos.gerar --em-breve      # só as capas "Em breve"
    Opções: --saida pasta, --serif-font arquivo.ttf, --sans-font arquivo.ttf
"""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from ferramentas.config import ASSETS, ESCRITORIO
from ferramentas.conteudo.perguntas import PERGUNTAS, TEMAS
from ferramentas.graficos import (
    BRANCO,
    CREME,
    FUNDO,
    SEM_SERIFA,
    SERIFADAS,
    VINHO,
    achar_fonte,
    fonte,
    foto_lateral,
    quebrar_texto,
)

LARGURA, ALTURA = 1280, 720
ROSA, ROSA_CLARO = "#dc9096", "#f0aeb4"
TRANSICAO = 0.6  # segundos de fusão entre telas
DURACOES = [5.5, 9, 9, 9, 6]  # pergunta, três respostas, contato


def _bloco_de_texto(draw, texto, posicao, fonte_texto, largura, cor, espacamento) -> int:
    """Escreve o texto quebrado em linhas e devolve a coordenada y do fim do bloco."""
    conteudo = quebrar_texto(draw, texto, fonte_texto, largura)
    draw.multiline_text(posicao, conteudo, font=fonte_texto, fill=cor, spacing=espacamento)
    return draw.multiline_textbbox(posicao, conteudo, font=fonte_texto, spacing=espacamento)[3]


class Quadros:
    """Desenha as telas de um vídeo no visual do escritório."""

    def __init__(self, pergunta: dict, serif: str, sans: str):
        self.pergunta = pergunta
        self.serif = serif
        self.sans = sans
        self.tema, self.foto = TEMAS[pergunta["tema"]]
        self.total = len(DURACOES)

    def _base(self):
        imagem = Image.new("RGB", (LARGURA, ALTURA), FUNDO)
        imagem.paste(foto_lateral(self.foto, (516, ALTURA), centro=(0.58, 0.5), opacidade=0.25), (764, 0))
        draw = ImageDraw.Draw(imagem)
        draw.rectangle((0, 0, 13, ALTURA), fill=VINHO)
        draw.rectangle((64, 64, 128, 69), fill=ROSA)
        return imagem, draw

    def _rodape(self, draw, etapa: int) -> None:
        for indice in range(self.total):
            x = 66 + indice * 60
            cor = "#eeabb1" if indice <= etapa else "#73535b"
            draw.rounded_rectangle((x, 602, x + 44, 608), 3, fill=cor)
        draw.text((65, 642), "FERNANDES & SÁ  •  ADVOCACIA", font=fonte(self.sans, 20, 600), fill=CREME)

    def pergunta_inicial(self):
        imagem, draw = self._base()
        draw.text(
            (65, 95), f"PERGUNTA FREQUENTE  ·  {self.tema.upper()}", font=fonte(self.sans, 23, 600), fill=ROSA_CLARO
        )
        _bloco_de_texto(draw, self.pergunta["pergunta"], (64, 190), fonte(self.serif, 60), 640, BRANCO, 10)
        self._rodape(draw, 0)
        return imagem

    def em_breve(self):
        """Capa provisória enquanto o vídeo do escritório não fica pronto."""
        imagem, draw = self._base()
        draw.text(
            (65, 95), f"PERGUNTA FREQUENTE  ·  {self.tema.upper()}", font=fonte(self.sans, 23, 600), fill=ROSA_CLARO
        )
        fim = _bloco_de_texto(draw, self.pergunta["pergunta"], (64, 190), fonte(self.serif, 60), 640, BRANCO, 10)
        selo = fonte(self.sans, 26, 700)
        texto = "EM BREVE"
        largura = draw.textlength(texto, font=selo) + 2 * 30
        topo = fim + 44
        draw.rounded_rectangle((64, topo, 64 + largura, topo + 58), 29, fill=ROSA)
        draw.text((94, topo + 14), texto, font=selo, fill=FUNDO)
        draw.text((64, topo + 82), "Vídeo em produção pelo escritório.", font=fonte(self.sans, 26), fill=CREME)
        draw.text((65, 642), "FERNANDES & SÁ  •  ADVOCACIA", font=fonte(self.sans, 20, 600), fill=CREME)
        return imagem

    def resposta(self, numero: int, titulo: str, texto: str):
        imagem, draw = self._base()
        draw.text((65, 95), f"{numero} DE 3  ·  {self.tema.upper()}", font=fonte(self.sans, 23, 600), fill=ROSA_CLARO)
        fim = _bloco_de_texto(draw, titulo, (64, 200), fonte(self.serif, 60), 650, BRANCO, 8)
        _bloco_de_texto(draw, texto, (68, fim + 28), fonte(self.sans, 31), 629, CREME, 12)
        self._rodape(draw, numero)
        return imagem

    def contato(self):
        imagem, draw = self._base()
        draw.text((65, 95), "CADA CASO TEM SUAS PARTICULARIDADES", font=fonte(self.sans, 23, 600), fill=ROSA_CLARO)
        fim = _bloco_de_texto(draw, "Converse com o escritório", (64, 200), fonte(self.serif, 60), 650, BRANCO, 8)
        y = fim + 40
        for rotulo, valor in (
            ("WhatsApp", ESCRITORIO.whatsapp_exibicao),
            ("Instagram", f"@{ESCRITORIO.instagram_usuario}"),
        ):
            draw.text((68, y), rotulo.upper(), font=fonte(self.sans, 20, 600), fill=ROSA_CLARO)
            draw.text((68, y + 28), valor, font=fonte(self.sans, 34, 600), fill=BRANCO)
            y += 92
        self._rodape(draw, self.total - 1)
        return imagem

    def todos(self) -> list:
        respostas = [self.resposta(i + 1, titulo, texto) for i, (titulo, texto) in enumerate(self.pergunta["telas"])]
        return [self.pergunta_inicial(), *respostas, self.contato()]


def _comando_ffmpeg(imagens: list[Path], destino: Path) -> list[str]:
    """Une as telas com fusão suave (xfade) num MP4 leve, pronto para a web."""
    comando = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for imagem, segundos in zip(imagens, DURACOES, strict=True):
        comando += ["-loop", "1", "-t", str(segundos), "-i", str(imagem)]
    filtros = [f"[{i}:v]fps=24,format=yuv420p,setsar=1[s{i}]" for i in range(len(imagens))]
    anterior, inicio = "s0", 0.0
    for i in range(1, len(imagens)):
        inicio += DURACOES[i - 1] - TRANSICAO
        filtros.append(f"[{anterior}][s{i}]xfade=transition=fade:duration={TRANSICAO}:offset={inicio:.2f}[x{i}]")
        anterior = f"x{i}"
    comando += ["-filter_complex", ";".join(filtros), "-map", f"[{anterior}]"]
    comando += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p"]
    comando += ["-movflags", "+faststart", str(destino)]
    return comando


def gerar_video(pergunta: dict, pasta: Path, serif: str, sans: str) -> None:
    telas = Quadros(pergunta, serif, sans).todos()
    with TemporaryDirectory() as temporaria:
        imagens = []
        for indice, tela in enumerate(telas):
            arquivo = Path(temporaria) / f"{indice}.png"
            tela.save(arquivo)
            imagens.append(arquivo)
        subprocess.run(_comando_ffmpeg(imagens, pasta / f"{pergunta['slug']}.mp4"), check=True)
    telas[0].save(pasta / f"{pergunta['slug']}.webp", quality=82)


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera os vídeos das perguntas frequentes.")
    parser.add_argument("--serif-font")
    parser.add_argument("--sans-font")
    parser.add_argument("--saida", type=Path, default=ASSETS / "videos")
    parser.add_argument("--apenas", help="Gera só a pergunta com este slug.")
    parser.add_argument("--em-breve", action="store_true", help="Gera só as capas provisórias 'Em breve'.")
    args = parser.parse_args()
    serif = achar_fonte(args.serif_font, SERIFADAS, "--serif-font")
    sans = achar_fonte(args.sans_font, SEM_SERIFA, "--sans-font")
    pasta = args.saida.resolve()
    pasta.mkdir(parents=True, exist_ok=True)
    for pergunta in PERGUNTAS:
        if args.apenas and pergunta["slug"] != args.apenas:
            continue
        if args.em_breve:
            Quadros(pergunta, serif, sans).em_breve().save(pasta / f"{pergunta['slug']}-em-breve.webp", quality=82)
            print("em breve:", pergunta["slug"])
            continue
        gerar_video(pergunta, pasta, serif, sans)
        print("vídeo:", pergunta["slug"])


if __name__ == "__main__":
    main()
