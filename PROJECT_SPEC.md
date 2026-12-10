# PROJECT_SPEC.md — FoodCheck

> **Etapa SDD:** 2. Especificación  
> **Propósito:** definir qué construir, para quién, con qué requisitos y cómo comprobarlo.

| Campo | Valor |
|---|---|
| Proyecto | FoodCheck |
| Versión | 1.3 |
| Responsable | Juan Esteban Serna Grajales (líder) · Andrés Esteban Mesa · David Muñoz García |
| Fecha | 2026-12-09 |
| Estado | Aprobado |

## 1. Descripción general

FoodCheck es una **aplicación web local** (Streamlit) en la que una persona sube una foto de los alimentos que tiene disponibles. El sistema:

1. **Reconoce los ingredientes** de la foto con un modelo de visión preentrenado (YOLO-World).
2. Deja que el usuario **confirme o corrija** la lista de ingredientes.
3. **Recomienda platos** a partir de un dataset real de recetas (Food.com), según un **perfil nutricional** elegido por el usuario.

Las recomendaciones se separan en dos grupos:

- **Platos que puedes preparar ya:** recetas para las que no falta ningún ingrediente.
- **Platos adicionales:** recetas para las que faltan **como máximo 2** ingredientes, que se muestran claramente.

**Problema que resuelve:** muchas personas tienen alimentos en casa y no saben qué cocinar con ellos. Eso lleva a desperdiciar comida o a recurrir a opciones poco saludables.

**Para quién:** cualquier persona que quiera comer mejor aprovechando lo que ya tiene.

**Cómo funciona por dentro (pipeline de ML):**

```text
Foto ─► [Etapa 1: Visión — YOLO-World] ─► ingredientes detectados ─► corrección del usuario
     ─► [Etapa 2: Recomendación — scikit-learn] ─► platos completos + platos con 1–2 faltantes
```

## 2. Objetivos

### Objetivo general

Desarrollar una aplicación web local que, a partir de una fotografía de alimentos, identifique los ingredientes disponibles y recomiende platos preparables, ajustados al perfil nutricional que elija el usuario.

### Objetivos específicos

1. Detectar automáticamente varios ingredientes en una sola fotografía con el modelo preentrenado YOLO-World, sin entrenar modelos propios.
2. Construir, a partir del dataset público Food.com, un catálogo procesado de recetas con ingredientes normalizados y valores nutricionales.
3. Implementar un motor de recomendación basado en contenido (scikit-learn) que clasifique las recetas en "preparables ya" y "faltan 1–2 ingredientes".
4. Ordenar las recomendaciones según seis perfiles nutricionales (Balanceado, Saludable, Alto en proteína, Bajo en calorías, Vegetariano, Antojo/Indulgente).
5. Presentar los resultados en una interfaz en español, clara y con un tema visual propio.

## 3. Usuarios y necesidades

- **Usuarios:** cualquier persona que quiera comer mejor con lo que tiene en casa. No necesita conocimientos técnicos.
- **Problema:** no saber qué cocinar con los ingredientes disponibles, ni qué opción se ajusta a su objetivo de alimentación.
- **Beneficio esperado:** con una foto y unos pocos clics obtiene ideas de platos que puede hacer de inmediato, otras opciones si consigue 1 o 2 ingredientes, y una idea aproximada de sus nutrientes.

## 4. Alcance

### Incluye

- Subir una fotografía (JPG, JPEG o PNG) desde el computador.
- Detectar ingredientes con YOLO-World y mostrar la imagen con recuadros sobre lo detectado.
- Confirmar, quitar o agregar ingredientes manualmente.
- Elegir uno de los seis perfiles nutricionales.
- Elegir cuántos platos mostrar por grupo (1 a 10; 5 por defecto).
- Mostrar dos grupos de resultados: "Puedes prepararlos ya" y "Te faltan 1 o 2 ingredientes".
- Mostrar para cada plato: nombre, tipo de perfil, ingredientes (indicando los faltantes cuando aplique), nutrientes aproximados, tiempo de preparación y pasos.
- Un script, que se ejecuta una sola vez, para limpiar y procesar el dataset de Food.com.
- Un tema visual personalizado (colores y tipografía) de Streamlit.

### No incluye

- Tomar fotos con la cámara web (solo se suben archivos).
- Entrenar o ajustar (*fine-tuning*) modelos de visión.
- Traducir nombres o pasos de recetas: estos se muestran en inglés, como vienen en el dataset.
- Mostrar porcentajes de coincidencia.
- Cuentas de usuario, historial, favoritos o recetas guardadas.
- Estimar cantidades o porciones a partir de la foto (por ejemplo, "hay 300 g de arroz").
- Planes de alimentación, conteo diario de calorías o consejo médico/nutricional.
- Publicación en internet (la app se ejecuta solo en local).

## 5. Requisitos funcionales

### RF-01 — Cargar imagen

- **Descripción:** el usuario selecciona una fotografía desde su computador mediante un control de carga de archivos.
- **Entrada:** archivo de imagen.
- **Salida:** la imagen se muestra en pantalla como vista previa.

