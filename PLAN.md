# PLAN.md — FoodCheck

> **Etapa SDD:** 4. Planificación  
> **Propósito:** explicar cómo se implementarán los requisitos aprobados.

| Campo | Valor |
|---|---|
| Proyecto | FoodCheck |
| Versión | 1.0 |
| Responsable | Juan Esteban Serna Grajales (líder) · Andrés Esteban Mesa · David Muñoz García |
| Fecha | 2026-12-09 |
| Estado | Aprobado |

## 1. Objetivo del plan

Este plan describe **cómo** construir FoodCheck con una arquitectura sencilla, pensada para un equipo que conoce Python, pandas y scikit-learn, pero no redes neuronales.

**Estrategia técnica general:**

- **La red neuronal se usa, pero no se programa.** YOLO-World se usa como una "caja negra" preentrenada: recibe una imagen y una lista de palabras, y devuelve recuadros. El equipo no entrena ni modifica el modelo.
- **La parte de ML que sí construye el equipo es el recomendador**, hecho con pandas y scikit-learn (vectores de ingredientes y similitud coseno), que es lo que el equipo ya domina.
- **El trabajo pesado se hace una sola vez, antes de abrir la app:** dos scripts preparan el dataset de recetas y el modelo con nuestro vocabulario. La app solo **lee** esos archivos ya listos. Así es rápida y funciona sin internet.
- **Cada módulo es un archivo con una sola responsabilidad**, que se puede probar solo. La interfaz únicamente une las piezas.

**Resultado:** una aplicación web local (`streamlit run app.py`) que recibe una foto, detecta ingredientes, permite corregirlos y muestra dos grupos de platos (preparables ya / faltan 1–2 ingredientes) según el perfil nutricional elegido.

## 2. Documentos de referencia

- `CONSTITUTION.md` — versión 1.0 (Aprobada)
- `PROJECT_SPEC.md` — versión 1.0 (Aprobado)
- **Decisiones aprobadas en la clarificación:**
  - Detección con YOLO-World preentrenado y corrección manual del usuario.
  - Dataset Food.com (Kaggle), descargado una sola vez. El equipo ya tiene cuenta.
  - Dos grupos de resultados: 0 faltantes y 1–2 faltantes. No se muestran porcentajes.
  - Seis perfiles nutricionales con etiquetas de "tipo de perfil".
  - 5 platos por grupo por defecto, ajustable hasta 10.
  - Solo se suben fotos desde archivo (sin cámara).
  - Interfaz en español, código en inglés. Nombres y pasos de las recetas en inglés.
  - Paleta "fresca" (verde, crema y naranja).

## 3. Tecnologías y dependencias

Versiones de referencia: son las más recientes disponibles en PyPI para Python 3.14 al 2026-12-09. Al terminar la Fase 1, las versiones que queden instaladas se **fijan** en `requirements.txt` con `pip freeze`.

| Tecnología | Uso | Versión acordada |
|---|---|---|
| Python | Lenguaje del proyecto | 3.14 (alternativa: 3.12 si alguna librería no instala) |
| ultralytics | Cargar y ejecutar YOLO-World | 8.4.x |
| torch (CPU) | Motor que ejecuta la red neuronal (lo instala ultralytics) | 2.15.x |
| Paquete CLIP de Ultralytics | Convertir las palabras del vocabulario en "embeddings" para YOLO-World. Solo se usa en el script de preparación del modelo | Lo instala ultralytics automáticamente |
| pandas | Limpieza y manejo del dataset | 3.1.x |
| numpy | Operaciones con vectores y matrices | 2.5.x |
| scikit-learn | `MultiLabelBinarizer` y `cosine_similarity` | 1.10.x |
| pillow | Abrir y validar imágenes, dibujar recuadros con nombres en español | 13.0.x |
| streamlit | Interfaz web local | 1.68.x |
| pytest | Pruebas automáticas | 9.2.x |
| Modelo `yolov8l-worldv2.pt` (≈ 90 MB) | Pesos preentrenados de YOLO-World | Lo descarga ultralytics |
| Dataset Food.com (`RAW_recipes.csv`) | Recetas, ingredientes, pasos y nutrientes | Versión publicada en Kaggle |

- **Dependencias adicionales:** ninguna fuera de las aprobadas en la constitución. OpenCV llega como dependencia interna de ultralytics, pero **no se usa directamente**: para dibujar se usa Pillow.
- **Justificación de usar Pillow para dibujar:** ultralytics trae su propia función de dibujo, pero escribe las etiquetas en inglés. Con Pillow ponemos los nombres en español y controlamos los colores del tema.

## 4. Arquitectura técnica

- **Arquitectura:** **arquitectura en 3 capas + preparación offline.** Es la más sencilla de explicar:

```text
┌──────────────────────────────────────────────────────────────┐
│ CAPA 1 · PRESENTACIÓN (lo que el usuario ve)                 │
│   app.py  ·  ui_components.py  ·  .streamlit/config.toml     │
└───────────────▲──────────────────────────────┬───────────────┘
                │ resultados                   │ llamadas a funciones
┌───────────────┴──────────────────────────────▼───────────────┐
│ CAPA 2 · LÓGICA (lo que el sistema "piensa")                 │
│   validation.py · detector.py · recommender.py · profiles.py │
│   ingredients.py                                             │
└───────────────▲──────────────────────────────┬───────────────┘
                │ datos y modelo               │ lectura
┌───────────────┴──────────────────────────────▼───────────────┐
│ CAPA 3 · DATOS Y CONFIGURACIÓN (lo que el sistema "sabe")    │
│   config.py · data/processed/recipes_clean.csv               │
│   models/foodcheck_world.pt                                  │
└──────────────────────────────────────────────────────────────┘
              ▲ se generan UNA vez, antes de usar la app
┌─────────────┴────────────────────────────────────────────────┐
│ PREPARACIÓN OFFLINE (scripts/)                               │
│   build_dataset.py  → crea recipes_clean.csv                 │
│   prepare_model.py  → crea foodcheck_world.pt                │
└──────────────────────────────────────────────────────────────┘
```

