"""Prepara YOLO-World con el vocabulario de FoodCheck (se ejecuta una sola vez, con internet).

YOLO-World busca en la imagen las palabras que se le indiquen. Para eso, un segundo modelo
(CLIP) convierte cada palabra en un vector de números llamado *embedding*. Aquí se calculan
esos vectores una vez y se guardan dentro del modelo, de modo que la aplicación ya no
necesita ni CLIP ni internet.

Uso: python scripts/prepare_model.py
"""

import sys
from pathlib import Path

# Permite importar el paquete foodcheck al ejecutar el script directamente.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ultralytics import YOLOWorld  # noqa: E402

from foodcheck import config  # noqa: E402


def prepare_model() -> Path:
    """Crea el modelo con el vocabulario de ingredientes y devuelve su ruta."""
    config.MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Si los pesos base no existen, ultralytics los descarga en esta ruta.
    model = YOLOWorld(str(config.BASE_MODEL_PATH))
    model.set_classes(list(config.VOCABULARY))
    model.save(str(config.MODEL_PATH))
    return config.MODEL_PATH


def main() -> None:
    """Ejecuta la preparación e informa el resultado en consola."""
    try:
        path = prepare_model()
    except Exception as error:
        print(f"No se pudo preparar el modelo. Revisa la conexión a internet.\nDetalle: {error}")
        sys.exit(1)
    print(f"Modelo creado en {path} con {len(config.VOCABULARY)} ingredientes.")


if __name__ == "__main__":
    main()
