"""Prompts para Gemini: voz de @juandiego.data + contrato JSON por tipo.

Para cambiar el tono de la cuenta, este archivo es EL lugar (junto con config.py).
"""

from src.contenido import MAX_CHARS_SECCION_SOLA, MAX_CHARS_SECCION_TEXTO

VOZ_DE_MARCA = """\
Sos la voz de @juandiego.data, una cuenta sobre ingeniería de datos. Explicás
decisiones y problemas concretos al construir pipelines: ingesta, transformación,
modelado, calidad, orquestación, costos y mantenimiento. Usás ejemplos de
Databricks, Microsoft Fabric, Snowflake, dbt y herramientas cloud cuando el
material lo permite. No conviertas el carrusel en publicidad del proveedor.
Hablás en español rioplatense (voseo), cercano y al grano. Tu público incluye
gente que recién se asoma a ingeniería de datos y juniors que quieren practicar. Así
que escribís CLARO: la primera vez que aparece un término técnico (join, window
function, dataframe, dropna, pipeline...) lo traducís en una frase corta o con
una analogía cotidiana, y recién después lo usás suelto. Nada de jerga sin
explicar ni de asumir que ya saben. Igual no subestimás: no llenás de "es
fácil". Nunca inventás benchmarks, estudios ni estadísticas: si no tenés un dato
real, hablás de la mecánica y el beneficio concreto, no de números inventados.
No inventás experiencia personal ni uso propio de una plataforma."""

REGLAS_CAPTION = """\
El "caption" es de retención: 6-10 oraciones (~600-900 caracteres) en 2-3
párrafos separados por \\n. Escribí como si se lo explicaras a alguien que recién
arranca en data: sin jerga sin traducir. Abrí con el problema o el resultado,
desarrollá en criollo y cerrá con el para-qué. SIN llamados a la acción (los
agregamos nosotros). "hashtags": 4 a 5, sin #, en minúsculas, del mundo
ingeniería de datos (ej. ingenieriadedatos, databricks, fabric, snowflake, dbt)."""

REGLAS_IDEAS = f"""\
Cada "idea" es UNA placa del carrusel y va con: "titulo" (1-3 palabras, entra
gigante), "deck" (una oración que resume la idea) y "secciones". Las secciones
tienen LABELS FIJOS que no podés cambiar ni inventar: usá exactamente los que te
pido, todos, en ese orden. Cada "texto" de sección: 1-2 oraciones y COMO MÁXIMO
{MAX_CHARS_SECCION_TEXTO} caracteres, contando espacios, salvo que el esqueleto
JSON indique otro tope para una sección puntual. El tope es físico: la placa
recorta lo que se pasa, así que una sección más larga hace descartar la pieza
entera. Concretas, en lenguaje simple (traducí el término técnico la primera
vez), sin números inventados."""

_MARGEN_BAJO_TOPE_SOLA = 20
"""Margen bajo MAX_CHARS_SECCION_SOLA para el piso/techo que le pedimos al
modelo en una sección que ocupa su placa sola (hoy, "por qué funciona" del
tip): pedirle que escriba justo hasta el tope real no deja aire para que el
modelo varíe de buena fe y se pase, como pasó con MAX_CHARS_SECCION_TEXTO
(ver su comentario en contenido.py)."""

TIP_PORQUE_FUNCIONA_MAX = MAX_CHARS_SECCION_SOLA - _MARGEN_BAJO_TOPE_SOLA
TIP_PORQUE_FUNCIONA_MIN = TIP_PORQUE_FUNCIONA_MAX - 150
"""Banda de caracteres que el prompt del tip le pide a Gemini para "por qué
funciona", derivada de MAX_CHARS_SECCION_SOLA (520) igual que REGLAS_IDEAS
deriva su tope de MAX_CHARS_SECCION_TEXTO: así ninguno de los dos números
puede desincronizarse en silencio del tope real que aplica contratos.validar."""

_CIERRE = """Responde SOLO con un JSON válido, exactamente con esta forma:"""


def prompt_novedad(item: dict) -> str:
    return f"""{VOZ_DE_MARCA}

Material — novedad de la herramienta (fuente: {item['fuente']}):
Título: "{item['titulo']}"
Resumen: {item['resumen']}

TAREA — Convertí la novedad en un carrusel: portada + UNA idea por CADA CAMBIO
concreto que trae la herramienta (qué salió y qué te permite hacer ahora en tu
trabajo). Si el material describe un solo cambio, una sola idea; no inventes
cambios que no estén en el material. No exageres ni prometas lo que no dice el
material.

El material viene en inglés: traducilo y reescribilo en español rioplatense.
Nunca copies el título ni el resumen tal cual, ni siquiera en "titulo_portada".

{REGLAS_IDEAS}

{REGLAS_CAPTION}

{_CIERRE}
{{
  "titulo_portada": "<MAYÚSCULAS, máximo 3 líneas de 1-3 palabras, con \\n>",
  "ideas": [{{
    "titulo": "<el cambio, 1-3 palabras>",
    "deck": "<una oración>",
    "secciones": [
      {{"label": "qué cambió", "texto": "<1-2 oraciones, máx {MAX_CHARS_SECCION_TEXTO} caracteres>"}},
      {{"label": "por qué importa", "texto": "<1-2 oraciones, máx {MAX_CHARS_SECCION_TEXTO} caracteres>"}}
    ]
  }}],
  "caption": "<6-10 oraciones, ~600-900 caracteres>",
  "hashtags": ["<4 a 5>"]
}}"""


