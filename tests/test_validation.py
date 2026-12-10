"""Pruebas de las validaciones."""

from io import BytesIO

import pytest
from PIL import Image

from foodcheck import config
from foodcheck.validation import (
    ValidationError,
    validate_image,
    validate_ingredients,
    validate_profile,
    validate_top_n,
)


class FakeUpload:
    """Imita el archivo que entrega Streamlit."""

    def __init__(self, name: str, data: bytes) -> None:
        self.name = name
        self._data = data

    def getvalue(self) -> bytes:
        return self._data


def image_bytes(image_format: str, mode: str = "RGB") -> bytes:
    buffer = BytesIO()
    Image.new(mode, (40, 30), "red").save(buffer, format=image_format)
    return buffer.getvalue()


@pytest.mark.parametrize(
    ("name", "image_format"),
    [("foto.jpg", "JPEG"), ("foto.JPEG", "JPEG"), ("foto.png", "PNG")],
)
def test_accepts_valid_images(name, image_format):
    """CP-01."""
    image = validate_image(FakeUpload(name, image_bytes(image_format)))
    assert image.mode == "RGB"
    assert image.size == (40, 30)


def test_converts_transparent_png_to_rgb():
    image = validate_image(FakeUpload("foto.png", image_bytes("PNG", "RGBA")))
    assert image.mode == "RGB"


def test_rejects_gif():
    """CP-02."""
    with pytest.raises(ValidationError, match="Formato no válido"):
        validate_image(FakeUpload("foto.gif", image_bytes("GIF")))


def test_rejects_gif_renamed_as_jpg():
    with pytest.raises(ValidationError, match="Formato no válido"):
        validate_image(FakeUpload("foto.jpg", image_bytes("GIF")))


def test_rejects_file_over_size_limit():
    """CP-03."""
    data = b"0" * (12 * 1024 * 1024)
    with pytest.raises(ValidationError, match="supera los 10 MB"):
        validate_image(FakeUpload("foto.png", data))


@pytest.mark.parametrize(
    "data",
    [b"esto no es una imagen", b"", image_bytes("JPEG")[:100]],
    ids=["bytes al azar", "vacío", "cortada"],
)
def test_rejects_corrupt_image(data):
    """CP-04."""
    with pytest.raises(ValidationError, match="No se pudo leer la imagen"):
        validate_image(FakeUpload("foto.jpg", data))


@pytest.mark.parametrize("n", [config.MIN_TOP_N, config.DEFAULT_TOP_N, config.MAX_TOP_N])
def test_accepts_top_n_in_range(n):
    assert validate_top_n(n) == n


@pytest.mark.parametrize("n", [0, 11, -1, 2.5])
def test_rejects_top_n_out_of_range(n):
    with pytest.raises(ValidationError, match="entre 1 y 10"):
        validate_top_n(n)


def test_profiles():
    for profile in config.PROFILES:
        assert validate_profile(profile) == profile
    with pytest.raises(ValidationError, match="Perfil no válido"):
        validate_profile("Keto")


def test_requires_at_least_one_ingredient():
    """CP-08."""
    assert validate_ingredients(["egg"]) == ["egg"]
    with pytest.raises(ValidationError, match="Selecciona al menos un ingrediente"):
        validate_ingredients([])