- **Justificación:**
  - **Regla simple:** cada capa solo habla con la de abajo. La interfaz nunca lee el CSV ni el modelo directamente; siempre pasa por la capa de lógica. Así se cumple el principio de la constitución de que "la interfaz no contiene lógica de ML".
  - **Pruebas fáciles:** la lógica se puede probar con pytest sin abrir Streamlit.
  - **Rendimiento y privacidad:** hacer la limpieza y la preparación del modelo **offline** evita repetir trabajo pesado y elimina la necesidad de internet al usar la app (RNF-01, RNF-02).
  - **Pocas abstracciones:** no se usan patrones avanzados (inyección de dependencias, interfaces, bases de datos). Solo hay **2 clases**, porque guardan algo cargado en memoria: `IngredientDetector` guarda el modelo y `RecipeRecommender` guarda la matriz de recetas. Todo lo demás son **funciones**.
- **Componentes:** `config`, `validation`, `ingredients`, `detector`, `profiles`, `recommender`, `ui_components`, `app`, `build_dataset`, `prepare_model` (detalle en la sección 6).
- **Comunicación entre componentes:**
  - Son llamadas directas a funciones de Python que intercambian tipos simples: `PIL.Image`, `list`, `set`, `dict` y `pandas.DataFrame`.
  - Los resultados de detección y de recomendación se representan con `dataclasses` sencillas (`Detection`, `Recommendation`), que son "cajitas" con atributos con nombre.
  - No hay red, API ni base de datos entre los componentes.

## 5. Estructura de carpetas

```text
FoodCheck/
├── CONSTITUTION.md
├── PROJECT_SPEC.md
├── PLAN.md
├── TASKS.md
├── README.md
├── requirements.txt
├── .gitignore
├── app.py                        # Punto de entrada (capa 1)
├── .streamlit/
│   └── config.toml               # Tema y límite de subida (10 MB)
├── foodcheck/                    # Paquete principal (capas 2 y 3)
│   ├── __init__.py
│   ├── config.py
│   ├── validation.py
│   ├── ingredients.py
│   ├── detector.py
│   ├── profiles.py
│   ├── recommender.py
│   └── ui_components.py
├── scripts/                      # Preparación offline (se ejecutan una vez)
│   ├── build_dataset.py
│   └── prepare_model.py
├── data/
│   ├── raw/                      # RAW_recipes.csv (no se sube a Git)
│   └── processed/                # recipes_clean.csv
├── models/                       # yolov8l-worldv2.pt y foodcheck_world.pt (no se suben)
├── samples/                      # Fotos de prueba tomadas por el equipo
├── docs/
│   └── evidencias/               # Capturas y salidas de pruebas
└── tests/
    ├── conftest.py               # Datos de prueba compartidos (mini-dataset)
    ├── test_validation.py
    ├── test_ingredients.py
    ├── test_profiles.py
    ├── test_recommender.py
    └── test_detector.py          # Prueba de integración con una foto de samples/
```

**Cambios respecto a `PROJECT_SPEC.md` (sección 9):**

| Cambio | Justificación |
|---|---|
| Se agrega `scripts/prepare_model.py` | YOLO-World necesita convertir el vocabulario en *embeddings* con CLIP. Hacerlo **una vez** y guardar el modelo resultante (`foodcheck_world.pt`) permite que la app funcione sin internet y arranque más rápido (RNF-01, RNF-02). |
| Se elimina `repository.py` | Cargar un CSV es una sola función. Para simplificar, `load_recipes()` vive en `recommender.py` y no se crea la clase `RecipeRepository`. |
| Se agrega `docs/evidencias/` | Guarda la evidencia de pruebas que exige la constitución ("no declarar pruebas exitosas sin evidencia"). |
| Se agrega `tests/conftest.py` | Contiene un mini-dataset de 6–8 recetas inventadas **solo para pruebas**, para que los tests sean rápidos y no dependan del dataset real. |

## 6. Módulos y responsabilidades

> El **responsable sugerido** es quien lidera el módulo; los otros integrantes pueden apoyar. La división busca que cada persona trabaje en archivos distintos para evitar conflictos.

### Módulo 1 — Configuración (`foodcheck/config.py`)

- **Responsabilidad:** ser la única fuente de constantes del proyecto.
- **Entradas:** ninguna (son valores escritos a mano).
- **Procesamiento:** ninguno. Solo define:
  - Rutas: CSV procesado y modelo.
  - `VOCABULARY`: diccionario inglés → español de los 71 ingredientes.
  - `SYNONYMS`: variantes de los ingredientes en Food.com, por ejemplo `eggs` → `egg`, `scallions` → `green onion`.
  - `PANTRY`: lista de la despensa básica.
  - `MEAT_INGREDIENTS`: carnes y pescados, usados por el perfil Vegetariano.
  - `PROFILES`: los nombres de los 6 perfiles.
  - Umbrales: confianza 0.15, etiqueta de perfil ≥ 0.7, pesos 0.7/0.3.
  - Límites: 10 MB, N entre 1 y 10 (5 por defecto), 2 faltantes como máximo.
  - Filtros del dataset: 2–12 ingredientes, 1–180 minutos, 1–3000 kcal.
