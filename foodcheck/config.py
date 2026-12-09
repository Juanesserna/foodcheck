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

# --- Vocabulario detectable (RN-03, Anexo A) ---
# Inglés (lo que entienden el modelo y el dataset) -> español (lo que ve el usuario).
VOCABULARY = {
    # Proteínas
    "egg": "huevo",
    "chicken": "pollo",
    "beef": "carne de res",
    "ground beef": "carne molida",
    "pork": "cerdo",
    "bacon": "tocineta",
    "ham": "jamón",
    "sausage": "salchicha",
    "fish": "pescado",
    "salmon": "salmón",
    "tuna": "atún",
    "shrimp": "camarón",
    # Lácteos
    "milk": "leche",
    "cheese": "queso",
    "butter": "mantequilla",
    "yogurt": "yogur",
    "cream": "crema de leche",
    # Verduras
    "tomato": "tomate",
    "onion": "cebolla",
    "green onion": "cebolla larga",
    "garlic": "ajo",
    "potato": "papa",
    "sweet potato": "batata",
    "carrot": "zanahoria",
    "bell pepper": "pimentón",
    "chili pepper": "ají",
    "lettuce": "lechuga",
    "cabbage": "repollo",
    "broccoli": "brócoli",
    "cauliflower": "coliflor",
    "spinach": "espinaca",
    "cucumber": "pepino",
    "zucchini": "calabacín",
    "eggplant": "berenjena",
    "mushroom": "champiñón",
    "corn": "maíz",
    "peas": "arvejas",
    "green beans": "habichuelas",
    "celery": "apio",
    "pumpkin": "ahuyama",
    "avocado": "aguacate",
    "cilantro": "cilantro",
    "ginger": "jengibre",
    # Frutas
    "banana": "banano",
    "plantain": "plátano",
    "apple": "manzana",
    "orange": "naranja",
    "lemon": "limón",
    "strawberry": "fresa",
    "pineapple": "piña",
    "mango": "mango",
    "grapes": "uvas",
    "pear": "pera",
    "coconut": "coco",
    "blueberries": "arándanos",
    # Granos y harinas
    "rice": "arroz",
    "pasta": "pasta",
    "bread": "pan",
    "tortilla": "tortilla",
    "flour": "harina",
    "oats": "avena",
    "beans": "fríjoles",
    "lentils": "lentejas",
    "chickpeas": "garbanzos",
    # Otros
    "chocolate": "chocolate",
    "honey": "miel",
    "peanut butter": "mantequilla de maní",
    "walnuts": "nueces",
    "almonds": "almendras",
    "tomato sauce": "salsa de tomate",
    "mayonnaise": "mayonesa",
}

# --- Despensa básica (RN-02) ---
# Se asume siempre disponible: no se detecta ni cuenta como faltante.
PANTRY = {
    "salt": "sal",
    "pepper": "pimienta",
    "water": "agua",
    "oil": "aceite",
    "vegetable oil": "aceite vegetal",
    "olive oil": "aceite de oliva",
    "sugar": "azúcar",
    "vinegar": "vinagre",
    "cumin": "comino",
    "oregano": "orégano",
    "paprika": "paprika",
    "cinnamon": "canela",
    "bay leaf": "laurel",
    "thyme": "tomillo",
    "basil": "albahaca seca",
    "dried parsley": "perejil seco",
    "chili powder": "chile en polvo",
    "garlic powder": "ajo en polvo",
    "onion powder": "cebolla en polvo",
}

# --- Carnes y pescados (el perfil Vegetariano los excluye) ---
MEAT_INGREDIENTS = frozenset(
    {
        "chicken",
        "beef",
        "ground beef",
        "pork",
        "bacon",
        "ham",
        "sausage",
        "fish",
        "salmon",
        "tuna",
        "shrimp",
    }
)