### RF-02 — Validar imagen

- **Descripción:** el sistema verifica que el archivo sea JPG, JPEG o PNG, que pese como máximo 10 MB y que se pueda abrir (no esté dañado).
- **Entrada:** archivo cargado en RF-01.
- **Salida:** si la imagen es válida, continúa a la detección. Si no lo es, muestra un mensaje de error en español y no continúa.

### RF-03 — Detectar ingredientes

- **Descripción:** el sistema ejecuta YOLO-World sobre la imagen, buscando únicamente los ingredientes del vocabulario definido (Anexo A). Descarta las detecciones con confianza menor al umbral configurado y elimina los duplicados: si hay tres tomates, el ingrediente "tomate" aparece una sola vez.
- **Entrada:** imagen válida.
- **Salida:** la imagen con recuadros y nombres en español sobre cada detección, y la lista de ingredientes detectados (sin repetir).

### RF-04 — Confirmar y corregir ingredientes

- **Descripción:** el sistema muestra un selector múltiple que contiene todo el vocabulario de ingredientes (en español). Los detectados en RF-03 aparecen preseleccionados. El usuario puede quitar los que estén mal y agregar los que el modelo no vio.
- **Entrada:** lista detectada + cambios del usuario.
- **Salida:** lista final de ingredientes confirmados.

### RF-05 — Seleccionar perfil nutricional

- **Descripción:** el usuario elige un perfil entre: Balanceado (por defecto), Saludable, Alto en proteína, Bajo en calorías, Vegetariano y Antojo/Indulgente.
- **Entrada:** selección del usuario.
- **Salida:** perfil activo, que se usa en la recomendación.

### RF-06 — Seleccionar número de platos

- **Descripción:** el usuario elige con un deslizador cuántos platos ver **por cada grupo** de resultados.
- **Entrada:** número entero entre 1 y 10 (5 por defecto).
- **Salida:** límite de resultados aplicado a cada grupo.

### RF-07 — Recomendar platos preparables ya

- **Descripción:** al presionar "Buscar platos", el sistema busca las recetas en las que **todos** los ingredientes (sin contar la despensa básica, RN-02) están entre los ingredientes confirmados. Las ordena según el perfil activo (RN-05) y muestra las N primeras.
- **Entrada:** ingredientes confirmados, perfil y N.
- **Salida:** grupo "✅ Puedes prepararlos ya" con hasta N platos.

### RF-08 — Recomendar platos con 1 o 2 ingredientes faltantes

- **Descripción:** el sistema busca las recetas a las que les faltan **1 o 2** ingredientes respecto a los confirmados. Las ordena primero por menor número de faltantes y luego según el perfil activo, y muestra las N primeras.
- **Entrada:** ingredientes confirmados, perfil y N.
- **Salida:** grupo "🛒 Te faltan 1 o 2 ingredientes" con hasta N platos, indicando qué falta en cada uno.

### RF-09 — Mostrar detalle de cada plato

- **Descripción:** cada plato se presenta como una tarjeta con:
  - **Nombre** (en inglés, como viene en el dataset).
  - **Tipo de perfil:** etiquetas del plato según sus nutrientes (RN-06), por ejemplo "Saludable" o "Alto en proteína".
  - **Ingredientes** (en español). En el grupo de platos adicionales, los faltantes aparecen resaltados.
  - **Nutrientes aproximados por porción:** calorías (kcal), proteína, grasa total, grasa saturada, carbohidratos, azúcar y sodio.
  - **Tiempo de preparación** en minutos.
  - **Pasos de preparación** (en inglés) dentro de una sección desplegable.
- **Entrada:** recetas recomendadas.
- **Salida:** tarjetas visibles en la interfaz. **No** se muestra ningún porcentaje de coincidencia.

### RF-10 — Construir el dataset procesado

- **Descripción:** un script (`scripts/build_dataset.py`) lee el archivo crudo de Food.com, normaliza los ingredientes al vocabulario del Anexo A, aplica los filtros de RN-04, calcula los puntajes y las etiquetas de perfil, y guarda un archivo procesado.
- **Entrada:** `data/raw/RAW_recipes.csv` (descargado manualmente de Kaggle).
- **Salida:** `data/processed/recipes_clean.csv` y un resumen en consola (recetas leídas, descartadas y conservadas).

### RF-11 — Mostrar avisos informativos

- **Descripción:** la interfaz muestra siempre dos avisos: (a) qué ingredientes de la despensa básica se asumen disponibles, y (b) que los valores nutricionales son aproximados y no constituyen consejo médico.
- **Entrada:** ninguna.
- **Salida:** avisos visibles en la barra lateral.

## 6. Requisitos no funcionales

- **RNF-01 (Rendimiento):** en el computador del equipo (Windows 11, CPU Intel con gráfica integrada, sin GPU dedicada), una vez cargado el modelo:
  - La detección de una imagen tarda **15 s o menos**.
  - La recomendación tarda **2 s o menos**.
  - La primera carga del modelo puede tardar hasta 60 s. El modelo y el dataset se cargan **una sola vez** por sesión, usando el caché de Streamlit.