- **Salidas:** constantes que importan los demás módulos.
- **Requisitos relacionados:** RNF-04, RN-02, RN-03, RN-04, RN-08.
- **Responsable sugerido:** Juan.

### Módulo 2 — Validación (`foodcheck/validation.py`)

- **Responsabilidad:** rechazar entradas inválidas antes de procesarlas.
- **Entradas:** archivo subido (nombre, bytes, tamaño), N, perfil y lista de ingredientes.
- **Procesamiento:**
  - Revisa la extensión (jpg, jpeg o png) y el tamaño (10 MB o menos).
  - Abre la imagen con Pillow y la convierte a RGB. Si falla, la imagen está dañada.
  - Verifica que N esté entre 1 y 10, que el perfil exista y que haya al menos un ingrediente.
  - Cuando algo falla, lanza un error propio (`ValidationError`) con el mensaje en español de la tabla de errores de la especificación.
- **Salidas:** un `PIL.Image` listo para usar, o un `ValidationError` con su mensaje.
- **Requisitos relacionados:** RF-02, RN-07, sección 18 de la especificación.
- **Responsable sugerido:** Juan.

### Módulo 3 — Ingredientes (`foodcheck/ingredients.py`)

- **Responsabilidad:** convertir el texto libre de Food.com en ingredientes del vocabulario, y traducir entre inglés y español.
- **Entradas:** un texto de ingrediente (por ejemplo, `"2 large boneless skinless chicken breasts"`) o un nombre canónico.
- **Procesamiento de la normalización** (el orden importa):
  1. Pasar a minúsculas y quitar espacios sobrantes.
  2. Buscar coincidencias en **una sola lista de reglas**, que combina vocabulario, sinónimos y despensa, ordenada de **la frase más larga a la más corta**. Así, "ground beef" se reconoce antes que "beef", "sweet potato" antes que "potato", "bell pepper" antes que "pepper", "garlic powder" (despensa) antes que "garlic" y "peanut butter" antes que "butter".
  3. Según la regla que coincida, devolver el ingrediente canónico, la marca `PANTRY` (despensa) o `None` si no coincide ninguna.
- **Salidas:**
  - `normalize_ingredient(text) -> str | "PANTRY" | None`.
  - `to_spanish(name)` y `to_english(name)` para traducir.
- **Requisitos relacionados:** RF-04, RF-09, RF-10, RN-02, RN-03.
- **Responsable sugerido:** Andrés.

### Módulo 4 — Construcción del dataset (`scripts/build_dataset.py`)

- **Responsabilidad:** transformar, **una sola vez**, el CSV crudo de Kaggle en el CSV limpio que usa la app.
- **Entradas:** `data/raw/RAW_recipes.csv`.
- **Procesamiento:**
  1. Leer con pandas y revisar que existan las columnas esperadas (`name`, `id`, `minutes`, `tags`, `nutrition`, `steps`, `ingredients`). Si el formato no es el esperado, detenerse con un mensaje claro.
  2. Convertir las columnas que vienen como texto de lista (`"['a', 'b']"`) en listas reales de Python (con `ast.literal_eval`).
  3. Separar la columna `nutrition` en 7 columnas: calories, total_fat, sugar, sodium, protein, saturated_fat, carbohydrates.
  4. Normalizar cada ingrediente (módulo 3). Si **alguno** queda en `None`, la receta se descarta. Los de despensa se retiran de la lista.
  5. Aplicar los filtros de RN-04: 2–12 ingredientes, 1–180 minutos, 1–3000 kcal, datos completos y nombres sin duplicar.
  6. Calcular `is_vegetarian`: ningún ingrediente pertenece a `MEAT_INGREDIENTS`.
  7. Calcular los percentiles de cada nutriente con `rank(pct=True)` de pandas y, con ellos, los puntajes de perfil (módulo 5).
  8. Calcular las etiquetas de "tipo de perfil" (módulo 5).
  9. Guardar `data/processed/recipes_clean.csv`. Las listas se guardan como texto separado por `|`.
  10. Imprimir un resumen: recetas leídas, descartadas por cada motivo y conservadas. Esto es evidencia para CP-16.
- **Salidas:** `recipes_clean.csv` y el resumen en consola.
- **Requisitos relacionados:** RF-10, RN-03, RN-04, RN-06.
- **Responsable sugerido:** Andrés.

### Módulo 5 — Perfiles (`foodcheck/profiles.py`)

- **Responsabilidad:** calcular qué tan bien encaja cada receta en cada perfil y qué etiquetas recibe.
- **Entradas:** DataFrame de recetas con nutrientes y percentiles.
- **Procesamiento:**
  - **Puntajes de perfil** (de 0 a 1, según RN-06):
    - `score_healthy` = promedio de (1 − percentil) de grasa saturada, azúcar, sodio y calorías.
    - `score_high_protein` = percentil de proteína.
    - `score_low_calorie` = 1 − percentil de calorías.
    - `score_indulgent` = promedio de los percentiles de calorías, grasa y azúcar.
    - Balanceado y Vegetariano no tienen puntaje propio: Balanceado usa solo la similitud y Vegetariano es un filtro.
  - **Etiquetas:** un perfil se agrega como etiqueta si su puntaje es ≥ 0.7. Se agrega "Vegetariano" si `is_vegetarian` es verdadero. Si la receta no recibe ninguna etiqueta, se marca como "Balanceado".
