import base64
import xml.etree.ElementTree as ET

import pytest

from src.render.iconos import HERRAMIENTAS, iconos_en_portada, iconos_en_titulo


@pytest.mark.parametrize("titulo,esperados", [
    ("LO NUEVO DE POWER BI", ["Power BI"]),
    ("EXCEL VS\nPYTHON", ["Excel", "Python"]),
    ("DATABRICKS Y SPARK EN FABRIC", ["Databricks", "Apache Spark", "Microsoft Fabric"]),
    ("POWER QUERY EN EXCEL", ["Power Query", "Excel"]),
    ("POSTGRESQL Y SQL", ["PostgreSQL", "SQL"]),
    ("GITHUB NO ES GIT", ["Git"]),
    ("UN PIPELINE SIN HERRAMIENTAS", []),
])
def test_iconos_corresponden_a_herramientas_nombradas(titulo, esperados):
    assert [icono["nombre"] for icono in iconos_en_titulo(titulo)] == esperados


def test_iconos_son_svg_locales_validos():
    for nombre, _, alias in HERRAMIENTAS:
        icono = iconos_en_titulo(alias[0])[0]
        assert icono["nombre"] == nombre
        svg = base64.b64decode(icono["uri"].split(",", 1)[1])
        assert ET.fromstring(svg).tag.endswith("svg")


def test_portada_toma_iconos_del_subtitulo_si_el_titulo_no_nombra_herramientas():
    titulo = "LEÉ TABLAS ICEBERG SIN COPIAS"
    subtitulo = "Microsoft Fabric ahora adapta tus tablas Apache Iceberg al leerlas desde OneLake."
    assert [i["nombre"] for i in iconos_en_portada(titulo, subtitulo)] == ["Microsoft Fabric", "OneLake"]


def test_portada_pone_primero_las_del_titulo_y_no_repite():
    nombres = [i["nombre"] for i in iconos_en_portada("EXCEL VS PYTHON", "Python y SQL para limpiar datos")]
    assert nombres == ["Excel", "Python", "SQL"]


def test_portada_tiene_tope_de_tres_iconos():
    nombres = [i["nombre"] for i in iconos_en_portada("DATABRICKS", "Spark, Snowflake, dbt y Kafka juntos")]
    assert nombres == ["Databricks", "Apache Spark", "Snowflake"]


def test_portada_sin_herramientas_no_devuelve_iconos():
    assert iconos_en_portada("UN PIPELINE", "sin nombres de producto") == []
