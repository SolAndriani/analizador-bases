"""Modelos de datos del análisis.

Son la fuente de verdad del formato: el esquema JSON que se le pide al modelo
sale de acá, y la respuesta se valida contra estos mismos modelos.
"""

from enum import StrEnum

from pydantic import BaseModel, Field


class Categoria(StrEnum):
    tecnico = "tecnico"
    administrativo = "administrativo"
    economico = "economico"
    plazo = "plazo"


class Ficha(BaseModel):
    """Datos generales de la compra."""

    organismo: str | None = Field(None, description="Quién compra.")
    objeto: str = Field(description="Qué se compra, en una oración.")
    fecha_cierre: str | None = Field(
        None, description="Fecha y hora de cierre tal como figura en las bases."
    )
    presupuesto: str | None = Field(
        None, description="Monto disponible con su moneda, si las bases lo indican."
    )
    plazo_entrega: str | None = Field(None, description="Plazo de entrega o ejecución.")


class Requisito(BaseModel):
    """Un requisito que la oferta tiene que cumplir."""

    id: str = Field(description="Identificador correlativo: R01, R02, ...")
    descripcion: str = Field(description="El requisito, en una oración clara.")
    categoria: Categoria
    obligatorio: bool = Field(description="True si incumplirlo deja la oferta fuera de bases.")
    pagina: int | None = Field(None, description="Página del PDF donde aparece.")


class Viabilidad(BaseModel):
    """Sugerencia de si conviene ofertar. La decisión final es de una persona."""

    puntaje: int = Field(ge=0, le=100, description="0 = no conviene, 100 = muy viable.")
    motivos: list[str] = Field(description="Dos o tres razones breves del puntaje.")


class Analisis(BaseModel):
    ficha: Ficha
    requisitos: list[Requisito]
    viabilidad: Viabilidad