- **Salidas:** columnas `score_*` y `profile_labels` agregadas al DataFrame, y la función `get_profile_score(df, profile)` que usa el recomendador.
- **Requisitos relacionados:** RF-05, RF-09, RN-05, RN-06.
- **Responsable sugerido:** David.

### Módulo 6 — Recomendación (`foodcheck/recommender.py`)

- **Responsabilidad:** con los ingredientes del usuario y el perfil, obtener los dos grupos de platos ordenados. Es **el núcleo de ML del equipo**.
- **Entradas:** DataFrame limpio, ingredientes confirmados (set en inglés), perfil y N.
- **Procesamiento:**
  1. **`load_recipes()`:** lee el CSV y convierte los textos separados por `|` de nuevo en listas.
  2. **`fit()`** (una vez): con `MultiLabelBinarizer(classes=VOCABULARY)` convierte cada receta en un vector de 71 posiciones con 0 y 1. El resultado es la matriz **R** (recetas × 71).
  3. **`recommend()`** (cada búsqueda):
     1. Convierte los ingredientes del usuario en un vector **u** del mismo tamaño.
     2. Calcula los **faltantes** de cada receta: cuenta los 1 de R donde u vale 0 (`R @ (1 − u)`). Es una operación de matrices que resuelve todas las recetas a la vez.
     3. Calcula la **similitud coseno** entre u y cada fila de R (`cosine_similarity`).
     4. Si el perfil es Vegetariano, descarta las recetas con `is_vegetarian = False`.
     5. Calcula `rank_score = 0.7 × similitud + 0.3 × puntaje del perfil`. En el perfil Balanceado, `rank_score` es solo la similitud.
     6. Arma el grupo **ready** (faltantes = 0), ordenado por `rank_score` descendente, y toma los N primeros.
     7. Arma el grupo **almost** (faltantes 1 o 2), ordenado por faltantes ascendente y luego por `rank_score` descendente, y toma los N primeros.
     8. Para cada receta del grupo almost, obtiene **qué** ingredientes faltan.
- **Salidas:** `RecommendationResult` con dos listas de `Recommendation` (receta, faltantes y grupo). El `rank_score` es interno y no se muestra (RN-09).
- **Requisitos relacionados:** RF-07, RF-08, RN-01, RN-05, RN-09.
- **Responsable sugerido:** David.

### Módulo 7 — Preparación del modelo (`scripts/prepare_model.py`)

- **Responsabilidad:** dejar YOLO-World listo con nuestro vocabulario, **una sola vez y con internet**.
- **Entradas:** la lista en inglés de `VOCABULARY` (config).
- **Procesamiento:**
  1. Descargar o cargar `yolov8l-worldv2.pt`.
  2. Llamar a `set_classes(vocabulario)`. Internamente, CLIP convierte cada palabra en un vector (*embedding*) que el detector compara contra la imagen.
  3. Guardar el resultado como `models/foodcheck_world.pt`.
- **Salidas:** `models/foodcheck_world.pt`, un modelo que ya "sabe" buscar nuestros 71 ingredientes sin volver a usar CLIP ni internet.
- **Requisitos relacionados:** RF-03, RNF-01, RNF-02.
- **Responsable sugerido:** Juan.

### Módulo 8 — Detección (`foodcheck/detector.py`)

- **Responsabilidad:** detectar ingredientes en una imagen y dibujar los recuadros.
- **Entradas:** `PIL.Image` validada.
- **Procesamiento:**
  1. **`IngredientDetector.__init__`:** carga `foodcheck_world.pt` en CPU.
  2. **`detect(image)`:** ejecuta `predict` con `conf = 0.15`. Por cada recuadro obtiene la clase, la confianza y las coordenadas, y crea un `Detection`.
  3. **`unique_ingredients(detections)`:** devuelve los ingredientes sin repetir. Si hay 3 tomates, devuelve "tomato" una vez.
  4. **`draw_boxes(image, detections)`:** dibuja con Pillow un rectángulo y la etiqueta en español sobre cada detección.
- **Salidas:** una lista de `Detection`, la lista de ingredientes únicos y la imagen con recuadros.
- **Requisitos relacionados:** RF-03, RN-08, CA-02.
- **Responsable sugerido:** Juan.

### Módulo 9 — Interfaz (`app.py`, `foodcheck/ui_components.py`, `.streamlit/config.toml`)

- **Responsabilidad:** mostrar el flujo y conectar los módulos. **No calcula nada.**
- **Entradas:** acciones del usuario.
- **Procesamiento:**
  - **Recursos cargados una vez:**
    - `@st.cache_resource` carga `IngredientDetector` y `RecipeRecommender`, que se crean una sola vez.
    - `@st.cache_data` carga el DataFrame.
  - **Estado de la sesión (`st.session_state`):** guarda el identificador del archivo, las detecciones, la imagen con recuadros y los resultados.
    - Streamlit **vuelve a ejecutar todo el script con cada clic**. Por eso la detección solo se ejecuta cuando el archivo cambia, y no en cada interacción.
  - **Errores:** cada llamada a la lógica va dentro de `try/except`. Un `ValidationError` se muestra con `st.error(mensaje)`; un error inesperado muestra un mensaje genérico y se imprime en la consola.
  - **`ui_components.py`:** contiene solo funciones de dibujo (`render_sidebar`, `render_recipe_card`, `render_results`).
