"""Comportamento das páginas no navegador (Chromium via Playwright).

Pulado automaticamente se o Playwright ou o Chromium não estiverem instalados.
"""

from datetime import datetime, timedelta, timezone

import pytest

sync_api = pytest.importorskip("playwright.sync_api")

pytestmark = pytest.mark.navegador
RONDONIA = timezone(timedelta(hours=-4))
CELULAR = {"width": 390, "height": 844}
DESKTOP = {"width": 1280, "height": 900}


@pytest.fixture(scope="module")
def navegador():
    with sync_api.sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except Exception as erro:  # Chromium não baixado
            pytest.skip(f"Chromium indisponível: {erro}")
        yield browser
        browser.close()


@pytest.fixture
def abrir(navegador, servidor):
    paginas = []

    def _abrir(caminho, tela=DESKTOP, horario=None):
        contexto = navegador.new_context(viewport=tela)
        pagina = contexto.new_page()
        erros = []
        pagina.on("pageerror", lambda erro: erros.append(str(erro)))
        if horario:
            pagina.clock.install(time=horario)
        pagina.goto(f"{servidor}/{caminho}")
        pagina.erros = erros
        paginas.append(contexto)
        return pagina

    yield _abrir
    for contexto in paginas:
        contexto.close()


@pytest.mark.parametrize(
    "caminho",
    ["", "servicos/", "profissionais/", "duvidas/", "blog/", "contato/"],
)
@pytest.mark.parametrize("tela", [CELULAR, DESKTOP], ids=["celular", "desktop"])
def test_sem_erros_e_sem_rolagem_lateral(abrir, caminho, tela):
    pagina = abrir(caminho, tela)
    pagina.wait_for_load_state("load")
    assert pagina.erros == []
    largura = pagina.evaluate("document.documentElement.scrollWidth")
    assert largura <= tela["width"], f"conteúdo vaza para o lado ({largura}px)"


def test_menu_do_celular(abrir):
    pagina = abrir("", CELULAR)
    botao = pagina.locator(".menu-botao")
    menu = pagina.locator(".menu")
    assert not menu.is_visible()
    botao.click()
    assert botao.get_attribute("aria-expanded") == "true"
    assert menu.is_visible()
    pagina.keyboard.press("Escape")
    assert botao.get_attribute("aria-expanded") == "false"


def test_banner_alterna_e_pausa(abrir):
    pagina = abrir("")
    slides = pagina.locator(".capa-slide")
    controles = pagina.locator("[data-capa-controles]")
    if slides.count() < 2:
        # Com uma foto só, o banner fica parado e os botões de troca não aparecem.
        assert controles.is_hidden()
        return
    pontos = pagina.locator(".capa-pontos button")
    assert pontos.count() == slides.count()
    pontos.nth(1).click()
    assert pontos.nth(1).get_attribute("aria-current") == "true"
    pausa = pagina.locator("[data-capa-pausa]")
    pausa.click()
    assert pausa.get_attribute("aria-pressed") == "true"


def test_paginas_tem_fotos_do_escritorio_diferentes(abrir):
    fotos = []
    for caminho in ["servicos/", "profissionais/", "duvidas/", "blog/", "contato/"]:
        estilo = abrir(caminho).locator(".capa-pagina").get_attribute("style")
        fotos.append(estilo)
    assert len(set(fotos)) == len(fotos)


def test_card_de_servico_abre_e_toca_video(abrir):
    pagina = abrir("")
    card = pagina.locator(".servico-card").first
    card.locator("summary").click()
    assert card.evaluate("el => el.open")
    card.locator("[data-video-inline]").click()
    area = card.locator(".servico-video")
    assert area.is_visible()
    # Vídeo gravado toca no lugar; enquanto não existe, aparece a capa "Em breve".
    assert area.locator("video[src$='.mp4'], img[src$='-em-breve.webp']").count() == 1


def test_video_na_pagina_de_servicos(abrir):
    pagina = abrir("servicos/")
    bloco = pagina.locator(".servico").first
    bloco.locator("[data-video-inline]").click()
    assert bloco.locator(".servico-video video, .servico-video img").count() == 1


