"""Análisis de las bases con Claude.

Se usa una herramienta (tool use) con el esquema de `Analisis` y se obliga al
modelo a llamarla. Así la respuesta siempre llega como JSON estructurado y se
puede validar, en vez de tener que interpretar texto libre.
"""

from typing import Protocol

from pydantic import ValidationError

from .modelos import Analisis

HERRAMIENTA = "registrar_analisis"

INSTRUCCIONES = """\
Sos analista de licitaciones públicas. Vas a recibir el texto de unas bases,
con marcas de página. Extraé la ficha de la compra y todos los requisitos que
la oferta tiene que cumplir.

Reglas:
- Usá solo lo que dicen las bases. Si un dato no aparece, dejalo vacío.
- Un requisito por ítem. No juntes dos exigencias en uno.
- Marcá como obligatorio solo lo que deja la oferta fuera de bases si no se cumple.
- Indicá la página donde aparece cada requisito.
- El puntaje de viabilidad es una sugerencia para el equipo, no una decisión.
"""


def esquema_sin_referencias(esquema: dict) -> dict:
    """Reemplaza los $ref de Pydantic por su definición, para un esquema autocontenido."""
    definiciones = esquema.pop("$defs", {})

    def resolver(nodo):
        if isinstance(nodo, dict):
            if "$ref" in nodo:
                return resolver(definiciones[nodo["$ref"].split("/")[-1]])
            return {clave: resolver(valor) for clave, valor in nodo.items()}
        if isinstance(nodo, list):
            return [resolver(valor) for valor in nodo]
        return nodo

    return resolver(esquema)


class ClienteMensajes(Protocol):
    """Lo mínimo que se necesita del cliente de Anthropic (facilita los tests)."""

    def create(self, **kwargs): ...


class AnalisisInvalido(RuntimeError):
    """El modelo respondió algo que no cumple el formato esperado."""


def analizar(texto: str, mensajes: ClienteMensajes, modelo: str) -> Analisis:
    respuesta = mensajes.create(
        model=modelo,
        max_tokens=8000,
        system=INSTRUCCIONES,
        tools=[
            {
                "name": HERRAMIENTA,
                "description": "Registra la ficha, los requisitos y la viabilidad.",
                "input_schema": esquema_sin_referencias(Analisis.model_json_schema()),
            }
        ],
        tool_choice={"type": "tool", "name": HERRAMIENTA},
        messages=[{"role": "user", "content": texto}],
    )

    bloque = next(
        (b for b in respuesta.content if getattr(b, "type", None) == "tool_use"),
        None,
    )
    if bloque is None:
        raise AnalisisInvalido("El modelo no devolvió el análisis.")

    try:
        return Analisis.model_validate(bloque.input)
    except ValidationError as error:
        raise AnalisisInvalido(f"Formato inesperado: {error.error_count()} errores.") from error