- **Salidas:** la página web.
- **Requisitos relacionados:** RF-01, RF-04, RF-05, RF-06, RF-09, RF-11, RNF-03.
- **Responsable sugerido:** Juan (integración); el CSS de las tarjetas, David.

## 7. Flujo técnico

```text
[Offline, una vez]  RAW_recipes.csv ─► build_dataset.py ─► recipes_clean.csv
                    vocabulario     ─► prepare_model.py ─► foodcheck_world.pt

[Cada uso]
 1. Recepción ─► st.file_uploader recibe el archivo (Streamlit limita a 20 MB)
 2. Validación ─► validation.validate_image() ─► PIL.Image  |  ValidationError ─► st.error
 3. Procesamiento (visión) ─► detector.detect() ─► [Detection...]
                           ─► detector.draw_boxes() ─► imagen con recuadros
                           ─► detector.unique_ingredients() ─► ["tomato", "egg", ...]
 4. Corrección ─► st.multiselect (vocabulario en español, detectados preseleccionados)
              ─► ingredients.to_english() ─► set confirmado
              ─► validation.validate_ingredients() / validate_top_n() / validate_profile()
 5. Integración (recomendación) ─► recommender.recommend(set, perfil, N)
              ─► faltantes (R @ (1−u)) + similitud coseno + puntaje de perfil
              ─► RecommendationResult(ready=[...], almost=[...])
 6. Presentación ─► ui_components.render_results() ─► 2 secciones de tarjetas
 (No hay almacenamiento: la foto y los resultados viven solo en memoria.)
```

Si el usuario cambia el perfil o N, se repite **solo el paso 5**, sin volver a detectar.

## 8. Diseño de datos

| Dato | Tipo | Origen | Destino |
|---|---|---|---|
| Archivo subido | `UploadedFile` (bytes, nombre, tamaño) | Usuario (`st.file_uploader`) | `validation.validate_image` |
| Imagen | `PIL.Image` (RGB) | `validate_image` | `detector.detect`, `draw_boxes` |
| `Detection` | dataclass: `ingredient: str`, `label_es: str`, `confidence: float`, `box: tuple[int,int,int,int]` | `detector.detect` | `draw_boxes`, `unique_ingredients` |
| Imagen con recuadros | `PIL.Image` | `draw_boxes` | `st.image` |
| Ingredientes confirmados | `set[str]` (inglés) | `st.multiselect` + `to_english` | `recommender.recommend` |
| Perfil | `str` (uno de `PROFILES`) | `st.selectbox` | `recommend` |
| N | `int` (1–10) | `st.slider` | `recommend` |
| Recetas crudas | `DataFrame` | `RAW_recipes.csv` | `build_dataset.py` |
| Recetas limpias | `DataFrame`: `id`, `name`, `minutes`, `ingredients`, `steps`, 7 nutrientes, `is_vegetarian`, `score_healthy`, `score_high_protein`, `score_low_calorie`, `score_indulgent`, `profile_labels` | `recipes_clean.csv` | `RecipeRecommender` |
| Matriz R | `numpy.ndarray` (recetas × 71, 0/1) | `MultiLabelBinarizer` | `recommend` |
| `Recommendation` | dataclass: `recipe: dict`, `missing: list[str]`, `group: "ready" \| "almost"`, `rank_score: float` | `recommend` | `render_recipe_card` |
| `RecommendationResult` | dataclass: `ready: list[Recommendation]`, `almost: list[Recommendation]` | `recommend` | `render_results` |

- **Persistencia:** solo archivos generados offline:
  - `recipes_clean.csv`, con listas guardadas como texto separado por `|`.
  - `foodcheck_world.pt`.
  - No hay base de datos.
  - Los datos del usuario viven en `st.session_state` (memoria) y desaparecen al cerrar o recargar la página.
- **Validaciones:**
  - **Imagen:** extensión jpg/jpeg/png, 10 MB o menos y que se pueda abrir con Pillow.
  - **Entradas:** N entre 1 y 10, perfil dentro de `PROFILES` y al menos 1 ingrediente.
  - **Dataset (en `build_dataset.py`):** que existan las columnas esperadas, que `nutrition` tenga 7 valores y que se cumplan los filtros de RN-04.

## 9. Diseño de interfaz

- **Tipo:** web local con Streamlit, de una sola página.
- **Pantallas** (secciones de la misma página, que aparecen a medida que avanza el flujo):
  1. **Barra lateral:**
     - Título "🥗 FoodCheck".
     - Selector de perfil.
     - Deslizador de platos por grupo.
     - Aviso de despensa básica.
     - Aviso nutricional.
  2. **Subir foto:**
     - Control de carga de archivo.
     - Vista previa de la imagen.
  3. **Ingredientes:**
     - Imagen con recuadros (junto a la foto original, en dos columnas).
     - Selector múltiple de ingredientes.
     - Botón "Buscar platos".
  4. **Resultados:**
     - Sección "✅ Puedes prepararlos ya".
     - Sección "🛒 Te faltan 1 o 2 ingredientes".
     - Cada sección muestra tarjetas en cuadrícula con el texto "Se encontraron X platos".
- **Controles principales:**
  - `st.file_uploader`
  - `st.selectbox` (perfil)
  - `st.slider` (N)
  - `st.multiselect` (ingredientes)
  - `st.button` ("Buscar platos")
  - `st.expander` ("Ver pasos")
