"""Configuración por variables de entorno."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    api_key: str | None
    modelo: str
    max_mb: int


def cargar() -> Config:
    load_dotenv()  # lee .env si existe; las variables del sistema tienen prioridad
    return Config(
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        modelo=os.getenv("MODELO", "claude-sonnet-5-5"),
        max_mb=int(os.getenv("MAX_MB", "15")),
    )