- **RNF-02 (Seguridad y privacidad):** ninguna imagen se escribe en disco ni se envía a internet. La aplicación funciona con la conexión a internet desactivada, una vez instalada.
- **RNF-03 (Usabilidad):** el flujo completo (subir foto → revisar ingredientes → buscar platos) se completa en **3 acciones** como máximo, sin contar ajustes opcionales. Todos los textos y mensajes de la interfaz están en español.
- **RNF-04 (Mantenibilidad):** los umbrales, rutas, el vocabulario, la despensa básica y los perfiles se definen en `config.py`. Las pruebas de pytest de la lógica (validación, perfiles, recomendación, normalización) pasan al 100 %. Las funciones públicas tienen docstring y type hints.
- **RNF-05 (Compatibilidad):** funciona en Windows 11 con Python 3.12–3.14 y en los navegadores Chrome o Edge actuales.

## 7. Tecnologías

| Tecnología | Función | Obligatoria |
|---|---|---|
| Python 3.12+ | Lenguaje del proyecto | Sí |
| Ultralytics (YOLO-World `yolov8l-worldv2`) | Detección de ingredientes en la imagen | Sí |
| PyTorch (CPU) | Ejecutar el modelo de visión | Sí |
| pandas | Limpieza y manejo del dataset de recetas | Sí |
| NumPy | Cálculos numéricos | Sí |
| scikit-learn | Vectorización de ingredientes (`MultiLabelBinarizer`) y similitud (`cosine_similarity`) | Sí |
| Pillow | Lectura y validación de imágenes | Sí |
| Streamlit | Interfaz web local con tema personalizado | Sí |
| pytest | Pruebas automáticas | Sí |
| Dataset Food.com Recipes (Kaggle) | Recetas, ingredientes, pasos y nutrientes | Sí |
| Git / GitHub | Control de versiones | Sí |

## 8. Arquitectura propuesta

- **Estilo arquitectónico:** arquitectura en **capas** con un **pipeline** de procesamiento:
  - **Presentación:** Streamlit.
  - **Lógica:** detector, recomendador y perfiles.
  - **Datos:** dataset procesado y configuración.
  - Además, un proceso **offline** (el script de construcción del dataset) separado de la aplicación.
- **Motivo:**
  - Permite probar cada etapa de forma independiente.
  - Cumple el principio de la constitución de que "la interfaz no contiene lógica de ML".
  - Facilita explicar el sistema paso a paso en la sustentación.
- **Componentes principales:**
  1. `IngredientDetector`: envuelve YOLO-World y devuelve las detecciones.
  2. `RecipeRepository`: carga el dataset procesado.
  3. `RecipeRecommender`: calcula los faltantes y la similitud, y arma los dos grupos.
  4. `profiles`: puntajes y etiquetas por perfil.
  5. `validation`: validaciones de la imagen y de las entradas.
  6. `app.py`: interfaz de Streamlit.
  7. `scripts/build_dataset.py`: limpieza offline del dataset.

> La arquitectura técnica detallada se desarrolla en `PLAN.md`.

## 9. Estructura inicial de carpetas

```text
FoodCheck/
├── CONSTITUTION.md
├── PROJECT_SPEC.md
├── PLAN.md
├── TASKS.md
├── README.md
├── requirements.txt
├── .gitignore
├── app.py                      # Punto de entrada: streamlit run app.py
├── .streamlit/
│   └── config.toml             # Tema visual (colores, fuente)
├── foodcheck/                  # Paquete con la lógica del sistema
│   ├── __init__.py
│   ├── config.py               # Rutas, umbrales, vocabulario, despensa, perfiles
│   ├── validation.py           # Validación de imagen y entradas
│   ├── detector.py             # IngredientDetector (YOLO-World)
│   ├── ingredients.py          # Normalización y traducción EN→ES de ingredientes
│   ├── repository.py           # RecipeRepository (carga del CSV procesado)
│   ├── profiles.py             # Puntajes y etiquetas de perfil nutricional
│   ├── recommender.py          # RecipeRecommender
│   └── ui_components.py        # Funciones de dibujo de tarjetas (solo presentación)
├── scripts/
│   └── build_dataset.py        # Limpieza offline del dataset (se ejecuta una vez)
├── data/
│   ├── raw/                    # RAW_recipes.csv de Kaggle (no se sube a Git)
│   └── processed/              # recipes_clean.csv
├── models/                     # Pesos de YOLO-World descargados (no se suben a Git)
├── samples/                    # Fotos de prueba del equipo
└── tests/
    ├── test_validation.py
    ├── test_ingredients.py
    ├── test_profiles.py
    └── test_recommender.py
```

## 10. Módulos

### Módulo 1 — Validación (`validation.py`)

- **Responsabilidad:** verificar que las entradas del usuario sean válidas antes de procesarlas.
- **Funciones:** `validate_image(file) -> Image`, `validate_top_n(n)`, `validate_profile(name)`, `validate_ingredients(list)`.
- **Requisitos relacionados:** RF-02, RF-05, RF-06, RN-07.