- **Tarjeta de plato:**
  - Nombre.
  - Etiquetas de perfil, en forma de "píldoras" de color.
  - Ingredientes: los que tienes en verde y los faltantes en naranja con el texto "Falta: …".
  - Tabla pequeña de 7 nutrientes, con calorías en kcal y el resto en % del valor diario.
  - Tiempo, con el formato "⏱ 25 min".
  - Pasos numerados dentro de un desplegable.
- **Tema (`.streamlit/config.toml`):**
  - `primaryColor = #2E7D32`
  - `backgroundColor = #FFFBF2`
  - `secondaryBackgroundColor = #EAF4E4`
  - `textColor = #1F2A1F`
  - `server.maxUploadSize = 20`
  - Para las tarjetas y las píldoras se usa un bloque de CSS que se inyecta con `st.markdown`.
- **Interacciones:**
  - Subir la foto dispara la validación y la detección (una vez por archivo).
  - Editar ingredientes y presionar "Buscar platos" muestra los resultados.
  - Cambiar el perfil o N recalcula los resultados sin volver a detectar.
  - Subir otra foto limpia el estado anterior.

## 10. Fases de implementación

> La entrega es el **2026-12-10**. Las horas son estimadas. Las fases 2A, 2B y 2C se pueden hacer **en paralelo** porque tocan archivos distintos.

### Fase 1 — Preparación (≈ 1.5 h · todo el equipo)

- **Objetivo:** que el proyecto corra en el computador de cada integrante y que los riesgos de instalación se resuelvan desde el inicio.
- **Actividades:**
  1. Crear la estructura de carpetas, `.gitignore` y ejecutar `git init`.
  2. Crear el entorno virtual e instalar las dependencias. **Verificar que torch y ultralytics importan en Python 3.14**; si fallan, pasar a 3.12.
  3. Escribir `config.py`: vocabulario, sinónimos, despensa, carnes, perfiles y umbrales.
  4. Descargar `RAW_recipes.csv` de Kaggle a `data/raw/` y **revisar sus columnas reales**, en especial `nutrition`.
  5. Ejecutar `prepare_model.py` para generar `foodcheck_world.pt`.
  6. Fijar las versiones en `requirements.txt`.
- **Entregable:** entorno funcionando, `config.py`, dataset crudo descargado y modelo preparado.

### Fase 2 — Núcleo funcional (≈ 3 h · en paralelo)

- **Objetivo:** que la lógica funcione y esté probada **sin interfaz**.
- **Actividades:**
  - **2A · Andrés — Datos:**
    - `ingredients.py` + `test_ingredients.py`.
    - `build_dataset.py`.
    - Generar `recipes_clean.csv` y revisar el resumen (si quedan muy pocas recetas, ajustar los sinónimos).
  - **2B · David — Recomendación:**
    - `profiles.py` + `test_profiles.py`.
    - `recommender.py` + `test_recommender.py`, usando el mini-dataset de `conftest.py`.
  - **2C · Juan — Visión y validación:**
    - `validation.py` + `test_validation.py`.
    - `detector.py`.
    - Tomar 5–10 fotos propias para `samples/` y ajustar el umbral de confianza.
- **Entregable:** `pytest` pasa al 100 %, existe `recipes_clean.csv` y el detector funciona sobre las fotos de `samples/`.

### Fase 3 — Interfaz e integración (≈ 2 h · Juan lidera, David apoya con el CSS)

- **Objetivo:** unir todo en la aplicación Streamlit.
- **Actividades:**
  1. `config.toml` (tema).
  2. `ui_components.py`: barra lateral, tarjetas y resultados.
  3. `app.py`: flujo completo con `session_state`, caché y manejo de errores.
  4. Probar el flujo con las fotos de `samples/`.
- **Entregable:** la app funciona de punta a punta con `streamlit run app.py`.

### Fase 4 — Validación y entrega (≈ 1.5 h · todo el equipo)

- **Objetivo:** demostrar con evidencia que se cumple la especificación, y preparar la sustentación.
- **Actividades:**
  1. Ejecutar los casos de prueba manuales y guardar capturas en `docs/evidencias/`.
  2. Probar sin internet (CP-17) y medir los tiempos (CP-18).
  3. Escribir `README.md`: instalación, preparación offline, uso, créditos (Food.com y Ultralytics AGPL-3.0) y limitaciones.
  4. Subir el proyecto a GitHub.
  5. Ensayar la explicación del pipeline.
- **Entregable:** repositorio en GitHub, evidencias, README y la definición de terminado verificada.

## 11. Estrategia de pruebas

- **Unitarias** (pytest, rápidas, sin modelo ni dataset real):
  - **`validation`:**
    - Acepta JPG y PNG válidos.
    - Rechaza `.gif`, archivos de más de 10 MB y bytes corruptos.
    - Rechaza N = 0, N = 11, un perfil inexistente y una lista vacía.
  - **`ingredients`:**
    - `"2 large eggs"` → `egg`.
    - `"ground beef"` → `ground beef` (y no `beef`).
    - `"bell pepper"` → `bell pepper` (y no despensa).
    - `"salt"` → `PANTRY`.
    - `"saffron threads"` → `None`.
    - Traducción de ida y vuelta EN↔ES.
  - **`profiles`:**
    - La receta con más proteína recibe la etiqueta "Alto en proteína".
    - Una receta con carne no queda como vegetariana.
    - Una receta sin puntajes altos queda como "Balanceado".
  - **`recommender`** (con el mini-dataset de `conftest.py`): CP-09 a CP-14:
    - Grupo ready correcto.
    - Faltantes correctos.
    - 3 faltantes queda excluido.
    - La despensa no cuenta como faltante.
    - El límite N se respeta.
    - El perfil Vegetariano filtra.
