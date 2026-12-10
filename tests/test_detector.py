"""Pruebas de integración del detector con el modelo real y una foto de samples/."""

import pytest
from PIL import Image

from foodcheck import config
from foodcheck.detector import (
    Detection,
    IngredientDetector,
    ModelNotFoundError,
    draw_boxes,
    unique_ingredients,
)

SAMPLE = config.BASE_DIR / "samples" / "03_banano_fresa_manzana_leche.jpeg"

# Cargan el modelo, así que solo se ejecutan con: pytest -m slow
pytestmark = pytest.mark.slow


@pytest.fixture(scope="module")
def detector() -> IngredientDetector:
    return IngredientDetector()


@pytest.fixture(scope="module")
def image() -> Image.Image:
    return Image.open(SAMPLE).convert("RGB")


def test_detect_returns_valid_detections(detector, image):
    detections = detector.detect(image)
    assert detections
    for detection in detections:
        assert isinstance(detection, Detection)
        assert detection.ingredient in config.VOCABULARY
        assert detection.label_es == config.VOCABULARY[detection.ingredient]
        assert config.CONFIDENCE_THRESHOLD <= detection.confidence <= 1
        x1, y1, x2, y2 = detection.box
        assert 0 <= x1 < x2 <= image.width
        assert 0 <= y1 < y2 <= image.height


def test_unique_ingredients_has_no_duplicates(detector, image):
    names = unique_ingredients(detector.detect(image))
    assert len(names) == len(set(names))
    assert "banana" in names


def test_draw_boxes_does_not_modify_the_original(detector, image):
    original = image.tobytes()
    boxed = draw_boxes(image, detector.detect(image))
    assert image.tobytes() == original
    assert boxed.tobytes() != original


def test_missing_model_has_clear_message(tmp_path):
    with pytest.raises(ModelNotFoundError, match="No se pudo cargar el modelo"):
        IngredientDetector(tmp_path / "no_existe.pt")
