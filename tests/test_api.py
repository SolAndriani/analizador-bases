import pytest
from fastapi.testclient import TestClient

from app.config import Config
from app.main import app, obtener_cliente, obtener_config

from .conftest import ClienteFalso


@pytest.fixture
def cliente_http():
    app.dependency_overrides[obtener_config] = lambda: Config(
        api_key="clave-de-prueba", modelo="modelo-prueba", max_mb=1
    )
    app.dependency_overrides[obtener_cliente] = lambda: ClienteFalso()
    yield TestClient(app)
    app.dependency_overrides.clear()


def subir(cliente, contenido, tipo="application/pdf"):
    return cliente.post("/analizar", files={"archivo": ("bases.pdf", contenido, tipo)})


def test_salud(cliente_http):
    assert cliente_http.get("/salud").json() == {"estado": "ok"}


def test_analiza_un_pdf(cliente_http, pdf_basico):
    respuesta = subir(cliente_http, pdf_basico)

    assert respuesta.status_code == 200
    assert respuesta.json()["requisitos"][0]["categoria"] == "tecnico"


def test_rechaza_otro_formato(cliente_http):
    assert subir(cliente_http, b"hola", tipo="text/plain").status_code == 415


def test_rechaza_archivos_grandes(cliente_http):
    assert subir(cliente_http, b"0" * (1024 * 1024 + 1)).status_code == 413


def test_rechaza_pdf_ilegible(cliente_http):
    assert subir(cliente_http, b"no es un pdf").status_code == 422


def test_avisa_si_falta_la_clave():
    app.dependency_overrides[obtener_config] = lambda: Config(api_key=None, modelo="m", max_mb=1)
    try:
        respuesta = subir(TestClient(app), b"%PDF")
    finally:
        app.dependency_overrides.clear()

    assert respuesta.status_code == 503