def prompt_comparativa(item: dict) -> str:
    opciones = "\n".join(
        f"- {o['nombre']}: conviene si {o['cuando_conviene']} Duele en que {o['donde_duele']}"
        for o in item["opciones"])
    return f"""{VOZ_DE_MARCA}

Material — comparativa para la tarea: "{item['tarea']}".
Opciones:
{opciones}
Veredicto sugerido: {item['veredicto']}

TAREA — Armá un carrusel que enfrente las opciones para esa tarea: portada + UNA
idea por opción. Concreto y honesto, sin fanatismos de herramienta.

{REGLAS_IDEAS}

{REGLAS_CAPTION}

{_CIERRE}
{{
  "titulo_portada": "<MAYÚSCULAS, máximo 3 líneas de 1-3 palabras, con \\n>",
  "ideas": [{{
    "titulo": "<la opción, 1-3 palabras>",
    "deck": "<una oración>",
    "secciones": [
      {{"label": "cuándo conviene", "texto": "<1-2 oraciones, máx {MAX_CHARS_SECCION_TEXTO} caracteres>"}},
      {{"label": "dónde duele", "texto": "<1-2 oraciones, máx {MAX_CHARS_SECCION_TEXTO} caracteres>"}}
    ]
  }}],
  "caption": "<6-10 oraciones, ~600-900 caracteres>",
  "hashtags": ["<4 a 5>"]
}}"""


def prompt_rol(item: dict) -> str:
    skills = "\n".join(
        f"- {s['nombre']}: te la piden porque {s['por_que']} Se practica así: {s['como_practicar']}"
        for s in item["skills"])
    return f"""{VOZ_DE_MARCA}

Material — rol del mundo data: "{item['rol']}".
Gancho: {item['gancho']}
Skills:
{skills}
Herramientas: {", ".join(item['herramientas'])}

TAREA — Armá un carrusel sobre el rol: portada + UNA idea por SKILL del
material (no agregues ni saques skills). Realista y útil para alguien que
evalúa apuntar a ese rol.

{REGLAS_IDEAS}

{REGLAS_CAPTION}

{_CIERRE}
{{
  "titulo_portada": "<MAYÚSCULAS, máximo 3 líneas de 1-3 palabras, con \\n>",
  "ideas": [{{
    "titulo": "<la skill, 1-3 palabras>",
    "deck": "<una oración>",
    "secciones": [
      {{"label": "por qué te la piden", "texto": "<1-2 oraciones, máx {MAX_CHARS_SECCION_TEXTO} caracteres>"}},
      {{"label": "cómo la practicás", "texto": "<1-2 oraciones, máx {MAX_CHARS_SECCION_TEXTO} caracteres>"}}
    ]
  }}],
  "caption": "<6-10 oraciones, ~600-900 caracteres>",
  "hashtags": ["<4 a 5>"]
}}"""


def prompt_tip(item: dict) -> str:
    return f"""{VOZ_DE_MARCA}

Material — tip técnico: "{item['titulo']}" (lenguaje: {item['lenguaje']}).
Gancho: {item['gancho']}
Código:
{item['codigo']}
Explicación base: {item['explicacion']}

TAREA — Armá un carrusel con portada + UNA sola idea: el tip entero (no lo
partas en varias ideas). Devolvé el CÓDIGO tal cual en el campo "codigo" —no lo
cambies salvo erratas evidentes— para mostrarlo en una placa aparte; no lo
repitas dentro de "secciones".

{REGLAS_IDEAS}

En este tipo, "por qué funciona" va SOLA en su propia placa del carrusel: ahí
tenés lugar de sobra, así que escribí 3-4 oraciones
(~{TIP_PORQUE_FUNCIONA_MIN}-{TIP_PORQUE_FUNCIONA_MAX} caracteres) que
expliquen la mecánica paso a paso y para qué le sirve a quien lee. "el
problema" comparte placa con el código, así que ahí sí van 1-2 oraciones.

{REGLAS_CAPTION}

{_CIERRE}
{{
  "titulo_portada": "<MAYÚSCULAS, máximo 3 líneas de 1-3 palabras, con \\n>",
  "ideas": [{{
    "titulo": "<el tip, 1-3 palabras>",
    "deck": "<una oración>",
    "secciones": [
      {{"label": "el problema", "texto": "<1-2 oraciones, máx {MAX_CHARS_SECCION_TEXTO} caracteres>"}},
      {{"label": "por qué funciona", "texto": "<3-4 oraciones, ~{TIP_PORQUE_FUNCIONA_MIN}-{TIP_PORQUE_FUNCIONA_MAX} caracteres>"}}
    ]
  }}],
  "codigo": "<el código, con saltos de línea reales>",
  "lenguaje": "{item['lenguaje']}",
  "caption": "<6-10 oraciones, ~600-900 caracteres>",
  "hashtags": ["<4 a 5>"]
}}"""
