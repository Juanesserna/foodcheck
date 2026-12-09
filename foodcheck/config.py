"""Configuración central de FoodCheck.

Única fuente de rutas, límites, umbrales, perfiles y listas de ingredientes.
Los demás módulos importan estos valores en lugar de escribirlos de nuevo.
"""

from pathlib import Path

# --- Rutas ---
# Se calculan desde este archivo para que funcionen sin importar desde dónde se ejecute.
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_RECIPES_PATH = BASE_DIR / "data" / "raw" / "RAW_recipes.csv"
PROCESSED_RECIPES_PATH = BASE_DIR / "data" / "processed" / "recipes_clean.csv"
BASE_MODEL_PATH = BASE_DIR / "models" / "yolov8s-worldv2.pt"
MODEL_PATH = BASE_DIR / "models" / "foodcheck_world.pt"

# --- Validación de imagen (RF-02) ---
MAX_IMAGE_MB = 10
ALLOWED_EXTENSIONS = ("jpg", "jpeg", "png")

# --- Número de platos por grupo (RF-06, RN-07) ---
DEFAULT_TOP_N = 5
MIN_TOP_N = 1
MAX_TOP_N = 10

# --- Recomendación (RN-01, RN-05) ---
# Una receta con más faltantes que este valor no se muestra.
MAX_MISSING = 2
SIMILARITY_WEIGHT = 0.7
PROFILE_WEIGHT = 0.3

# --- Detección (RN-08) ---
# Confianza mínima: qué tan seguro debe estar el modelo para aceptar una detección.
CONFIDENCE_THRESHOLD = 0.15

# --- Etiquetas de perfil (RN-06) ---
LABEL_THRESHOLD = 0.7

# --- Filtros del dataset (RN-04) ---
MIN_INGREDIENTS = 2
MAX_INGREDIENTS = 12
MIN_MINUTES = 1
MAX_MINUTES = 180
MIN_CALORIES = 1
MAX_CALORIES = 3000

# --- Perfiles nutricionales (RF-05) ---
PROFILE_BALANCED = "Balanceado"
PROFILE_HEALTHY = "Saludable"
PROFILE_HIGH_PROTEIN = "Alto en proteína"
PROFILE_LOW_CALORIE = "Bajo en calorías"
PROFILE_VEGETARIAN = "Vegetariano"
PROFILE_INDULGENT = "Antojo/Indulgente"

# El primero es el perfil por defecto.
PROFILES = (
    PROFILE_BALANCED,
    PROFILE_HEALTHY,
    PROFILE_HIGH_PROTEIN,
    PROFILE_LOW_CALORIE,
    PROFILE_VEGETARIAN,
    PROFILE_INDULGENT,
)
