import base64
import xml.etree.ElementTree as ET

import pytest

from src.render.iconos import HERRAMIENTAS, iconos_en_titulo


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