### Módulo 2 — Detección (`detector.py`)

- **Responsabilidad:** cargar YOLO-World con el vocabulario de ingredientes y detectar los ingredientes de una imagen.
- **Funciones:** `IngredientDetector.__init__(vocabulary, threshold)`, `detect(image) -> list[Detection]`, `draw_boxes(image, detections) -> Image`, `unique_ingredients(detections) -> list[str]`.
- **Requisitos relacionados:** RF-03.

### Módulo 3 — Ingredientes (`ingredients.py`)

- **Responsabilidad:** normalizar los textos de ingredientes de Food.com al vocabulario canónico, y traducir del inglés al español para la interfaz.
- **Funciones:** `normalize_ingredient(text) -> str | None`, `is_pantry(text) -> bool`, `to_spanish(name) -> str`, `to_english(name) -> str`.
- **Requisitos relacionados:** RF-04, RF-09, RF-10, RN-02, RN-03.

### Módulo 4 — Datos (`repository.py` + `scripts/build_dataset.py`)

- **Responsabilidad:** construir el dataset procesado (offline) y cargarlo en la aplicación.
- **Funciones:**
  - `build_dataset.py`: `load_raw()`, `parse_nutrition()`, `normalize_recipe_ingredients()`, `apply_filters()`, `compute_profile_scores()`, `save_processed()`.
  - `repository.py`: `RecipeRepository.load() -> DataFrame`.
- **Requisitos relacionados:** RF-10, RN-04.

### Módulo 5 — Perfiles (`profiles.py`)

- **Responsabilidad:** calcular, para cada receta, el puntaje de cada perfil y sus etiquetas de "tipo de perfil".
- **Funciones:** `profile_score(recipe, profile) -> float`, `profile_labels(recipe) -> list[str]`, `filter_by_profile(df, profile)`.
- **Requisitos relacionados:** RF-05, RF-09, RN-05, RN-06.

### Módulo 6 — Recomendación (`recommender.py`)

- **Responsabilidad:** a partir de los ingredientes confirmados y el perfil, obtener los dos grupos de platos ordenados.
- **Funciones:** `RecipeRecommender.fit(df)` (vectoriza las recetas con `MultiLabelBinarizer`) y `recommend(ingredients, profile, top_n) -> RecommendationResult`. También cálculo de faltantes y de similitud coseno.
- **Requisitos relacionados:** RF-07, RF-08, RN-01, RN-05.

### Módulo 7 — Interfaz (`app.py` + `ui_components.py` + `.streamlit/config.toml`)

- **Responsabilidad:** mostrar el flujo al usuario y llamar a los módulos anteriores. No contiene lógica de negocio.
- **Funciones:** `render_sidebar()`, `render_upload()`, `render_ingredient_editor()`, `render_recipe_card()`, `render_results()`.
- **Requisitos relacionados:** RF-01, RF-04, RF-05, RF-06, RF-09, RF-11.

## 11. Entidades y datos principales

| Entidad o dato | Atributo | Tipo | Propósito |
|---|---|---|---|
| Detection | `ingredient` | str | Nombre canónico en inglés (por ejemplo, `tomato`) |
| Detection | `label_es` | str | Nombre en español para mostrar (`tomate`) |
| Detection | `confidence` | float (0–1) | Qué tan seguro está el modelo de la detección |
| Detection | `x1`, `y1`, `x2`, `y2` | int | Coordenadas del recuadro en la imagen |
| Recipe | `id` | int | Identificador original de Food.com |
| Recipe | `name` | str | Nombre del plato (inglés) |
| Recipe | `minutes` | int | Tiempo de preparación |
| Recipe | `ingredients` | list[str] | Ingredientes normalizados al vocabulario (sin despensa) |
| Recipe | `steps` | list[str] | Pasos de preparación (inglés) |
| Recipe | `calories` | float | Calorías por porción (kcal) |
| Recipe | `protein`, `total_fat`, `saturated_fat`, `carbohydrates`, `sugar`, `sodium` | float | Nutrientes por porción, como % del valor diario (formato de Food.com, a validar al descargar) |
| Recipe | `is_vegetarian` | bool | Verdadero si no contiene carnes ni pescados del vocabulario |
| Recipe | `score_<perfil>` | float (0–1) | Puntaje precalculado para cada perfil |
| Recipe | `profile_labels` | list[str] | Etiquetas "tipo de perfil" del plato |
| UserRequest | `ingredients` | set[str] | Ingredientes confirmados por el usuario |
| UserRequest | `profile` | str | Perfil elegido |
| UserRequest | `top_n` | int (1–10) | Platos por grupo |
| Recommendation | `recipe` | Recipe | Receta recomendada |
| Recommendation | `missing` | list[str] | Ingredientes faltantes (0, 1 o 2) |
| Recommendation | `group` | str | `ready` (preparable ya) o `almost` (faltan 1–2) |
| Recommendation | `rank_score` | float | Puntaje interno de orden (no se muestra) |

## 12. Gestión de estado

