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
BASE_MODEL_PATH = BASE_DIR / "models" / "yolov8l-worldv2.pt"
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
# Ajustado con las fotos de samples/ (T-32): hasta 0.40 no se pierden aciertos y desde 0.45 sí;
# 0.30 deja margen para fotos nuevas.
CONFIDENCE_THRESHOLD = 0.30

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

# --- Sinónimos (plurales y variantes de Food.com) ---
# Cada texto apunta a un término de VOCABULARY, a uno de PANTRY, o a None cuando
# contiene el nombre de un ingrediente pero en realidad es otra cosa.
SYNONYMS = {
    # Proteínas
    "eggs": "egg",
    "chickens": "chicken",
    "steak": "beef",
    "steaks": "beef",
    "hamburger": "ground beef",
    "ground chuck": "ground beef",
    "lean ground beef": "ground beef",
    "extra lean ground beef": "ground beef",
    "pork chops": "pork",
    "salt pork": "pork",
    "sausages": "sausage",
    "fish fillets": "fish",
    "salmon fillets": "salmon",
    "tuna in water": "tuna",
    "prawns": "shrimp",
    "shrimps": "shrimp",
    # Lácteos
    "yoghurt": "yogurt",
    "cheddar": "cheese",
    "mozzarella": "cheese",
    "parmesan": "cheese",
    "pepper jack cheese": "cheese",
    "monterey jack pepper cheese": "cheese",
    # Verduras
    "tomatoes": "tomato",
    "onions": "onion",
    "green onions": "green onion",
    "scallion": "green onion",
    "scallions": "green onion",
    "spring onion": "green onion",
    "spring onions": "green onion",
    "garlic cloves": "garlic",
    "potatoes": "potato",
    "sweet potatoes": "sweet potato",
    "carrots": "carrot",
    "bell peppers": "bell pepper",
    "green pepper": "bell pepper",
    "green peppers": "bell pepper",
    "red pepper": "bell pepper",
    "red peppers": "bell pepper",
    "yellow pepper": "bell pepper",
    "chili peppers": "chili pepper",
    "chile pepper": "chili pepper",
    "chile peppers": "chili pepper",
    "banana pepper": "chili pepper",
    "jalapeno": "chili pepper",
    "jalapenos": "chili pepper",
    "jalapeno pepper": "chili pepper",
    "jalapeno peppers": "chili pepper",
    "green chilies": "chili pepper",
    "green chilies with juice": "chili pepper",
    "romaine": "lettuce",
    "broccoli florets": "broccoli",
    "cauliflower florets": "cauliflower",
    "cucumbers": "cucumber",
    "zucchinis": "zucchini",
    "courgette": "zucchini",
    "courgettes": "zucchini",
    "eggplants": "eggplant",
    "mushrooms": "mushroom",
    "pea": "peas",
    "sugar snap peas": "peas",
    "green bean": "green beans",
    "avocados": "avocado",
    "coriander leaves": "cilantro",
    "gingerroot": "ginger",
    # Frutas
    "bananas": "banana",
    "plantains": "plantain",
    "apples": "apple",
    "oranges": "orange",
    "lemons": "lemon",
    "strawberries": "strawberry",
    "mangoes": "mango",
    "mangos": "mango",
    "grape": "grapes",
    "pears": "pear",
    "blueberry": "blueberries",
    # Granos y harinas
    "spaghetti": "pasta",
    "macaroni": "pasta",
    "penne": "pasta",
    "fettuccine": "pasta",
    "linguine": "pasta",
    "noodles": "pasta",
    "breadcrumbs": "bread",
    "bread crumbs": "bread",
    "tortillas": "tortilla",
    "oat": "oats",
    "oatmeal": "oats",
    "bean": "beans",
    "butter beans": "beans",
    "lentil": "lentils",
    "chickpea": "chickpeas",
    "garbanzo beans": "chickpeas",
    # Otros
    "walnut": "walnuts",
    "almond": "almonds",
    "tomato paste": "tomato sauce",
    "spaghetti sauce": "tomato sauce",
    "pasta sauce": "tomato sauce",
    "marinara sauce": "tomato sauce",
    "mayo": "mayonnaise",
    # Despensa
    "salt and pepper": "salt",
    "salt & pepper": "salt",
    "peppercorns": "pepper",
    "red pepper flakes": "pepper",
    "crushed red pepper flakes": "pepper",
    "oils": "oil",
    "coconut oil": "oil",
    "corn oil": "oil",
    "almond oil": "oil",
    "walnut oil": "oil",
    "bay leaves": "bay leaf",
    "apple cider vinegar": "vinegar",
    "hamburger bun": "bread",
    "hamburger buns": "bread",
    "chick-peas": "chickpeas",
    "tuna fish": "tuna",
    "honey-roasted ham": "ham",
    "celery salt": "salt",
    "garlic salt": "salt",
    "granulated garlic": "garlic powder",
    "dried onion flakes": "onion powder",
    "ground red pepper": "pepper",
    "sugar snap pea": "peas",
    "habanero pepper": "chili pepper",
    "serrano pepper": "chili pepper",
    "hot pepper": "chili pepper",
    "hot pepper flakes": "pepper",
}

# --- Exclusiones ---
# Textos que contienen el nombre de un ingrediente pero son otra cosa (por ejemplo,
# "chicken broth" no es pollo). Se revisan antes que cualquier otra regla.
EXCLUDED_TERMS = (
    # Productos preparados
    "broth", "stock", "soup", "bouillon", "extract", "syrup", "jam", "jelly", "preserves",
    "marmalade", "chutney", "seasoning", "mix", "spray", "gravy", "substitute", "flavoring",
    "flavor", "dough", "pesto", "liqueur", "rum", "mustard", "cereal", "gelatin", "jell-o",
    "starch", "shortening",
    # Animales que no están en el vocabulario: si se ignoraran, la receta parecería vegetariana
    "turkey", "lamb", "veal", "duck", "venison", "rabbit", "goose", "crab", "crabmeat",
    "lobster", "clam", "clams", "oysters", "mussels", "scallops", "squid", "anchovy",
    "anchovies", "pepperoni", "salami", "prosciutto", "franks", "meatballs", "meat sauce",
    "with meat", "tartar sauce",
    # Frases específicas
    "fish sauce", "steak sauce", "chili-garlic sauce", "coconut milk", "almond milk",
    "cream of coconut", "cream of tartar", "ice cream", "apple juice", "pepper sauce",
    "apple butter", "pie filling", "pie spice", "ginger ale", "rice wine", "rice krispies",
    "corn flakes", "corn chips", "tortilla chips", "potato chips", "water chestnut", "water chestnuts",
    "artichoke", "vanilla bean", "vanilla beans", "bean sprouts", "egg roll", "celery seed",
    "celery seeds", "pumpkin seeds",
)
