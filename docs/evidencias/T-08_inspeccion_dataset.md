# T-08 — Inspección del dataset de Food.com

Archivo: `data/raw/RAW_recipes.csv` (294 520 189 bytes). Revisado con pandas 3.1.2.

## Filas y columnas

- **Filas:** 231 637.
- **Columnas (12):** `name`, `id`, `minutes`, `contributor_id`, `submitted`, `tags`, `nutrition`, `n_steps`, `steps`, `description`, `ingredients`, `n_ingredients`.
- Están las 7 columnas que espera `PLAN.md` §6: `name`, `id`, `minutes`, `tags`, `nutrition`, `steps`, `ingredients`.
- `tags`, `nutrition`, `steps` e `ingredients` vienen como texto con forma de lista de Python.
- **Nulos:** 1 en `name` y 4 979 en `description` (que no se usa).

## 3 ejemplos

| Receta | `ingredients` | `nutrition` |
|---|---|---|
| arriba   baked winter squash mexican style | `['winter squash', 'mexican seasoning', 'mixed spice', 'honey', 'butter', 'olive oil', 'salt']` | `[51.5, 0.0, 13.0, 0.0, 2.0, 0.0, 4.0]` |
| a bit different  breakfast pizza | `['prepared pizza crust', 'sausage patty', 'eggs', 'milk', 'salt and pepper', 'cheese']` | `[173.4, 18.0, 0.0, 17.0, 22.0, 35.0, 1.0]` |
| all in the kitchen  chili | `['ground beef', 'yellow onions', 'diced tomatoes', 'tomato paste', 'tomato soup', 'rotel tomatoes', 'kidney beans', 'water', 'chili powder', 'ground cumin', 'salt', 'lettuce', 'cheddar cheese']` | `[269.8, 22.0, 32.0, 48.0, 39.0, 27.0, 5.0]` |

## Formato y unidades de `nutrition`: confirmado

Las 231 637 filas tienen 7 valores, en este orden:

`[calories (kcal), total_fat, sugar, sodium, protein, saturated_fat, carbohydrates]`

Todos menos `calories` son **% del valor diario**. Comprobaciones:

1. **Energía:** con una dieta de referencia de 2000 kcal (grasa 65 g, proteína 50 g, carbohidratos 300 g) se reconstruyen las calorías a partir de los porcentajes. En recetas de 100 a 1500 kcal, la razón estimado/real tiene mediana **0.98**, y el 97.8 % de las recetas queda dentro de ±20 %.
2. **Orden de azúcar y sodio** (medianas en % del valor diario):

| Etiqueta | Azúcar | Sodio | Proteína |
|---|---|---|---|
| desserts | 100 | 6 | 8 |
| beverages | 61 | 0 | 2 |
| soups-stews | 21 | 27 | 28 |
| meat | 18 | 28 | 58 |

**Conclusión:** coincide con `PLAN.md` §6 y `PROJECT_SPEC.md` §11. No hay que cambiar la especificación.

## Observaciones para las siguientes tareas

- **Valores atípicos:** `minutes` llega a 2 147 483 647 y `calories` a 434 360. Hay 18 482 recetas fuera de 1–180 minutos y 3 332 fuera de 1–3000 kcal. Los filtros de RN-04 (T-14) las eliminan.
- **Nombres duplicados:** 1 451.
- **Ingredientes:** 14 942 textos distintos, con una mediana de 9 por receta.
- **Riesgo para T-19:** varios ingredientes muy frecuentes no están ni en el vocabulario ni en la despensa, por ejemplo `baking powder`, `baking soda`, `vanilla`, `soy sauce`, `chicken broth`, `worcestershire sauce`, `parsley`, `cornstarch`, `nutmeg` y `cayenne pepper`. Según RN-04, las recetas que los usan se descartan.
- **Cuidado en T-11:** hay textos que contienen una palabra del vocabulario pero son otra cosa (`chicken broth` no es `chicken`; `tomato soup` no es `tomato`), y combinados como `salt and pepper`, que debe contar como despensa.