- **Estados que cambian:**
  - Imagen cargada.
  - Detecciones.
  - Ingredientes confirmados.
  - Perfil elegido.
  - Número de platos.
  - Resultados de la recomendación.
- **Cómo se administrarán:**
  - Los estados de la sesión se guardan en `st.session_state` de Streamlit, que vive solo en la memoria del navegador abierto y se borra al cerrar o recargar.
  - El modelo YOLO-World y el dataset procesado se cargan una vez con `st.cache_resource` y `st.cache_data`.
  - Si se sube una nueva imagen, se limpian las detecciones y los resultados anteriores.
- **Persistencia:** no hay estado persistente entre sesiones (por privacidad, ver sección 15).

## 13. Interfaz de usuario

- **Tipo:** web local con Streamlit, de una sola página, en español.
- **Tema visual:** paleta "fresca" definida en `.streamlit/config.toml`:
  - Color principal verde (`#2E7D32`).
  - Fondo crema claro (`#FFFBF2`).
  - Fondo secundario verde muy claro (`#EAF4E4`).
  - Texto gris oscuro (`#1F2A1F`).
  - Acentos naranja (`#F57C00`) en las tarjetas mediante CSS.
- **Barra lateral:**
  - Logo o título "FoodCheck".
  - Selector de perfil.
  - Deslizador "Platos por grupo" (1–10, valor por defecto 5).
  - Aviso de la despensa básica asumida.
  - Aviso nutricional.
- **Vista 1 — Subir foto:**
  - Control de carga de archivo (JPG, JPEG, PNG, máximo 10 MB).
  - Vista previa de la imagen.
- **Vista 2 — Ingredientes:**
  - Imagen con recuadros de detección.
  - Selector múltiple con los ingredientes detectados preseleccionados, donde se puede quitar y agregar.
  - Botón "Buscar platos".
- **Vista 3 — Resultados:**
  - Sección "✅ Puedes prepararlos ya".
  - Sección "🛒 Te faltan 1 o 2 ingredientes".
  - Cada plato es una tarjeta con nombre, etiquetas de perfil, ingredientes (los faltantes en naranja), nutrientes, tiempo y un desplegable "Ver pasos".
- **Accesibilidad básica:**
  - Contraste de texto suficiente (texto oscuro sobre fondo claro).
  - Los faltantes se marcan con color **y** con texto ("Falta: …"), no solo con color.
  - Las etiquetas de los controles son descriptivas.
  - Los mensajes de error indican qué hacer.

## 14. Navegación y flujo

1. **Acción inicial:** el usuario abre la app, elige perfil y número de platos (opcional) y sube una foto.
2. **Validación:** el sistema valida la imagen (RF-02). Si no es válida, muestra un error y se queda en este paso.
3. **Detección:** YOLO-World detecta los ingredientes. Se muestran la imagen con recuadros y la lista preseleccionada.
4. **Corrección:** el usuario quita o agrega ingredientes y presiona "Buscar platos".
5. **Procesamiento:** el recomendador calcula los faltantes de cada receta, separa los grupos y ordena según el perfil.
6. **Presentación del resultado:** se muestran los dos grupos de tarjetas. El usuario puede cambiar el perfil o el número de platos y volver a buscar sin subir la foto de nuevo.

## 15. Persistencia de datos

- **Datos que deben guardarse:**
  - El dataset procesado de recetas (`data/processed/recipes_clean.csv`).
  - Los pesos del modelo YOLO-World (`models/`).
  - El dataset crudo de Kaggle (`data/raw/`, solo en local).
- **Ubicación:** archivos locales en la carpeta del proyecto. No se usa base de datos.
- **Duración:**
  - El dataset y el modelo se conservan de forma permanente en el equipo.
  - Las fotos, los ingredientes y los resultados del usuario existen **solo durante la sesión** y en memoria.
- **Protección:**
  - Las fotos del usuario nunca se escriben en disco.
  - `data/raw/`, `models/*.pt` y `kaggle.json` están en `.gitignore`.

## 16. Reglas de negocio

- **RN-01 (Grupos):** una receta va al grupo **"preparable ya"** si tiene 0 ingredientes faltantes. Va al grupo **"adicionales"** si tiene 1 o 2. Si tiene 3 o más, **no se muestra**.
- **RN-02 (Despensa básica):** se asume que el usuario siempre tiene sal, pimienta, agua, aceite, azúcar, vinagre y especias o hierbas secas comunes (comino, orégano, paprika, canela, laurel, tomillo, etc.). Estos ingredientes no cuentan como faltantes. La lista exacta vive en `config.py` y se muestra en la interfaz.
- **RN-03 (Vocabulario):** solo se reconocen y se recomiendan ingredientes del vocabulario canónico (Anexo A). Durante la limpieza, cada ingrediente de Food.com se normaliza a un término del vocabulario. Por ejemplo, "boneless skinless chicken breasts" se convierte en `chicken`.
- **RN-04 (Filtros del dataset):** se conservan solo las recetas que cumplen **todas** estas condiciones:
  - Todos sus ingredientes, excepto la despensa básica, se pueden normalizar al vocabulario.
  - Tienen entre 2 y 12 ingredientes no básicos.
  - Tienen nombre, pasos y datos nutricionales válidos.
  - Duran entre 1 y 180 minutos.
  - Tienen entre 1 y 3000 kcal por porción.
  - No son duplicados por nombre.