- **Integración:**
  - `test_detector.py`: carga el modelo real y detecta sobre una foto de `samples/`. Verifica que devuelve una lista de `Detection` con tipos correctos y confianza ≥ umbral. Se marca como lenta (`@pytest.mark.slow`).
  - `build_dataset.py` → `load_recipes()` → `recommend()`: con el CSV real, una búsqueda de `{egg, tomato, onion}` devuelve resultados sin errores.
- **Funcionales (manuales, en la app):**
  - CP-01 a CP-08.
  - CP-16 a CP-19.
  - Flujo completo con 3 fotos distintas y con cada perfil.
- **Errores:** archivo inválido, foto sin alimentos, búsqueda sin ingredientes, CSV procesado ausente, modelo ausente y modo sin internet. En ningún caso debe aparecer un *traceback* en la interfaz.

| Requisito | Prueba | Evidencia |
|---|---|---|
| RF-01, RF-02 | CP-01 a CP-04 (`test_validation.py` + manual) | Salida de `pytest` y capturas en `docs/evidencias/` |
| RF-03 | CP-05, CP-06 (`test_detector.py` + manual) | Captura de la imagen con recuadros |
| RF-04 | CP-07 (manual) | Captura de la lista corregida |
| RF-05, RF-06 | CP-13, CP-14 (`test_recommender.py`) | Salida de `pytest` |
| RF-07, RF-08 | CP-09 a CP-12 (`test_recommender.py`) | Salida de `pytest` |
| RF-09 | Revisión de tarjetas en la app (CA-09) | Captura de una tarjeta de cada grupo |
| RF-10 | CP-16 (ejecutar `build_dataset.py`) | Resumen de consola guardado en `docs/evidencias/` |
| RF-11 | CA-11 (manual) | Captura de la barra lateral |
| RNF-01 | CP-18 (medir el tiempo de detección) | Tabla de tiempos |
| RNF-02 | CP-17 (sin Wi-Fi) | Captura del flujo funcionando sin conexión |
| Manejo de errores | CP-19 y entradas inválidas | Capturas de los mensajes |

## 12. Seguridad y errores

- **Riesgos:**
  - Subida de archivos maliciosos o muy pesados.
  - Fuga de fotos del usuario.
  - Subir credenciales de Kaggle al repositorio.
  - Mostrar *tracebacks* con rutas internas.
- **Validaciones:**
  - **Doble límite de tamaño:** `server.maxUploadSize = 20` en Streamlit y la validación propia de 10 MB.
  - **Extensión:** solo jpg, jpeg o png.
  - **Apertura real con Pillow:** se rechaza lo que no sea una imagen, aunque tenga la extensión correcta.
  - **Entradas acotadas:** N y el perfil se eligen con controles de valores cerrados y además se validan en la lógica.
- **Respuesta ante fallos:**
  - **Errores esperados:** son un `ValidationError` y muestran su mensaje en español (`st.error`).
  - **Errores inesperados:** muestran un mensaje genérico; el detalle va solo a la consola.
  - **Si falta el CSV o el modelo:** la app muestra la instrucción para generarlo y no se cae. Si falta el modelo, se puede seguir con el ingreso manual de ingredientes.
  - **Privacidad:** las fotos nunca se escriben en disco y `kaggle.json`, `data/raw/` y `models/*.pt` van en `.gitignore`.

## 13. Riesgos técnicos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| torch o ultralytics no instalan o no funcionan en Python 3.14 | Alto | Se verifica en la primera hora de la Fase 1. Si falla, se crea el entorno virtual con Python 3.12. |
| La descarga de CLIP o de los pesos falla (requiere internet y, posiblemente, Git) | Alto | Se hace en la Fase 1 con `prepare_model.py`. Git ya está instalado. El modelo resultante se comparte entre integrantes por USB o Drive, sin subirlo a Git. |
| YOLO-World detecta mal los alimentos (falsos positivos o negativos) | Medio | Corrección manual (*human-in-the-loop*), ajuste del umbral con `samples/` y fotos de demostración con buena luz y alimentos enteros y separados. |
| El formato real de `nutrition` o de otras columnas difiere de lo supuesto | Medio | Se revisa en la Fase 1. `build_dataset.py` valida las columnas y se detiene con un mensaje claro. Si cambia algo, se actualiza la especificación. |
| Quedan muy pocas recetas tras el filtro (vocabulario estricto) | Medio | El resumen del script muestra cuántas quedan y por qué se descartaron. Si son menos de ~1 000, se amplían `SYNONYMS` o la despensa (cambio registrado según la sección 9 de la constitución). |
| El grupo "preparables ya" sale vacío con frecuencia | Medio | Es el comportamiento esperado con pocos ingredientes. El grupo de adicionales lo compensa y para la demo se eligen fotos con 4 a 6 ingredientes. |
| Detección lenta en CPU integrada (más de 15 s) | Medio | Imagen a 640 px (por defecto) y caché del modelo. El modelo `l` tarda alrededor de 1 s por foto. Si aún es lento, se usa `imgsz` 480. |
| Streamlit vuelve a ejecutar la detección en cada clic | Medio | La detección se guarda en `session_state` según el identificador del archivo. |
| Poco tiempo (entrega al día siguiente) | Alto | Trabajo en paralelo por módulos (Fase 2) y orden de prioridad: núcleo → interfaz → estilo. El CSS decorativo es lo último. |
| Trabajo en paralelo sin repositorio compartido | Medio | Recomendación: crear desde ya el repositorio **privado** en GitHub y hacerlo público al final. Si no, se integra por carpetas compartidas, con cada uno en sus propios archivos. |

