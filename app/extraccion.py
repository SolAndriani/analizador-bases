"""Lectura del PDF de las bases."""

from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class PdfInvalido(ValueError):
    """El archivo no es un PDF legible o no tiene texto."""


def extraer_texto(contenido: bytes, max_caracteres: int = 150_000) -> str:
    """Devuelve el texto del PDF con una marca por página.

    Las marcas ("--- Página 3 ---") le permiten al modelo indicar dónde está
    cada requisito, para que la persona que revisa pueda ir a verificarlo.
    """
    try:
        lector = PdfReader(BytesIO(contenido))
    except (PdfReadError, ValueError) as error:
        raise PdfInvalido("El archivo no es un PDF válido.") from error

    partes = []
    for numero, pagina in enumerate(lector.pages, start=1):
        texto = (pagina.extract_text() or "").strip()
        if texto:
            partes.append(f"--- Página {numero} ---\n{texto}")

    if not partes:
        raise PdfInvalido("El PDF no tiene texto seleccionable (puede ser un escaneo).")

    return "\n\n".join(partes)[:max_caracteres]
