import pytest

from app.extraccion import PdfInvalido, extraer_texto

from .conftest import crear_pdf


def test_marca_cada_pagina(pdf_basico):
    texto = extraer_texto(pdf_basico)

    assert "--- Página 1 ---" in texto
    assert "--- Página 2 ---" in texto
    assert "API oficial" in texto


def test_saltea_paginas_sin_texto():
    texto = extraer_texto(crear_pdf(["Primera", "", "Tercera"]))

    assert "--- Página 2 ---" not in texto
    assert "--- Página 3 ---" in texto


def test_recorta_textos_largos(pdf_basico):
    assert len(extraer_texto(pdf_basico, max_caracteres=20)) == 20


def test_rechaza_archivo_que_no_es_pdf():
    with pytest.raises(PdfInvalido):
        extraer_texto(b"esto no es un pdf")


def test_rechaza_pdf_sin_texto():
    with pytest.raises(PdfInvalido, match="escaneo"):
        extraer_texto(crear_pdf(["", ""]))
