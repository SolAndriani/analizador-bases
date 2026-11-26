import pytest

from app.analisis import HERRAMIENTA, AnalisisInvalido, analizar, esquema_sin_referencias
from app.modelos import Analisis

from .conftest import ClienteFalso


def test_devuelve_el_analisis_validado():
    resultado = analizar("texto de las bases", ClienteFalso(), modelo="modelo-prueba")

    assert resultado.ficha.organismo == "Municipalidad de Ejemplo"
    assert resultado.requisitos[0].id == "R01"
    assert resultado.viabilidad.puntaje == 80


def test_obliga_a_usar_la_herramienta_con_el_esquema():
    cliente = ClienteFalso()
    analizar("texto", cliente, modelo="modelo-prueba")

    llamada = cliente.llamadas[0]
    assert llamada["model"] == "modelo-prueba"
    assert llamada["tool_choice"] == {"type": "tool", "name": HERRAMIENTA}
    assert "requisitos" in llamada["tools"][0]["input_schema"]["properties"]


def test_falla_si_el_modelo_no_usa_la_herramienta():
    with pytest.raises(AnalisisInvalido, match="no devolvió"):
        analizar("texto", ClienteFalso(tipo="text"), modelo="m")


def test_falla_si_el_formato_no_es_valido():
    malo = {"ficha": {}, "requisitos": [], "viabilidad": {"puntaje": 150, "motivos": []}}

    with pytest.raises(AnalisisInvalido, match="Formato inesperado"):
        analizar("texto", ClienteFalso(entrada=malo), modelo="m")


def test_el_esquema_no_tiene_referencias():
    esquema = esquema_sin_referencias(Analisis.model_json_schema())

    assert "$ref" not in str(esquema)
    assert "$defs" not in esquema
    categoria = esquema["properties"]["requisitos"]["items"]["properties"]["categoria"]
    assert "tecnico" in categoria["enum"]