- **RN-05 (Orden según perfil):** dentro de cada grupo, las recetas se ordenan por un puntaje interno: `0.7 × similitud coseno (ingredientes del usuario vs. receta) + 0.3 × puntaje del perfil`. En el grupo de adicionales, primero va el criterio "menos faltantes". El perfil **Vegetariano** además **excluye** las recetas con carne o pescado. El perfil **Balanceado** usa solo la similitud.
- **RN-06 (Puntajes y etiquetas de perfil):** los puntajes se calculan con percentiles (0–1) dentro del dataset:
  - **Saludable:** promedio de (1 − percentil) de grasa saturada, azúcar, sodio y calorías.
  - **Alto en proteína:** percentil de proteína.
  - **Bajo en calorías:** 1 − percentil de calorías.
  - **Antojo/Indulgente:** promedio de los percentiles de calorías, grasa y azúcar.

  Un plato recibe una etiqueta de "tipo de perfil" cuando su puntaje es ≥ 0.7 (o cuando es vegetariano). Si no recibe ninguna etiqueta, se marca como "Balanceado". Los umbrales se configuran en `config.py`.
- **RN-07 (Entradas válidas):** no se ejecuta la recomendación sin al menos 1 ingrediente confirmado. N debe estar entre 1 y 10.
- **RN-08 (Umbral de detección):** se descartan las detecciones con confianza menor al umbral configurado (valor inicial 0.15, que se ajusta con las fotos de prueba del equipo).
- **RN-09 (Sin porcentajes):** la interfaz no muestra porcentajes de coincidencia ni el puntaje interno de orden.

## 17. Restricciones negativas

El sistema **NO** debe:

- Enviar imágenes ni datos a servicios externos, ni requerir internet durante su uso.
- Guardar las fotos o los ingredientes del usuario.
- Mostrar recetas con 3 o más ingredientes faltantes.
- Inventar recetas, ingredientes o valores nutricionales que no estén en el dataset.
- Presentar la información nutricional como consejo médico.
- Entrenar o reentrenar el modelo de visión.
- Mostrar porcentajes de coincidencia.
- Permitir tomar fotos con la cámara (fuera del alcance).

## 18. Manejo de errores

| Situación | Comportamiento esperado |
|---|---|
| Archivo con formato no permitido (por ejemplo, `.gif` o `.pdf`) | "Formato no válido. Sube una imagen JPG o PNG." |
| Archivo mayor a 10 MB | "La imagen supera los 10 MB. Usa una imagen más liviana." |
| Imagen dañada o ilegible | "No se pudo leer la imagen. Intenta con otro archivo." |
| El modelo no detecta ningún ingrediente | "No reconocimos ingredientes en la foto. Agrégalos manualmente en la lista." (El flujo continúa.) |
| El usuario presiona "Buscar platos" sin ingredientes | "Selecciona al menos un ingrediente para buscar platos." |
| No hay recetas preparables ya | El grupo muestra "No hay platos con exactamente estos ingredientes. Revisa las opciones adicionales." |
| No hay recetas en ninguno de los dos grupos | "No encontramos platos con estos ingredientes. Prueba agregando más ingredientes o cambiando el perfil." |
| Hay menos de N recetas en un grupo | Se muestran las disponibles, con el texto "Se encontraron X platos". |
| No existe `data/processed/recipes_clean.csv` | "Falta el dataset procesado. Ejecuta `python scripts/build_dataset.py`." La app no se cae. |
| No se pudo cargar o descargar el modelo YOLO-World | "No se pudo cargar el modelo de detección. Verifica la instalación." Se permite ingresar ingredientes manualmente. |
| Error inesperado | Mensaje genérico en español, sin *traceback*. El detalle se registra solo en la consola. |

## 19. Criterios de aceptación

- **CA-01:** al subir un JPG o PNG válido de 10 MB o menos, la imagen se muestra y se ejecuta la detección. Al subir un `.gif` o un archivo de más de 10 MB, aparece el mensaje de error correspondiente y no hay detección.
- **CA-02:** si el detector devuelve 3 detecciones de "tomato" y 1 de "egg", la imagen muestra 4 recuadros y la lista preseleccionada contiene exactamente "tomate" y "huevo". Esto **no** implica garantizar que se detecten todos los alimentos reales de la foto.
- **CA-03:** el usuario puede quitar y agregar ingredientes, y la recomendación usa exactamente la lista final confirmada.
- **CA-04:** ninguna receta del grupo "Puedes prepararlos ya" contiene un ingrediente (fuera de la despensa básica) que no esté en la lista confirmada.
- **CA-05:** toda receta del grupo "Te faltan 1 o 2 ingredientes" tiene exactamente 1 o 2 faltantes, y estos se muestran resaltados con el texto "Falta: …".
- **CA-06:** con N = 3, cada grupo muestra como máximo 3 platos. Con el valor por defecto, como máximo 5.
- **CA-07:** con el perfil Vegetariano, ningún plato mostrado contiene carne ni pescado del vocabulario.
- **CA-08:** con el mismo conjunto de ingredientes, el primer plato del perfil "Bajo en calorías" tiene igual o menos calorías que el primero del perfil "Antojo/Indulgente", siempre que ambos grupos tengan resultados.
- **CA-09:** cada tarjeta muestra nombre, etiquetas de perfil, ingredientes, nutrientes (7 valores), tiempo y pasos desplegables, y **no** muestra porcentajes de coincidencia (el % del valor diario de los nutrientes sí se muestra).
- **CA-10:** con internet desactivado, la app completa el flujo de punta a punta.
- **CA-11:** la barra lateral muestra los avisos de despensa básica y de información nutricional aproximada.