## 14. Control de versiones

- **Repositorio:** GitHub, `FoodCheck` (la URL se define al crearlo). Repositorio Git local desde la Fase 1.
- **Rama principal:** `main`.
- **Estrategia de integración:** cada integrante trabaja en una rama `feature/<modulo>` (`feature/datos`, `feature/recomendador`, `feature/vision-ui`). Al terminar cada fase, se integra a `main` después de que `pytest` pase. Como cada uno toca archivos distintos, los conflictos deberían ser mínimos; `config.py` lo edita solo Juan, a pedido de los demás.
- **Reglas para commits y revisiones:**
  - Formato *Conventional Commits* en español, por ejemplo `feat: agrega normalización de ingredientes`.
  - Commits pequeños, uno por tarea de `TASKS.md`.
  - Juan aprueba las integraciones a `main`.
  - Nunca se suben `data/raw/`, `models/*.pt`, `venv/` ni `kaggle.json`.

## 15. Criterios para iniciar la implementación

- [x] Constitución aprobada.
- [x] Especificación revisada.
- [x] Preguntas críticas de clarificación resueltas.
- [x] Arquitectura y dependencias aprobadas.
- [x] Responsabilidades de módulos definidas.
- [x] Estrategia de pruebas definida.

## 16. Decisiones técnicas

| Fecha | Decisión | Justificación | Responsable |
|---|---|---|---|
| 2026-12-09 | Arquitectura en 3 capas + preparación offline | Es sencilla para principiantes, separa la interfaz de la lógica y permite trabajar sin internet | Equipo |
| 2026-12-09 | Agregar `scripts/prepare_model.py` y guardar `foodcheck_world.pt` | Evita usar CLIP e internet en cada ejecución (RNF-01, RNF-02) | Juan Esteban Serna Grajales |
| 2026-12-09 | Eliminar `repository.py`; `load_recipes()` vive en `recommender.py` | Una sola función no justifica un módulo ni una clase | Equipo |
| 2026-12-09 | Solo 2 clases (`IngredientDetector`, `RecipeRecommender`); el resto son funciones | Solo esos dos componentes guardan algo pesado en memoria | Equipo |
| 2026-12-09 | Dibujar recuadros con Pillow y no con la función de ultralytics | Las etiquetas quedan en español y con los colores del tema | Juan Esteban Serna Grajales |
| 2026-12-09 | Normalizar ingredientes con reglas ordenadas de la frase más larga a la más corta | Evita errores como "ground beef" → "beef" o "bell pepper" → despensa | Andrés Esteban Mesa |
| 2026-12-09 | Calcular faltantes con `R @ (1 − u)` y ordenar con similitud coseno | Es vectorizado (rápido), explicable y usa scikit-learn/numpy, que el equipo domina | David Muñoz García |
| 2026-12-09 | Guardar listas en el CSV como texto separado por `\|` | Evita dependencias extra (por ejemplo, pyarrow para parquet) | Andrés Esteban Mesa |
| 2026-12-09 | Mini-dataset ficticio solo en `tests/conftest.py` | Las pruebas son rápidas y reproducibles. No se usa en la app, así que no viola la regla de no inventar recetas | David Muñoz García |
| 2026-12-09 | Revisar una lista de exclusiones (`EXCLUDED_TERMS`) antes de las reglas de normalización | Evita falsos positivos como "chicken broth" → pollo o "strawberry ice cream" → fresa, que el orden por longitud no resuelve | Equipo |
| 2026-12-09 | Usar `yolov8l-worldv2` en lugar de `yolov8s-worldv2` | El pequeño confundía muchos alimentos con manzana: 9 de 29 aciertos frente a 20 del grande (T-32) | Los tres integrantes |
| 2026-12-09 | Subir `server.maxUploadSize` de 10 a 20 MB (el máximo permitido sigue siendo 10 MB) | Con 10, Streamlit rechazaba antes y mostraba su error en inglés; así lo muestra la app en español (CP-03) | Juan Esteban Serna Grajales |

---

## 17. Resultado esperado

**Al finalizar**, la carpeta `FoodCheck/` contiene:

- Los cuatro documentos SDD.
- El paquete `foodcheck/` con 7 módulos.
- 2 scripts de preparación.
- Las pruebas de pytest.
- Las fotos de prueba.
- Las evidencias.
- El README.

**Técnicamente:**

1. Un integrante ejecuta **una vez** `python scripts/build_dataset.py` y `python scripts/prepare_model.py`, y obtiene `recipes_clean.csv` (miles de recetas normalizadas, con nutrientes y puntajes) y `foodcheck_world.pt` (YOLO-World con los 71 ingredientes).
2. `pytest` pasa todas las pruebas unitarias en pocos segundos.
3. `streamlit run app.py` abre la app con el tema verde y crema:
   - El modelo y las recetas se cargan una vez.
   - Al subir una foto, la detección tarda 15 s o menos en CPU y muestra recuadros con nombres en español.
   - El usuario corrige la lista y obtiene dos grupos de hasta N platos, ordenados por similitud y perfil.
   - Cada plato muestra nombre, etiquetas, ingredientes (con los faltantes marcados), 7 nutrientes, tiempo y pasos.
4. Todo funciona **sin internet**, sin guardar fotos y sin mostrar *tracebacks* al usuario.
