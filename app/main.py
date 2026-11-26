"""API: recibe el PDF de las bases y devuelve el análisis."""

from functools import lru_cache

from anthropic import Anthropic, APIError
from fastapi import Depends, FastAPI, HTTPException, UploadFile

from . import config
from .analisis import AnalisisInvalido, ClienteMensajes, analizar
from .extraccion import PdfInvalido, extraer_texto
from .modelos import Analisis

app = FastAPI(
    title="Analizador de bases",
    description="Lee las bases de una licitación y arma la ficha y el checklist de requisitos.",
    version="1.0.0",
)


@lru_cache
def obtener_config() -> config.Config:
    return config.cargar()


def obtener_cliente(cfg: config.Config = Depends(obtener_config)) -> ClienteMensajes:
    if not cfg.api_key:
        raise HTTPException(503, "Falta configurar ANTHROPIC_API_KEY.")
    return Anthropic(api_key=cfg.api_key).messages


@app.get("/salud")
def salud() -> dict:
    return {"estado": "ok"}


@app.post("/analizar", response_model=Analisis)
async def analizar_bases(
    archivo: UploadFile,
    cfg: config.Config = Depends(obtener_config),
    mensajes: ClienteMensajes = Depends(obtener_cliente),
) -> Analisis:
    if archivo.content_type != "application/pdf":
        raise HTTPException(415, "Subí las bases en PDF.")

    contenido = await archivo.read()
    if len(contenido) > cfg.max_mb * 1024 * 1024:
        raise HTTPException(413, f"El PDF supera los {cfg.max_mb} MB.")

    try:
        texto = extraer_texto(contenido)
    except PdfInvalido as error:
        raise HTTPException(422, str(error)) from error

    try:
        return analizar(texto, mensajes, cfg.modelo)
    except AnalisisInvalido as error:
        raise HTTPException(502, str(error)) from error
    except APIError as error:
        raise HTTPException(502, "No se pudo consultar al modelo. Probá de nuevo.") from error