## 20. Casos de prueba

| ID | Requisito | Escenario | Resultado esperado |
|---|---|---|---|
| CP-01 | RF-01, RF-02 | Subir `samples/huevos_tomate.jpg` (JPG válido) | Vista previa y detección ejecutada |
| CP-02 | RF-02 | Subir un archivo `.gif` | Mensaje "Formato no válido…" y sin detección |
| CP-03 | RF-02 | Subir un PNG de 12 MB | Mensaje "La imagen supera los 10 MB…" |
| CP-04 | RF-02 | Subir un `.jpg` dañado (bytes aleatorios) | Mensaje "No se pudo leer la imagen…" |
| CP-05 | RF-03 | Foto con tomates, huevos y cebolla | Recuadros visibles y lista con los ingredientes detectados (sin duplicados) |
| CP-06 | RF-03 | Foto sin alimentos (por ejemplo, una pared) | Mensaje "No reconocimos ingredientes…" y la lista manual sigue disponible |
| CP-07 | RF-04 | Quitar "cebolla" y agregar "arroz" | La lista final contiene arroz y no contiene cebolla |
| CP-08 | RF-07, RN-07 | Presionar "Buscar platos" con la lista vacía | Mensaje "Selecciona al menos un ingrediente…" |
| CP-09 | RF-07 | Prueba unitaria: dataset de 3 recetas de prueba, usuario con {egg, tomato, onion} | Solo las recetas cuyos ingredientes están contenidos en ese conjunto aparecen en `ready` |
| CP-10 | RF-08 | Prueba unitaria: receta con {egg, tomato, cheese, ham} y usuario con {egg, tomato} | La receta aparece en `almost` con faltantes [cheese, ham] |
| CP-11 | RN-01 | Prueba unitaria: receta con 3 faltantes | No aparece en ningún grupo |
| CP-12 | RN-02 | Prueba unitaria: receta con {egg, salt, oil} y usuario con {egg} | Aparece en `ready` (la sal y el aceite son despensa básica) |
| CP-13 | RF-06 | N = 3 con más de 3 coincidencias por grupo | Exactamente 3 platos por grupo |
| CP-14 | RF-05, CA-07 | Perfil Vegetariano con {egg, chicken, rice} | Ninguna receta con pollo en los resultados |
| CP-15 | RN-06 | Prueba unitaria: receta con el mayor percentil de proteína | Recibe la etiqueta "Alto en proteína" |
| CP-16 | RF-10 | Ejecutar `build_dataset.py` | Se crea `recipes_clean.csv` y la consola muestra el resumen de recetas conservadas y descartadas |
| CP-17 | RNF-02, CA-10 | Desactivar el Wi-Fi y ejecutar el flujo completo | La app funciona sin errores |
| CP-18 | RNF-01 | Medir el tiempo de detección con 3 fotos de `samples/` | Cada una tarda 15 s o menos |
| CP-19 | Manejo de errores | Renombrar temporalmente `recipes_clean.csv` y abrir la app | Mensaje "Falta el dataset procesado…" sin *traceback* |

## 21. Instrucciones para la IA

1. Leer `CONSTITUTION.md` y este documento.
2. Respetar el alcance y las tecnologías autorizadas.
3. No inventar funcionalidades ni dependencias.
4. Preguntar ante contradicciones.
5. Desarrollar tareas de `TASKS.md` una por una.
6. Explicar cambios y relacionarlos con requisitos.
7. Reportar pruebas ejecutadas y pendientes por separado.
8. Validar el formato real de las columnas del dataset (en especial `nutrition`) al descargarlo, y ajustar este documento si difiere de lo supuesto.

## 22. Orden recomendado de implementación

1. **Preparación:** entorno virtual, `requirements.txt`, `.gitignore`, `git init`, estructura de carpetas y `config.py` (vocabulario, despensa, perfiles). Verificar que PyTorch y Ultralytics instalan en Python 3.14.
2. **Datos:** descargar el dataset de Kaggle, crear `ingredients.py` (normalización y traducción) y `build_dataset.py`, y generar `recipes_clean.csv`.
3. **Lógica de recomendación:** `profiles.py` y `recommender.py`, con sus pruebas unitarias (CP-09 a CP-15).
4. **Visión:** `detector.py` con YOLO-World, ajuste del umbral con las fotos de `samples/`.
5. **Interfaz e integración:** `validation.py`, `app.py`, `ui_components.py` y tema en `config.toml`.
6. **Pruebas:** ejecutar pytest y los casos manuales (CP-01 a CP-08, CP-16 a CP-19).
7. **Documentación:** `README.md` (instalación, uso, créditos del dataset y del modelo, limitaciones).

