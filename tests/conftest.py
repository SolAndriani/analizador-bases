from io import BytesIO
from types import SimpleNamespace

import pytest
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def crear_pdf(paginas: list[str]) -> bytes:
    """PDF mínimo con una línea de texto por página."""
    buffer = BytesIO()
    lienzo = canvas.Canvas(buffer, pagesize=A4)
    for texto in paginas:
        if texto:
            lienzo.drawString(72, 760, texto)
        lienzo.showPage()
    lienzo.save()
    return buffer.getvalue()


ANALISIS_VALIDO = {
    "ficha": {
        "organismo": "Municipalidad de Ejemplo",
        "objeto": "Servicio de mensajería automatizada por WhatsApp.",
        "fecha_cierre": "15 de enero de 2027, 15:00",
        "presupuesto": "$9.500.000",
        "plazo_entrega": "30 días corridos",
    },
    "requisitos": [
        {
            "id": "R01",
            "descripcion": "Operar sobre la API oficial de WhatsApp Business.",
            "categoria": "tecnico",
            "obligatorio": True,
            "pagina": 2,
        }
    ],
    "viabilidad": {"puntaje": 80, "motivos": ["El servicio coincide con lo que ofrecemos."]},
}


class ClienteFalso:
    """Reemplaza al cliente de Anthropic: devuelve una respuesta fija y guarda la llamada."""

    def __init__(self, entrada=ANALISIS_VALIDO, tipo="tool_use"):
        self.entrada = entrada
        self.tipo = tipo
        self.llamadas = []

    def create(self, **kwargs):
        self.llamadas.append(kwargs)
        bloque = SimpleNamespace(type=self.tipo, input=self.entrada, text="")
        return SimpleNamespace(content=[bloque])


@pytest.fixture
def pdf_basico() -> bytes:
    return crear_pdf(["Objeto: servicio de mensajeria", "Requisito: API oficial"])
