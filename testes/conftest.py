import functools
import http.server
import threading
from pathlib import Path

import pytest

from ferramentas.site.construir import construir_site


@pytest.fixture(scope="session")
def site(tmp_path_factory) -> Path:
    """Site completo gerado numa pasta temporária."""
    pasta = tmp_path_factory.mktemp("site")
    construir_site(pasta)
    return pasta


@pytest.fixture(scope="session")
def paginas(site) -> dict[str, str]:
    return {
        str(arquivo.relative_to(site)): arquivo.read_text(encoding="utf-8")
        for arquivo in site.rglob("*.html")
        if not arquivo.name.startswith("google")
    }


@pytest.fixture(scope="session")
def servidor(site):
    """Servidor HTTP local apontando para o site gerado."""

    class Silencioso(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Silencioso, directory=site))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()