## 23. Resultado esperado

El usuario ejecuta `streamlit run app.py` y se abre FoodCheck en el navegador, con colores verde y crema. En la barra lateral elige, por ejemplo, el perfil "Saludable" y 5 platos. Sube una foto de su mesa con huevos, tomates, cebolla y queso. En pocos segundos ve la foto con recuadros sobre cada alimento y la lista "huevo, tomate, cebolla, queso" preseleccionada. Agrega "pan", que el modelo no vio, y presiona "Buscar platos".

Aparecen dos secciones:

- **"✅ Puedes prepararlos ya":** por ejemplo, una tortilla de tomate y cebolla.
- **"🛒 Te faltan 1 o 2 ingredientes":** por ejemplo, un sándwich al que le falta jamón.

Cada plato viene en una tarjeta con sus etiquetas de perfil, ingredientes, nutrientes aproximados, tiempo y pasos. Todo funciona sin internet y sin guardar la foto.

## 24. Definición de terminado

- [x] Requisitos obligatorios implementados.
- [x] Restricciones respetadas.
- [x] Criterios de aceptación verificados.
- [x] Casos de prueba documentados.
- [x] Errores y limitaciones conocidos registrados.
- [x] Código y documentación disponibles.

## 25. Registro de cambios

| Versión | Fecha | Modificación | Responsable |
|---|---|---|---|
| 1.0 | 2026-12-09 | Especificación inicial | Juan Esteban Serna Grajales |
| 1.1 | 2026-12-09 | §7: modelo `yolov8l-worldv2` en lugar de `yolov8s-worldv2`, por su mejor detección | Los tres integrantes |
| 1.2 | 2026-12-09 | §24: se marcan los puntos con evidencia. CP-17 pasa sin Wi-Fi. Queda pendiente marcar los criterios de aceptación por la redacción de CA-09 | Juan Esteban Serna Grajales |
| 1.3 | 2026-12-09 | CA-09: se aclara que solo se excluyen los porcentajes de coincidencia. §24: se marcan los criterios de aceptación | Los tres integrantes |

---

## Anexo A — Vocabulario de ingredientes detectables

YOLO-World recibe los términos **en inglés**. La interfaz los muestra **en español**. Los ingredientes que son difíciles de ver en una foto (arroz, harina, avena, granos) casi nunca se detectan, pero el usuario los puede agregar manualmente.

| Categoría | Inglés (modelo / dataset) → Español (interfaz) |
|---|---|
| Proteínas | egg → huevo · chicken → pollo · beef → carne de res · ground beef → carne molida · pork → cerdo · bacon → tocineta · ham → jamón · sausage → salchicha · fish → pescado · salmon → salmón · tuna → atún · shrimp → camarón |
| Lácteos | milk → leche · cheese → queso · butter → mantequilla · yogurt → yogur · cream → crema de leche |
| Verduras | tomato → tomate · onion → cebolla · green onion → cebolla larga · garlic → ajo · potato → papa · sweet potato → batata · carrot → zanahoria · bell pepper → pimentón · chili pepper → ají · lettuce → lechuga · cabbage → repollo · broccoli → brócoli · cauliflower → coliflor · spinach → espinaca · cucumber → pepino · zucchini → calabacín · eggplant → berenjena · mushroom → champiñón · corn → maíz · peas → arvejas · green beans → habichuelas · celery → apio · pumpkin → ahuyama · avocado → aguacate · cilantro → cilantro · ginger → jengibre |
| Frutas | banana → banano · plantain → plátano · apple → manzana · orange → naranja · lemon → limón · strawberry → fresa · pineapple → piña · mango → mango · grapes → uvas · pear → pera · coconut → coco · blueberries → arándanos |
| Granos y harinas | rice → arroz · pasta → pasta · bread → pan · tortilla → tortilla · flour → harina · oats → avena · beans → fríjoles · lentils → lentejas · chickpeas → garbanzos |
| Otros | chocolate → chocolate · honey → miel · peanut butter → mantequilla de maní · walnuts → nueces · almonds → almendras · tomato sauce → salsa de tomate · mayonnaise → mayonesa |

**Total:** 71 ingredientes. La lista definitiva vive en `foodcheck/config.py` y se puede ampliar siguiendo la sección 9 de la constitución.

**Despensa básica (RN-02), que no se detecta ni cuenta como faltante:** salt, pepper, water, oil (vegetable/olive), sugar, vinegar, y especias o hierbas secas comunes (cumin, oregano, paprika, cinnamon, bay leaf, thyme, basil, dried parsley, chili powder, garlic powder, onion powder).
