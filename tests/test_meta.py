import pytest
import json

from src import meta


class Respuesta:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


class Sesion:
    def __init__(self):
        self.posts = []
        self.gets = []

    def post(self, url, data, headers, timeout):
        self.posts.append((url, data))
        return Respuesta({"id": str(len(self.posts))})

    def get(self, url, params, headers, timeout):
        self.gets.append((url, params))
        if url.endswith("/media"):
            return Respuesta({"data": []})
        return Respuesta({"status_code": "FINISHED"})

    def head(self, url, timeout):
        self.gets.append((url, None))
        return Respuesta({})


def test_publicar_pieza_respeta_orden_y_guarda_resultado(tmp_path):
    pieza = tmp_path / "lote-2026-12-08" / "01-tip"
    pieza.mkdir(parents=True)
    (pieza / "02.jpg").write_bytes(b"JPEG")
    (pieza / "01.jpg").write_bytes(b"JPEG")
    (pieza / "caption.txt").write_text("Texto #ingenieriadedatos", encoding="utf-8")
    sesion = Sesion()

    media_id = meta.publicar_pieza(
        pieza, "https://example.com/datasnake_contenido/", "123", "secreto",
        sesion=sesion, pausa=lambda _: None,
    )

    assert media_id == "4"
    assert sesion.posts[0][1]["image_url"].endswith("/01.jpg")
    assert sesion.posts[1][1]["image_url"].endswith("/02.jpg")
    assert sesion.posts[2][1] == {
        "media_type": "CAROUSEL", "children": "1,2", "caption": "Texto #ingenieriadedatos"
    }
    assert sesion.posts[3][0].endswith("/123/media_publish")
    assert (pieza / "meta-publicado.json").exists()
    with pytest.raises(ValueError, match="publicada"):
        meta.publicar_pieza(pieza, "https://example.com/", "123", "secreto", sesion=sesion)
    assert len(sesion.posts) == 4


def test_publicar_lote_guarda_estado_y_evitala_republicacion(tmp_path):
    lote = tmp_path / "lote-2026-12-10"
    pieza = lote / "01-tip"
    pieza.mkdir(parents=True)
    for numero in (1, 2):
        (pieza / f"{numero:02d}.jpg").write_bytes(b"JPEG")
    (pieza / "caption.txt").write_text("Un consejo de dbt", encoding="utf-8")
    (pieza / "meta.json").write_text(json.dumps({"ig_handle": "juandiego.data"}), encoding="utf-8")
    estado = tmp_path / "publicaciones.json"
    sesion = Sesion()

    meta.publicar_lote(lote, "https://example.com/", "123", "secreto", estado, sesion=sesion, pausa=lambda _: None)
    assert json.loads(estado.read_text(encoding="utf-8"))["lote-2026-12-10/01-tip"] == "4"
    assert len(sesion.posts) == 4

    meta.publicar_lote(lote, "https://example.com/", "123", "secreto", estado, sesion=sesion, pausa=lambda _: None)
    assert len(sesion.posts) == 4


def test_publicar_lote_omite_contenido_de_otra_cuenta(tmp_path):
    lote = tmp_path / "lote-2026-12-10"
    pieza = lote / "01-tip"
    pieza.mkdir(parents=True)
    (pieza / "meta.json").write_text(json.dumps({"ig_handle": "data.snake"}), encoding="utf-8")
    sesion = Sesion()
    with pytest.raises(ValueError, match="juandiego.data"):
        meta.publicar_lote(lote, "https://example.com/", "123", "secreto", tmp_path / "estado.json", sesion=sesion)
    assert not sesion.posts


def test_publicar_lote_reconoce_post_previo_en_instagram(tmp_path):
    lote = tmp_path / "lote-2026-12-10"
    pieza = lote / "01-tip"
    pieza.mkdir(parents=True)
    for numero in (1, 2):
        (pieza / f"{numero:02d}.jpg").write_bytes(b"JPEG")
    (pieza / "caption.txt").write_text("Ya publicado", encoding="utf-8")
    (pieza / "meta.json").write_text(json.dumps({"ig_handle": "juandiego.data"}), encoding="utf-8")

    class SesionConPost(Sesion):
        def get(self, url, params, headers, timeout):
            if url.endswith("/media"):
                return Respuesta({"data": [{"id": "post-existente", "caption": "Ya publicado"}]})
            return super().get(url, params, headers, timeout)

    sesion = SesionConPost()
    estado = tmp_path / "publicaciones.json"
    meta.publicar_lote(lote, "https://example.com/", "123", "secreto", estado, sesion=sesion)
    assert not sesion.posts
    assert json.loads(estado.read_text(encoding="utf-8"))["lote-2026-12-10/01-tip"] == "post-existente"
