# Analizador de bases

API que lee las bases de una licitación pública en PDF y devuelve, en JSON:

- **la ficha de la compra**: organismo, objeto, fecha de cierre, presupuesto y plazo;
- **el checklist de requisitos**, cada uno con categoría, si es obligatorio y la página donde aparece;
- **una sugerencia de viabilidad**, con un puntaje de 0 a 100 y los motivos.

Es una versión reducida y abierta de una idea que uso en producción: que la IA haga la lectura larga de las bases y el equipo dedique su tiempo a decidir.

## Cómo funciona

```
PDF ──► extracción de texto ──► Claude (tool use) ──► validación ──► JSON
         (pypdf, con marcas       (esquema de            (Pydantic)
          de página)               Pydantic)
```

Tres decisiones que guían el código:

1. **Respuesta estructurada, no texto libre.** El modelo está obligado a usar una herramienta cuyo esquema sale de los modelos de Pydantic (`app/modelos.py`). La respuesta se valida contra esos mismos modelos, así que un formato inesperado se detecta antes de llegar a quien la usa.
2. **Cada requisito dice de qué página sale.** El texto se envía con marcas de página para que el equipo pueda verificar cada punto en las bases originales.
3. **La IA sugiere, la persona decide.** El puntaje de viabilidad es una sugerencia. Ofertar o no sigue siendo una decisión del equipo.

## Uso

Requiere Python 3.11 o superior y una API key de Anthropic.

```bash
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # y completar ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```

Con el servidor corriendo, la documentación interactiva queda en `http://localhost:8000/docs`.

```bash
curl -F "archivo=@ejemplos/bases-ejemplo.pdf;type=application/pdf" \
     http://localhost:8000/analizar
```

`ejemplos/bases-ejemplo.pdf` son unas bases ficticias, generadas con `scripts/generar_ejemplo.py`.

### Con Docker

```bash
docker build -t analizador-bases .
docker run -p 8000:8000 --env-file .env analizador-bases
```

## Formato de la respuesta

Ejemplo abreviado:

```json
{
  "ficha": {
    "organismo": "Municipalidad de Ejemplo",
    "objeto": "Servicio de mensajería automatizada por WhatsApp para atención de vecinos.",
    "fecha_cierre": "15 de enero de 2027, 15:00 horas",
    "presupuesto": "$9.500.000 (pesos chilenos), impuestos incluidos",
    "plazo_entrega": "30 días corridos desde la orden de compra"
  },
  "requisitos": [
    {
      "id": "R01",
      "descripcion": "Operar sobre la API oficial de WhatsApp Business.",
      "categoria": "tecnico",
      "obligatorio": true,
      "pagina": 2
    }
  ],
  "viabilidad": {
    "puntaje": 80,
    "motivos": ["El servicio pedido coincide con la oferta de la empresa."]
  }
}
```

## Errores

| Código | Cuándo |
| --- | --- |
| 413 | El PDF supera el tamaño máximo (`MAX_MB`, 15 por defecto). |
| 415 | El archivo no es un PDF. |
| 422 | El PDF no se puede leer o no tiene texto (por ejemplo, un escaneo). |
| 502 | El modelo no respondió o devolvió un formato inválido. |
| 503 | Falta configurar `ANTHROPIC_API_KEY`. |

## Tests

Los tests no llaman a la API: el cliente de Anthropic se reemplaza por uno falso, así corren rápido, gratis y sin clave.

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
```

El mismo control corre en GitHub Actions en cada push.

## Estructura

```
app/
  main.py         API (FastAPI): validaciones y manejo de errores
  extraccion.py   texto del PDF con marcas de página
  analisis.py     llamada a Claude con tool use y validación
  modelos.py      formato de la respuesta (Pydantic)
  config.py       variables de entorno
tests/            tests de extracción, análisis y API
scripts/          generador de las bases de ejemplo
```

## Pendientes

- PDFs escaneados: hoy se rechazan; se podría sumar OCR.
- Bases muy largas: hoy se recortan; se podrían procesar por partes.
- Comparar el checklist contra un catálogo de servicios de la empresa para calcular la viabilidad con datos propios.

## Licencia

MIT
