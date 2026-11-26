"""Genera ejemplos/bases-ejemplo.pdf: unas bases ficticias para probar.

Uso: python scripts/generar_ejemplo.py
Requiere: pip install reportlab
"""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

PAGINAS = [
    [
        ("h1", "Bases de Compra Ágil N.° 0000-99-COT26"),
        ("p", "Organismo comprador: Municipalidad de Ejemplo (organismo ficticio)."),
        (
            "p",
            "Objeto: Contratación de un servicio de mensajería automatizada por "
            "WhatsApp para la atención de vecinos durante 12 meses.",
        ),
        ("p", "Presupuesto disponible: $9.500.000 (pesos chilenos), impuestos incluidos."),
        ("p", "Fecha de cierre: 15 de enero de 2027, 15:00 horas."),
        ("p", "Plazo de implementación: 30 días corridos desde la orden de compra."),
    ],
    [
        ("h2", "1. Requisitos técnicos"),
        ("p", "1.1 El servicio debe operar sobre la API oficial de WhatsApp Business."),
        (
            "p",
            "1.2 Debe permitir que un funcionario tome una conversación y la devuelva "
            "al asistente automático.",
        ),
        (
            "p",
            "1.3 Debe contar con un panel web con acceso por usuario y contraseña o "
            "código de un solo uso.",
        ),
        ("p", "1.4 Se valorará que el asistente entienda mensajes de audio."),
        ("p", "1.5 Disponibilidad mínima del servicio de 99%."),
    ],
    [
        ("h2", "2. Requisitos administrativos"),
        (
            "p",
            "2.1 El oferente debe estar inscrito y hábil en el registro de proveedores. "
            "Su incumplimiento deja la oferta fuera de bases.",
        ),
        ("p", "2.2 Adjuntar declaración jurada simple de no tener conflictos de interés."),
        ("h2", "3. Oferta económica"),
        ("p", "3.1 Indicar el monto mensual neto y el total por 12 meses."),
        (
            "p",
            "3.2 Las ofertas que superen el presupuesto disponible serán declaradas inadmisibles.",
        ),
    ],
]


def main() -> None:
    destino = Path(__file__).resolve().parents[1] / "ejemplos" / "bases-ejemplo.pdf"
    destino.parent.mkdir(exist_ok=True)
    estilos = getSampleStyleSheet()
    mapa = {"h1": estilos["Title"], "h2": estilos["Heading2"], "p": estilos["BodyText"]}

    elementos = []
    for i, pagina in enumerate(PAGINAS):
        if i:
            elementos.append(PageBreak())
        for tipo, texto in pagina:
            elementos.append(Paragraph(texto, mapa[tipo]))
            elementos.append(Spacer(1, 8))

    SimpleDocTemplate(str(destino), pagesize=A4, title="Bases de ejemplo").build(elementos)
    print(f"Listo: {destino}")


if __name__ == "__main__":
    main()
