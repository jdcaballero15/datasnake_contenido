# Juan Diego Data — Contenido

Fábrica de contenido diario a **presupuesto $0** para [@juandiego.data](https://instagram.com/juandiego.data),
con foco en ingeniería de datos, pipelines y plataformas cloud.

Cada día, GitHub Actions genera un carrusel: una novedad relevante de Databricks,
Fabric, dbt o cloud, o un tema evergreen de ingeniería de datos. Gemini redacta
el texto y, si falla, se usa un plan B local. El lote queda en Google Drive y en
la página de descarga de GitHub Pages para revisar y publicar manualmente.

Solo carruseles: el reel de slideshow está apagado (`REEL_ACTIVADO = False` en
`src/config.py`). El código sigue ahí por si algún día se prende.

Detalle completo de la arquitectura, el flujo y cómo tocar cada parámetro:
ver **[`MANUAL-TECNICO.md`](MANUAL-TECNICO.md)**.

## Correr en local

```bash
pip install -r requirements.txt
python -m playwright install chromium

# Tests (no necesitan red ni credenciales)
pytest

# Lote de muestra, sin red ni GEMINI_API_KEY (textos fijos de ejemplo)
python -m src.main --dry-run

# Corrida real (necesita GEMINI_API_KEY en el entorno)
export GEMINI_API_KEY="..."
python -m src.main
```

El lote queda en `salida/lote-<fecha>/` (piezas por carpeta) y en
`salida/ParaSubir/lote-<fecha>/` (carpeta plana con toda la media +
`00-CAPTIONS.txt`, lista para revisar y subir).

## Producción

La corrida real vive en `.github/workflows/contenido.yml`: se dispara todos los días
(o a mano desde Actions → *Generar contenido Juan Diego Data* → *Run workflow*) y sube el lote
a Google Drive con `rclone`. Secrets y setup: ver `MANUAL-TECNICO.md`.
