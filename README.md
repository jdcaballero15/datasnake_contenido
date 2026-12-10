# Juan Diego Data — Contenido

Fábrica de contenido diario a **presupuesto $0** para [@juandiego.data](https://instagram.com/juandiego.data),
con foco en ingeniería de datos, pipelines y plataformas cloud.

Cada día, GitHub Actions genera un carrusel: una novedad relevante de Databricks,
Fabric, dbt o cloud, o un tema evergreen de ingeniería de datos. Gemini redacta
el texto y, si falla, se usa un plan B local. El lote queda en Google Drive y en
la página de descarga de GitHub Pages. Si está configurado `META_IG_TOKEN`,
GitHub Actions publica el carrusel automáticamente en `@juandiego.data`.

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

## Activar la publicación automática en Instagram

1. Confirmá que `@juandiego.data` sea una cuenta profesional y pública.
2. En [Meta for Developers](https://developers.facebook.com/apps), creá una app
   de tipo **Business** y agregá **Instagram → API setup with Instagram login**.
   Asociá `@juandiego.data` como cuenta de prueba y generá un token con
   `instagram_business_basic` y `instagram_business_content_publish`.
   Con este método no hace falta vincular una página de Facebook.
3. Agregá el token en GitHub → **Settings → Secrets and variables → Actions**
   con el nombre exacto `META_IG_TOKEN`. No lo pegues en el repositorio ni en el chat.
4. En la próxima corrida, el workflow sube los JPEG a Pages, comprueba que el
   token corresponda a `@juandiego.data` y publica el lote. Guarda los IDs en
   `estado/publicaciones_meta.json` para evitar repeticiones al reejecutarlo.

Los tokens generados desde el panel de Meta duran 60 días; renová el secret
antes de su vencimiento. Sin `META_IG_TOKEN`, la generación y la página siguen
funcionando y Actions muestra una advertencia de que Instagram no está conectado.

Referencias: [crear app](https://developers.facebook.com/documentation/instagram-platform/create-an-instagram-app),
[generar token](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/get-started),
[publicar contenido](https://developers.facebook.com/documentation/instagram-platform/content-publishing).