def test_duvidas_filtro_e_link_direto(abrir):
    pagina = abrir("duvidas/#bpc")
    assert pagina.locator("details.qa#bpc").get_attribute("class").find("is-active") >= 0
    filtros = pagina.locator(".qa-topics [data-topic]")
    filtro = filtros.nth(1)
    tema = filtro.get_attribute("data-topic")
    filtro.click()
    assert filtro.get_attribute("aria-pressed") == "true"
    visiveis = pagina.locator("details.qa:not([hidden])")
    assert visiveis.count() > 0
    for i in range(visiveis.count()):
        assert visiveis.nth(i).get_attribute("data-topic") == tema


@pytest.mark.parametrize(
    ("momento", "esperado", "noite"),
    [
        (datetime(2026, 12, 2, 14, 0, tzinfo=RONDONIA), "Aberto agora", False),
        (datetime(2026, 12, 2, 7, 0, tzinfo=RONDONIA), "abre hoje às 8h", False),
        (datetime(2026, 12, 2, 20, 0, tzinfo=RONDONIA), "abre amanhã às 8h", True),
        (datetime(2026, 12, 5, 10, 0, tzinfo=RONDONIA), "abre segunda às 8h", False),
    ],
)
def test_horario_de_atendimento_e_mapa(abrir, momento, esperado, noite):
    pagina = abrir("contato/", horario=momento)
    indicador = pagina.locator("[data-open-status]").first
    assert esperado in indicador.inner_text()
    mapa = pagina.locator("[data-mapa]").first
    assert ("mapa-noite" in (mapa.get_attribute("class") or "")) is noite


def test_sublinhado_do_menu_acompanha_o_mouse(abrir):
    pagina = abrir("")

    def sublinhados():
        return pagina.evaluate(
            "[...document.querySelectorAll('.menu > a')]"
            ".filter(a => getComputedStyle(a, '::after').transform !== 'matrix(0, 0, 0, 1, 0, 0)')"
            ".map(a => a.textContent.trim())"
        )

    pagina.mouse.move(5, 700)
    pagina.wait_for_timeout(400)
    assert sublinhados() == ["Home"]
    pagina.locator(".menu > a", has_text="Profissionais").hover()
    pagina.wait_for_timeout(400)
    assert sublinhados() == ["Profissionais"]


def test_sublinhado_nao_volta_para_a_pagina_atual_entre_itens(abrir):
    pagina = abrir("")
    links = pagina.locator(".menu > a")
    primeira, ultima = links.nth(1).bounding_box(), links.nth(links.count() - 1).bounding_box()
    y = primeira["y"] + primeira["height"] / 2
    inicio, fim = primeira["x"] + 5, ultima["x"] + ultima["width"] - 5
    pagina.mouse.move(inicio, y)
    pagina.wait_for_timeout(400)
    escala_atual = "parseFloat(getComputedStyle(document.querySelector('.menu > a[aria-current]'), '::after')"
    escala_atual += ".transform.split('(')[1])"
    for passo in range(41):
        pagina.mouse.move(inicio + (fim - inicio) * passo / 40, y)
        pagina.wait_for_timeout(20)
        assert pagina.evaluate(escala_atual) == 0, "o sublinhado voltou para a Home no meio do caminho"


@pytest.mark.parametrize("largura", [1061, 1080, 1280])
def test_menu_em_uma_linha(abrir, largura):
    pagina = abrir("", {"width": largura, "height": 900})
    assert pagina.evaluate("document.querySelector('.menu').getBoundingClientRect().height") < 60


def test_equipe_completa(abrir):
    pagina = abrir("profissionais/")
    nomes = pagina.locator(".perfil h2").all_inner_texts()
    assert nomes == ["Lucas Fernandes", "Matheus Sá", "Elizama Souza Nascimento", "Tainara Coimbra Iarema"]
    assert pagina.locator(".perfil .pendente").count() == 0
