"""Detección de ingredientes en una foto con YOLO-World.

El modelo devuelve, por cada objeto que encuentra, un recuadro, el ingrediente que cree
que es y una *confianza* de 0 a 1 que indica qué tan seguro está.
"""

import os
from dataclasses import dataclass
from pathlib import Path

# Deben definirse ANTES de importar ultralytics: evitan que se conecte a internet
# (comprobar conexión, enviar estadísticas o instalar paquetes).
os.environ["YOLO_OFFLINE"] = "True"
os.environ["YOLO_AUTOINSTALL"] = "False"

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from ultralytics import YOLOWorld  # noqa: E402

from foodcheck import config  # noqa: E402
from foodcheck.ingredients import to_spanish  # noqa: E402

BOX_COLOR = "#2E7D32"
TEXT_COLOR = "white"


class ModelNotFoundError(Exception):
    """No existe el modelo preparado."""


@dataclass
class Detection:
    """Un ingrediente encontrado en la imagen."""

    ingredient: str  # Nombre canónico en inglés, por ejemplo "tomato"
    label_es: str  # Nombre para mostrar, por ejemplo "tomate"
    confidence: float
    box: tuple[int, int, int, int]  # x1, y1, x2, y2 en píxeles


class IngredientDetector:
    """Mantiene el modelo cargado en memoria y detecta ingredientes con él."""

    def __init__(
        self,
        model_path: Path = config.MODEL_PATH,
        threshold: float = config.CONFIDENCE_THRESHOLD,
    ) -> None:
        # Sin esta revisión, ultralytics intentaría descargar un archivo que falta.
        if not model_path.exists():
            raise ModelNotFoundError(
                "No se pudo cargar el modelo de detección. Verifica la instalación."
            )
        self.threshold = threshold
        self._model = YOLOWorld(str(model_path))

    def detect(self, image: Image.Image) -> list[Detection]:
        """Devuelve las detecciones con confianza mayor o igual al umbral."""
        result = self._model.predict(image, conf=self.threshold, device="cpu", verbose=False)[0]
        detections = []
        for class_id, confidence, box in zip(
            result.boxes.cls.tolist(), result.boxes.conf.tolist(), result.boxes.xyxy.tolist()
        ):
            name = result.names[int(class_id)]
            x1, y1, x2, y2 = (round(value) for value in box)
            detections.append(Detection(name, to_spanish(name), confidence, (x1, y1, x2, y2)))
        return detections


def unique_ingredients(detections: list[Detection]) -> list[str]:
    """Devuelve los ingredientes detectados sin repetir (3 tomates cuentan una vez)."""
    return list(dict.fromkeys(detection.ingredient for detection in detections))


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    """Usa Arial (tiene tildes y ñ) y, si no está, la fuente incluida en Pillow."""
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


def draw_boxes(image: Image.Image, detections: list[Detection]) -> Image.Image:
    """Devuelve una copia de la imagen con un recuadro y el nombre en español por detección."""
    output = image.copy()
    draw = ImageDraw.Draw(output)
    # El grosor y la letra crecen con la foto para que se lean en cualquier tamaño.
    width = max(2, max(output.size) // 300)
    font = _load_font(max(14, max(output.size) // 45))

    for detection in detections:
        x1, y1, x2, y2 = detection.box
        draw.rectangle((x1, y1, x2, y2), outline=BOX_COLOR, width=width)
        left, top, right, bottom = draw.textbbox((0, 0), detection.label_es, font=font)
        label_width, label_height = right - left + 2 * width, bottom - top + 2 * width
        # La etiqueta va encima del recuadro, o dentro si no cabe arriba.
        label_y = y1 - label_height if y1 >= label_height else y1
        draw.rectangle((x1, label_y, x1 + label_width, label_y + label_height), fill=BOX_COLOR)
        draw.text(
            (x1 + width - left, label_y + width - top),
            detection.label_es,
            fill=TEXT_COLOR,
            font=font,
        )
    return output
