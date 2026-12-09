"""Configuração central: caminhos do projeto, dados do escritório e menu.

Valores que mudam por ambiente (como a URL pública) vêm do arquivo `.env`.
Veja `.env.example`.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parents[1]
FONTE = RAIZ / "fonte"
ASSETS = RAIZ / "assets"
DIST = RAIZ / "dist"


def _carregar_env(arquivo: Path = RAIZ / ".env") -> None:
    """Lê pares CHAVE=valor do .env sem sobrescrever variáveis já definidas."""
    if not arquivo.exists():
        return
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip().strip("\"'"))


_carregar_env()

# Variável vazia (comum no CI) conta como não definida.
URL_SITE = os.environ.get("SITE_URL") or "https://fernandesesa.com.br/"
URL_SITE = URL_SITE.rstrip("/") + "/"
# Citado na política de privacidade (seção "Com quem compartilhamos").
HOSPEDAGEM = os.environ.get("HOSPEDAGEM") or "Hostinger (Hostinger International Ltd.)"
# Crédito do rodapé. Com DESENVOLVEDOR_URL vazio, o nome aparece só como texto.
DESENVOLVEDOR_NOME = os.environ.get("DESENVOLVEDOR_NOME", "JL Inovações Tecnológicas").strip()
DESENVOLVEDOR_URL = os.environ.get("DESENVOLVEDOR_URL", "https://jlinovatec.com.br/").strip()


@dataclass(frozen=True)
class Escritorio:
    nome: str = "Fernandes & Sá Advocacia"
    whatsapp: str = "5569992978268"
    whatsapp_exibicao: str = "(69) 99297-8268"
    email: str = "advocaciafernandesesa@gmail.com"
    instagram_usuario: str = "fernandesesa.adv"
    rua: str = "Rua Raimundo Alves de Abreu da Silva, 255"
    bairro: str = "Centro"
    cidade: str = "Ji-Paraná"
    uf: str = "RO"
    cep: str = "76900-020"
    abre: str = "08:00"
    fecha: str = "18:00"
    horario_texto: str = "Segunda a sexta, das 8h às 18h"
    horario_fim_de_semana: str = "Sábado e domingo: fechado"

    @property
    def instagram_url(self) -> str:
        return f"https://www.instagram.com/{self.instagram_usuario}/"

    @property
    def endereco_linha1(self) -> str:
        return self.rua

    @property
    def endereco_linha2(self) -> str:
        return f"{self.bairro}, {self.cidade} – {self.uf}, CEP {self.cep}"

    @property
    def endereco_completo(self) -> str:
        return f"{self.rua}, {self.bairro}, {self.cidade} - {self.uf}, {self.cep}"

    def whatsapp_url(self, mensagem: str = "Olá! Vim pelo site e gostaria de agendar um atendimento.") -> str:
        return f"https://wa.me/{self.whatsapp}?text={quote(mensagem)}"

    @property
    def rota_google_maps(self) -> str:
        return f"https://www.google.com/maps/dir/?api=1&destination={quote(self.endereco_completo)}"

    @property
    def rota_waze(self) -> str:
        return f"https://waze.com/ul?q={quote(self.endereco_completo)}&navigate=yes"

    @property
    def mapa_incorporado(self) -> str:
        return f"https://maps.google.com/maps?q={quote(self.endereco_completo)}&z=16&output=embed"


ESCRITORIO = Escritorio()


@dataclass(frozen=True)
class Sociedade:
    """Sociedade individual de advocacia de cada sócio; juntas atuam como Fernandes & Sá."""

    chave: str
    razao_social: str
    nome: str
    cnpj: str
    advogado: str
    oab: str


SOCIEDADES = (
    Sociedade(
        chave="lucas",
        razao_social="LUCAS FERNANDES SOCIEDADE INDIVIDUAL DE ADVOCACIA",
        nome="Lucas Fernandes Sociedade Individual de Advocacia",
        cnpj="66.766.156/0001-96",
        advogado="Dr. Lucas Renan Antunes Fernandes",
        oab="OAB/RO 11772",
    ),
    Sociedade(
        chave="matheus",
        razao_social="MATHEUS SÁ SOCIEDADE INDIVIDUAL DE ADVOCACIA",
        nome="Matheus Sá Sociedade Individual de Advocacia",
        cnpj="67.231.645/0001-06",
        advogado="Dr. Matheus Sá Santos",
        oab="OAB/RO 15992",
    ),
)

# Chave, rótulo, arquivo no site estático e caminho no WordPress.
# (chave, rótulo, endereço no site estático, endereço no WordPress)
MENU = [
    ("inicio", "Home", "", "/"),
    ("servicos", "Nossos serviços", "servicos/", "/servicos/"),
    ("profissionais", "Profissionais", "profissionais/", "/profissionais/"),
    ("duvidas", "Dúvidas em vídeo", "duvidas/", "/duvidas/"),
    ("blog", "Blog", "blog/", "/blog/"),
    ("contato", "Contato", "contato/", "/contato/"),
]

# Páginas fora do menu, mas com endereço próprio.
PAGINAS_EXTRAS = [
    ("privacidade", "privacidade/", "/privacidade/"),
    ("cookies", "cookies/", "/cookies/"),
]

SCRIPTS = ["menu", "capa", "servicos", "noticias", "duvidas", "horario", "email"]
