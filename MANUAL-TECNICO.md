# Manual técnico — Juan Diego Data Contenido

## Flujo diario

`.github/workflows/contenido.yml` corre todos los días a las 07:37 de Argentina
(10:37 UTC) y también admite ejecución manual. Usa Python 3.12 y Chromium en
Ubuntu 24.04.

1. `src/main.py` elige una novedad de `datos/feeds.json` o un tema evergreen de
   `datos/comparativas.json`, `datos/roles.json` y `datos/tips.json`.
2. `src/redaccion/` redacta con Gemini y usa un plan B local si la respuesta falla.
3. `src/render/renderer.py` genera las placas PNG para descarga y JPEG para Meta.
4. El workflow guarda el lote en Drive, commitea `estado/*.json`, crea la página
   con `src/web/pagina.py` y la despliega en GitHub Pages. Los JPEG quedan en
   `media/lote-AAAA-MM-DD/NN-tipo/NN.jpg` bajo la URL de Pages.
5. Si existe `META_IG_TOKEN`, `src/meta.py` comprueba que la cuenta sea
   `@juandiego.data`, verifica las URLs públicas y publica el carrusel mediante
   Instagram Login. El ID se registra en `estado/publicaciones_meta.json`.

El workflow publica la única pieza configurada por día (`PIEZAS_POR_DIA = 1` en
`src/config.py`). Reejecutarlo no duplica una publicación ya registrada; el
publicador también busca el caption entre los posts recientes de la cuenta
por si falló el runner después de publicar y antes de guardar el ID.

## Secrets de GitHub Actions

Settings → Secrets and variables → Actions:

| Secret | Uso |
|---|---|
| `GEMINI_API_KEY` | Redacción con Gemini |
| `GDRIVE_TOKEN` | JSON OAuth de `rclone authorize "drive"` |
| `GDRIVE_FOLDER_ID` | Carpeta destino en Drive |
| `META_IG_TOKEN` | Token de Instagram Login de `@juandiego.data`; habilita la publicación automática |

Sin los tres primeros, la generación falla. Si falta `META_IG_TOKEN`, el lote y
la página se generan y Actions advierte que Instagram sigue desconectado.

## Conectar Meta

La cuenta debe ser profesional y pública. En Meta for Developers creá una app
Business, agregá Instagram con *API setup with Instagram login*, añadí
`@juandiego.data` como cuenta y generá un token con
`instagram_business_basic` e `instagram_business_content_publish`.
Colocá ese token únicamente en el secret `META_IG_TOKEN` de GitHub Actions.
No hace falta una página de Facebook para este método. El token generado desde
el panel dura 60 días; renovalo y actualizá el secret antes de que venza.

Para probar la conexión sin publicar, ejecutá `python -m src.meta` con
`META_IG_TOKEN` en el entorno. Para publicar un lote concreto manualmente:

```powershell
python -m src.meta --publicar-lote salida/lote-AAAA-MM-DD --base-url https://jdcaballero15.github.io/datasnake_contenido/
```

Referencias: [crear la app](https://developers.facebook.com/documentation/instagram-platform/create-an-instagram-app),
[generar el token](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/get-started)
y [publicar contenido](https://developers.facebook.com/documentation/instagram-platform/content-publishing).

## Puntos de cambio

| Cambio | Archivo |
|---|---|
| Hora del cron | `.github/workflows/contenido.yml` |
| Cantidad diaria, handle y colores | `src/config.py` |
| Voz y reglas de redacción | `src/redaccion/prompts.py` |
| Fuentes de novedades | `datos/feeds.json` |
| Temas evergreen | `datos/comparativas.json`, `datos/roles.json`, `datos/tips.json` |
| Diseño de carruseles | `plantillas/*.html` |
| Publicación a Instagram | `src/meta.py` |
