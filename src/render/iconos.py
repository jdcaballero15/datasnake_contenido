"""Iconos locales para las herramientas mencionadas en la portada."""

import base64
import re
from functools import lru_cache

from src.config import RAIZ


# Nombre visible, archivo SVG y formas habituales en los títulos generados.
HERRAMIENTAS = (
    ("Power BI", "power-bi", ("Power BI", "PowerBI")),
    ("Power Query", "power-query", ("Power Query",)),
    ("Excel", "excel", ("Excel", "Microsoft Excel")),
    ("Python", "python", ("Python",)),
    ("pandas", "pandas", ("pandas",)),
    ("Databricks", "databricks", ("Azure Databricks", "Databricks")),
    ("Microsoft Fabric", "fabric", ("Microsoft Fabric", "Fabric")),
    ("Snowflake", "snowflake", ("Snowflake",)),
    ("dbt", "dbt", ("dbt",)),
    ("Tableau", "tableau", ("Tableau",)),
    ("PostgreSQL", "postgresql", ("PostgreSQL", "Postgres")),
    ("BigQuery", "bigquery", ("Google BigQuery", "BigQuery")),
    ("Apache Spark", "spark", ("Apache Spark", "Spark")),
    ("Fivetran", "fivetran", ("Fivetran",)),
    ("Git", "git", ("Git",)),
    ("Apache Airflow", "airflow", ("Apache Airflow", "Airflow")),
    ("Apache Kafka", "kafka", ("Apache Kafka", "Kafka")),
    ("AWS Glue", "aws-glue", ("AWS Glue",)),
    ("Amazon Redshift", "redshift", ("Amazon Redshift", "Redshift")),
    ("Amazon Kinesis", "kinesis", ("Amazon Kinesis", "Kinesis")),
    ("OneLake", "onelake", ("OneLake",)),
    ("Azure Data Factory", "azure-data-factory", ("Azure Data Factory",)),
    ("SQL", "sql", ("SQL",)),
)


@lru_cache(maxsize=None)
def _uri_icono(archivo: str) -> str:
    svg = (RAIZ / "marca" / "herramientas" / f"{archivo}.svg").read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(svg).decode("ascii")


def iconos_en_titulo(titulo: str) -> list[dict[str, str]]:
    """Devuelve una vez cada herramienta, en el orden en que se lee el título."""
    encontrados = []
    for nombre, archivo, alias in HERRAMIENTAS:
        posiciones = []
        for variante in alias:
            patron = r"(?<!\w)" + re.escape(variante).replace(r"\ ", r"\s+") + r"(?!\w)"
            coincidencia = re.search(patron, titulo, flags=re.IGNORECASE)
            if coincidencia:
                posiciones.append(coincidencia.start())
        if posiciones:
            encontrados.append((min(posiciones), nombre, archivo))
    return [
        {"nombre": nombre, "uri": _uri_icono(archivo)}
        for _, nombre, archivo in sorted(encontrados)
    ]


MAX_ICONOS_PORTADA = 3


def iconos_en_portada(titulo: str, subtitulo: str = "", maximo: int = MAX_ICONOS_PORTADA) -> list[dict[str, str]]:
    """Iconos de la portada: primero los del título, después los del subtítulo
    que no estén ya, con un tope para que no se llene de logos."""
    iconos = iconos_en_titulo(titulo)
    vistos = {i["nombre"] for i in iconos}
    iconos += [i for i in iconos_en_titulo(subtitulo) if i["nombre"] not in vistos]
    return iconos[:maximo]
