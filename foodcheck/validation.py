"""Validación de las entradas del usuario antes de procesarlas."""

from collections.abc import Collection
from io import BytesIO
from pathlib import Path
from typing import Protocol

from PIL import Image, ImageOps

from foodcheck import config

INVALID_FORMAT_MESSAGE = "Formato no válido. Sube una imagen JPG o PNG."
TOO_LARGE_MESSAGE = (
    f"La imagen supera los {config.MAX_IMAGE_MB} MB. Usa una imagen más liviana."
)
UNREADABLE_MESSAGE = "No se pudo leer la imagen. Intenta con otro archivo."
NO_INGREDIENTS_MESSAGE = "Selecciona al menos un ingrediente para buscar platos."


class ValidationError(Exception):
    """Entrada inválida. Su texto está pensado para mostrarse al usuario."""


class UploadedImage(Protocol):
    """Lo que se necesita de un archivo subido (lo cumple el de Streamlit)."""

    name: str

    def getvalue(self) -> bytes: ...


def validate_image(file: UploadedImage) -> Image.Image:
    """Revisa formato, tamaño e integridad, y devuelve la imagen en RGB.

    La imagen se procesa en memoria: nunca se escribe en disco.
    """
    extension = Path(file.name).suffix.lower().lstrip(".")
    if extension not in config.ALLOWED_EXTENSIONS:
        raise ValidationError(INVALID_FORMAT_MESSAGE)

    data = file.getvalue()
    if len(data) > config.MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(TOO_LARGE_MESSAGE)

    try:
        image = Image.open(BytesIO(data))
        real_format = image.format
        # load() decodifica todo el archivo; así se detectan las imágenes cortadas.
        image.load()
        # Los celulares guardan la rotación aparte; sin esto la foto puede salir de lado.
        image = ImageOps.exif_transpose(image).convert("RGB")
    except Exception as error:
        raise ValidationError(UNREADABLE_MESSAGE) from error

    # La extensión se puede cambiar a mano, así que también se revisa el contenido.
    # MPO es la variante de JPEG que producen algunos celulares.
    if real_format not in ("JPEG", "PNG", "MPO"):
        raise ValidationError(INVALID_FORMAT_MESSAGE)
    return image


def validate_top_n(n: int) -> int:
    """Verifica que el número de platos esté en el rango permitido."""
    if not isinstance(n, int) or not config.MIN_TOP_N <= n <= config.MAX_TOP_N:
        raise ValidationError(
            f"El número de platos debe estar entre {config.MIN_TOP_N} y {config.MAX_TOP_N}."
        )
    return n


def validate_profile(name: str) -> str:
    """Verifica que el perfil sea uno de los definidos."""
    if name not in config.PROFILES:
        raise ValidationError("Perfil no válido. Elige uno de la lista.")
    return name


def validate_ingredients(ingredients: Collection[str]) -> Collection[str]:
    """Verifica que haya al menos un ingrediente confirmado."""
    if not ingredients:
        raise ValidationError(NO_INGREDIENTS_MESSAGE)
    return ingredients
