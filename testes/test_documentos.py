import pytest

from ferramentas.site.documentos import ler_documento, preencher


def test_preencher_substitui_marcadores():
    assert preencher("Olá, {{ nome }}! {{nome}}", {"nome": "Maria"}) == "Olá, Maria! Maria"


def test_preencher_acusa_marcador_sem_valor():
    with pytest.raises(KeyError):
        preencher("{{ inexistente }}", {})


def test_ler_documento_separa_cabecalho_e_corpo(tmp_path):
    arquivo = tmp_path / "pagina.html"
    arquivo.write_text("<!--\ntitulo: Teste\nmenu: inicio\n-->\n<p>corpo</p>\n", encoding="utf-8")
    documento = ler_documento(arquivo)
    assert documento.meta == {"titulo": "Teste", "menu": "inicio"}
    assert documento.corpo.strip() == "<p>corpo</p>"
