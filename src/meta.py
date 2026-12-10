"""Publicación de carruseles en Instagram mediante Instagram Login.

Las imágenes JPEG deben estar disponibles en la página pública generada por
src.web.pagina antes de llamar a Meta.
"""

import argparse
import json
import os
import time
from pathlib import Path
from urllib.parse import quote

import requests

API = "https://graph.instagram.com/v27.0"


def _datos(respuesta):
    respuesta.raise_for_status()
    datos = respuesta.json()
    if "error" in datos:
        raise RuntimeError(datos["error"].get("message", "Error de Meta"))
    return datos


def verificar_cuenta(token: str, sesion=requests) -> dict:
    datos = _datos(sesion.get(
        f"{API}/me", params={"fields": "user_id,username,account_type"},
        headers={"Authorization": f"Bearer {token}"}, timeout=30,
    ))
    if "data" in datos:
        datos = datos["data"][0]
    if not datos.get("user_id") or not datos.get("username"):
        raise ValueError("Meta no devolvió el ID y usuario de Instagram")
    return datos


def _esperar_contenedor(contenedor: str, token: str, sesion, pausa) -> None:
    for intento in range(12):
        datos = _datos(sesion.get(
            f"{API}/{contenedor}", params={"fields": "status_code"},
            headers={"Authorization": f"Bearer {token}"}, timeout=30,
        ))
        estado = datos.get("status_code")
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Contenedor {contenedor}: {estado}")
        if intento < 11:
            pausa(5)
    raise TimeoutError(f"Contenedor {contenedor} no terminó de procesarse")


def publicar_pieza(pieza: Path, base_url: str, user_id: str, token: str,
                   sesion=requests, pausa=time.sleep) -> str:
    """Publica una sola pieza, en orden, y anota el ID devuelto por Meta."""
    if (pieza / "meta-publicado.json").exists():
        raise ValueError("Esta pieza ya está publicada según meta-publicado.json")
    imagenes = sorted(pieza.glob("*.jpg"))
    if not 2 <= len(imagenes) <= 20:
        raise ValueError("Un carrusel necesita entre 2 y 20 placas JPEG")
    caption = (pieza / "caption.txt").read_text(encoding="utf-8").strip()
    if not caption:
        raise ValueError("El caption está vacío")
    if not base_url.startswith("https://"):
        raise ValueError("La URL pública debe usar HTTPS")

    def post(ruta: str, datos: dict) -> str:
        respuesta = sesion.post(
            f"{API}/{user_id}/{ruta}", data=datos,
            headers={"Authorization": f"Bearer {token}"}, timeout=30,
        )
        return _datos(respuesta)["id"]

    hijos = []
    for imagen in imagenes:
        partes = [quote(p, safe="") for p in (pieza.parent.name, pieza.name, imagen.name)]
        url = base_url.rstrip("/") + "/media/" + "/".join(partes)
        hijo = post("media", {"image_url": url, "is_carousel_item": "true"})
        _esperar_contenedor(hijo, token, sesion, pausa)
        hijos.append(hijo)
    padre = post("media", {"media_type": "CAROUSEL", "children": ",".join(hijos),
                           "caption": caption})
    _esperar_contenedor(padre, token, sesion, pausa)
    media_id = post("media_publish", {"creation_id": padre})
    (pieza / "meta-publicado.json").write_text(
        json.dumps({"media_id": media_id, "container_id": padre}, indent=2),
        encoding="utf-8",
    )
    return media_id


def publicar_lote(lote: Path, base_url: str, user_id: str, token: str,
                  estado: Path, sesion=requests, pausa=time.sleep) -> dict:
    """Publica las piezas de un lote y registra IDs para reintentos seguros."""
    if not lote.is_dir() or not lote.name.startswith("lote-"):
        raise ValueError(f"Lote inexistente o inválido: {lote}")
    if not base_url.startswith("https://"):
        raise ValueError("La URL pública debe usar HTTPS")
    publicados = json.loads(estado.read_text(encoding="utf-8")) if estado.exists() else {}
    piezas = sorted(p for p in lote.iterdir() if p.is_dir())
    if not piezas:
        raise ValueError(f"El lote no contiene piezas: {lote}")
    for pieza in piezas:
        clave = f"{lote.name}/{pieza.name}"
        if clave in publicados:
            continue
        meta = json.loads((pieza / "meta.json").read_text(encoding="utf-8"))
        if meta.get("ig_handle") != "juandiego.data":
            raise ValueError(f"La pieza {clave} no corresponde a @juandiego.data")
        imagenes = sorted(pieza.glob("*.jpg"))
        if not 2 <= len(imagenes) <= 20:
            raise ValueError(f"La pieza {clave} requiere entre 2 y 20 JPEG")
        for imagen in imagenes:
            partes = [quote(p, safe="") for p in (lote.name, pieza.name, imagen.name)]
            url = base_url.rstrip("/") + "/media/" + "/".join(partes)
            for intento in range(5):
                try:
                    sesion.head(url, timeout=30).raise_for_status()
                    break
                except requests.RequestException:
                    if intento == 4:
                        raise
                    pausa(10)
        # Si Meta publicó y el runner falló antes de guardar el estado, buscar
        # el caption reciente evita crear un segundo post en la siguiente corrida.
        caption = (pieza / "caption.txt").read_text(encoding="utf-8").strip()
        recientes = _datos(sesion.get(
            f"{API}/{user_id}/media", params={"fields": "id,caption", "limit": 25},
            headers={"Authorization": f"Bearer {token}"}, timeout=30,
        ))
        anterior = next((m["id"] for m in recientes.get("data", [])
                         if m.get("caption", "").strip() == caption), None)
        if (pieza / "meta-publicado.json").exists():
            anterior = json.loads((pieza / "meta-publicado.json").read_text(encoding="utf-8"))["media_id"]
        media_id = anterior or publicar_pieza(pieza, base_url, user_id, token, sesion, pausa)
        publicados[clave] = media_id
        estado.parent.mkdir(parents=True, exist_ok=True)
        estado.write_text(json.dumps(publicados, ensure_ascii=False, indent=2), encoding="utf-8")
    return publicados


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Verificar o publicar en Instagram")
    parser.add_argument("--publicar", type=Path, metavar="CARPETA_PIEZA",
                        help="Publica esa pieza; sin esta opción solo verifica la cuenta")
    parser.add_argument("--publicar-lote", type=Path, metavar="CARPETA_LOTE",
                        help="Publica todas las piezas del lote")
    parser.add_argument("--estado", type=Path, default=Path("estado/publicaciones_meta.json"))
    parser.add_argument("--base-url", default=os.environ.get("GITHUB_PAGES_URL", ""),
                        help="URL pública de GitHub Pages")
    args = parser.parse_args(argv)
    token = os.environ.get("META_IG_TOKEN", "")
    if not token:
        parser.error("Falta META_IG_TOKEN en el entorno")
    cuenta = verificar_cuenta(token)
    if cuenta["username"].lower().lstrip("@") != "juandiego.data":
        parser.error(f"El token corresponde a @{cuenta['username']}, no a @juandiego.data")
    print(f"Cuenta conectada: @{cuenta['username']} (ID {cuenta['user_id']})")
    if args.publicar:
        media_id = publicar_pieza(args.publicar, args.base_url, cuenta["user_id"], token)
        print(f"Carrusel publicado: {media_id}")
    if args.publicar_lote:
        publicados = publicar_lote(args.publicar_lote, args.base_url, cuenta["user_id"],
                                   token, args.estado)
        print(f"Publicaciones registradas: {publicados}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
