# Modelo de datos: MVP de planificación alimentaria

## Convenciones

- Fechas en UTC, serializadas como ISO 8601 con zona horaria.
- Peso en kilogramos, altura en centímetros, energía en kcal y edad en años cumplidos.
- Las validaciones de dominio son compartidas por la API y el contrato HTTP. Valores iniciales sugeridos como límites de entrada de MVP: edad 1–18 años, peso 5–200 kg, altura 40–230 cm. Validar esos límites con profesionales antes de uso real; no son recomendaciones clínicas.
- IDs MongoDB se serializan como cadenas en respuestas API.
- IDs del catálogo y textos normalizados se generan en el servidor.

## PostgreSQL

### `sessions`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id` | UUID | PK, generado por servidor | Identificador de sesión anónima |
| `created_at` | TIMESTAMPTZ | NOT NULL, servidor | Inicio de la sesión |

### `questionnaires`

| Campo | Tipo | Restricción | Descripción |
|---|---|---|---|
| `id` | UUID | PK, generado por servidor | Identificador del cuestionario |
| `session_id` | UUID | FK a `sessions.id`, NOT NULL | Sesión asociada |
| `eating_habits` | JSONB | NOT NULL, objeto | Hábitos reportados; estructura versionada por API |
| `preferred_foods` | TEXT[] | NOT NULL, default vacío | Alimentos preferidos normalizados |
| `child_name` | TEXT | NOT NULL, longitud limitada | Nombre mostrado en la experiencia |
| `child_age` | SMALLINT | NOT NULL, 1–18 | Años cumplidos |
| `child_weight_kg` | NUMERIC(5,2) | NOT NULL, 5–200 | Peso reportado |
| `child_height_cm` | NUMERIC(5,2) | NOT NULL, 40–230 | Altura reportada |
| `sex_for_equation` | TEXT | NOT NULL, enum `female`, `male` | Coeficiente solicitado para Mifflin–St Jeor; no representa identidad de género |
| `activity_level` | TEXT | NOT NULL, enum documentado | Categoría de actividad para factor aplicado |
| `consent_accepted_at` | TIMESTAMPTZ | NOT NULL, asignado por servidor | Momento en que se acepta el consentimiento |
| `kcal_target` | INTEGER | NOT NULL, positivo | Estimación calculada por servidor |
| `created_at` | TIMESTAMPTZ | NOT NULL, servidor | Fecha de creación |

Restricción: si la petición no declara aceptación, no se crea ni sesión ni cuestionario. Si se realiza una petición válida, el servidor establece `consent_accepted_at` y `created_at`; no acepta estos timestamps desde el cliente. Índices: `questionnaires(session_id, created_at DESC)` y `sessions(created_at)` según necesidad del endpoint.

### Fórmula y actividad

Mifflin–St Jeor:

- Coeficiente femenino: `10 × peso_kg + 6.25 × altura_cm − 5 × edad − 161`.
- Coeficiente masculino: `10 × peso_kg + 6.25 × altura_cm − 5 × edad + 5`.
- `kcal_target = redondear(tasa_metabólica_basal × factor_de_actividad)`.

Mapeo inicial, versionado como dato de aplicación: sedentario `1.2`, ligero `1.375`, moderado `1.55`, alto `1.725`, muy alto `1.9`. El producto debe indicar que es una estimación general; calibrar su uso infantil y sus factores antes de cualquier recomendación individual.

## MongoDB

### Colección `ingredients`

```json
{
  "_id": "ObjectId",
  "name": "quinua",
  "normalized_name": "quinua",
  "group": "cereal",
  "kcal_per_unit": 120,
  "unit": "100g"
}
```

Índice único en `normalized_name`; índice opcional en `group`. Valores de semilla no son consejo nutricional validado.

### Colección `dishes`

```json
{
  "_id": "ObjectId",
  "name": "Bowl de quinua y vegetales",
  "normalized_name": "bowl de quinua y vegetales",
  "portion": 1,
  "portion_label": "1 plato",
  "kcal": 380,
  "groups": {"cereal": 210, "vegetable": 90, "protein": 80},
  "ingredient_ids": ["ObjectId-quinua", "ObjectId-tomate"],
  "preferred_food_keys": ["quinua", "tomate"],
  "healthy_tags": ["vegetables"],
  "ingredients": [
    {"ingredient_id": "ObjectId-quinua", "name": "quinua", "portion": "100g"},
    {"ingredient_id": "ObjectId-tomate", "name": "tomate", "portion": "1 unidad"}
  ],
  "ingredient_ids_str": "ObjectId-quinua ObjectId-tomate",
  "portions_str": "100g/1 unidad",
  "catalog_version": 1
}
```

- `portion` es positivo y representa raciones; `kcal` es energía total de la porción declarada.
- `ingredient_ids` contiene IDs únicos, en el mismo orden de la lista canónica `ingredients`.
- `ingredient_ids_str` se deriva uniendo los IDs únicos con espacio para búsquedas técnicas; nunca se usa como sustituto del array.
- `portions_str` contiene una porción por cada ID único, en el mismo orden, separada con `/`. La escritura se realiza desde un único servicio para mantener sincronía.
- `groups` asocia grupo de alimento y kcal; suma coherente con `kcal` en datos semilla.
- `preferred_food_keys` permite filtrar preferidos reportados sin interpretar texto libre de forma ambigua.
- `healthy_tags` es conjunto de etiquetas de catálogo no clínicas; la UI no las presenta como garantía médica.
- Índices: `ingredient_ids`, `preferred_food_keys`, `healthy_tags`, `kcal`, y texto sobre nombres/términos legibles cuando se implemente búsqueda de texto.

### Colección `dish_ingredient_map`

```json
{
  "_id": "ObjectId",
  "dish_id": "ObjectId-dish",
  "ingredient_ids_str": "ObjectId-quinua ObjectId-tomate",
  "portions_str": "100g/1 unidad"
}
```

Índice único en `dish_id`. La colección y el documento `dishes` se derivan en la misma operación de servicio de seed/actualización; en MongoDB se agrupan en una transacción si la topología local la soporta, o se aplica escritura idempotente con reparación al reintentar. La API devuelve los datos del plato y resuelve nombres a partir de la lista estructurada.

## Caché Redis

- Menú: `menus:v{catalog_version}:{filter}:{normalized_query}`, TTL 300–600 segundos.
- Objetivo: `session:{session_id}:kcal_target`, con TTL de sesión configurable.
- Serializar estructuras JSON versionadas. Invalidación funcional: expiración o aumento de `catalog_version`.
- Caída de Redis: continuar con MongoDB o PostgreSQL y no exponer errores internos.

## Estados de respuesta

- Sesión creada después de consentimiento válido; no hay flujo de login.
- Calendario para sesión existente puede contener `meals: []`; no se crean comidas en este alcance.
- Análisis de imagen es transitorio y no genera entidad persistente.
