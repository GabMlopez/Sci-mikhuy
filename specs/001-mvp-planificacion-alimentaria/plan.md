# Plan de implementación: MVP de planificación alimentaria

**Rama**: `001-mvp-planificacion-alimentaria` | **Fecha**: 2026-12-08 | **Especificación**: [spec.md](spec.md)

**Entrada**: Especificación funcional en `specs/001-mvp-planificacion-alimentaria/spec.md`.

## Resumen

Construir un MVP web que capture un cuestionario con consentimiento, calcule un objetivo energético de referencia y permita consultar menús semilla. Una persona cuidadora navega desde onboarding a dashboard; el dashboard presenta calendario vacío y enlaces a menús y a una pantalla de análisis de imagen simulado. La solución usa Next.js y TypeScript, FastAPI, PostgreSQL para sesiones/cuestionarios, MongoDB para ingredientes/platos y Redis para caché. No incluye login, asignación persistente de comidas ni análisis de visión real.

## Contexto técnico

**Lenguajes/versiones**: TypeScript en Next.js con Node.js LTS; Python 3.12 (versión fijada durante el scaffold de la API).

**Dependencias principales**: Next.js App Router, React, FastAPI, Pydantic, cliente PostgreSQL y migraciones, cliente PyMongo o equivalente síncrono, cliente Redis, Docker Compose.

**Almacenamiento**: PostgreSQL para `sessions` y `questionnaires`; MongoDB para `ingredients`, `dishes` y `dish_ingredient_map`; Redis para caché de resultados de menú y objetivos de sesión.

**Verificación**: pytest para API, build y lint del frontend; revisión manual del recorrido completo. Crear pruebas smoke `/health` y cuestionario al implementar conforme a la validación solicitada en el plan del usuario.

**Plataforma objetivo**: Navegador de escritorio/móvil y servicios locales en contenedores Docker; localhost para desarrollo.

**Tipo de proyecto**: Monorepo web con API y frontend.

**Objetivos de rendimiento**: Consultas de menú comunes con respuesta fluida en entorno local; no se fijan cuotas de concurrencia para MVP.

**Restricciones**: Consentimiento requerido; sesión anónima; datos de desarrollo ficticios; evitar datos sensibles en logs; validar cargas de imagen; cámara en producción requiere HTTPS; Redis es opcional para disponibilidad funcional; no implementar autenticación ni modelo de imagen real.

**Alcance**: Cuatro páginas principales (onboarding, dashboard/calendario, menús, análisis), seis servicios locales en Compose incluyendo API y web, endpoints de salud, cuestionario, menús, calendario e imagen.

## Revisión de constitución

*GATE: Debe aprobarse antes de investigación y diseño.*

- Entrega incremental y prueba independiente por historia: **aprobado**. El onboarding precede a menús; las historias restantes se desarrollan sobre la base común.
- Privacidad y consentimiento: **aprobado con condición de diseño**. El frontend y el servidor validan aceptación; PostgreSQL registra el instante de aceptación.
- Separación por almacén y responsabilidad: **aprobado**. Los servicios FastAPI concentran reglas y el servicio MongoDB mantiene campos estructurados y derivados en una sola escritura lógica.
- Transparencia calórica y de imagen: **aprobado con condición de diseño**. Se recoge el sexo requerido por la ecuación; el objetivo es informativo; la respuesta de imagen es mock explícito.
- Simplicidad MVP: **aprobado**. No hay login, asignación persistente de comidas ni inferencia real.

## Estructura del proyecto

### Documentación de la funcionalidad

```text
specs/001-mvp-planificacion-alimentaria/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── openapi.yaml
├── checklists/
│   └── requirements.md
└── tasks.md              # Fase posterior de $speckit-tasks
```

### Código fuente

```text
apps/
├── api/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   ├── scripts/seed_mongo.py
│   └── tests/
└── web/
    ├── app/
    │   ├── onboarding/
    │   ├── dashboard/
    │   ├── menus/
    │   └── analyze/
    ├── components/
    └── lib/
docker-compose.yml
README.md
```

**Decisión de estructura**: Monorepo acordado por el usuario: `apps/web`, `apps/api` y `docker-compose.yml`. Los detalles internos anteriores son una propuesta de scaffold para el desarrollo, no módulos obligatorios de arquitectura. PostgreSQL y Redis se acceden desde dependencias/servicios de API; Mongo conserva documentos de catálogo y campos auxiliares sincronizados por el servicio escritor.

## Fase 0: Investigación y decisiones

Las elecciones tecnológicas son decisiones bloqueadas por el usuario; no se necesita sustituirlas. Se registran las prácticas y ambigüedades de cálculo/modelado que deben resolverse antes de programar:

1. Ecuación energética: Mifflin–St Jeor en kcal/día requiere edad, peso, altura y coeficiente de sexo; convertir cm/kg a las unidades de la ecuación y aplicar el factor de actividad de un conjunto cerrado. Tratar el resultado como referencia informativa y exponer entradas/unidades de forma transparente. En la adolescencia, el resultado no debe presentarse como prescripción clínica.
2. Consentimiento y minimización: separar el booleano validado en la petición del instante inmutable que persiste el servidor al aceptar; no devolver ni registrar el conjunto del cuestionario fuera de sus usos funcionales.
3. Búsqueda de platos: usar `ingredient_ids: [str]` y referencias legibles de ingredientes para el catálogo; definir `ingredient_ids_str` como IDs únicos separados por espacios, y `portions_str` con posiciones alineadas a la lista deduplicada. La búsqueda introducida por nombre se resuelve a IDs o nombres antes de comparar. No depender del índice `$text` sobre IDs crudos.
4. Caché: normalizar filtro y texto de consulta antes de formar claves Redis; establecer expiración configurable (5–10 minutos para menú); tratar fallo de Redis como cache miss; invalidar o usar versión de catálogo al volver a sembrar datos.
5. Contenedores: healthchecks de PostgreSQL, MongoDB y Redis; API espera servicios saludables; web espera API disponible o gestiona carga; documentar variables requeridas con valores locales de desarrollo.
6. Carga de imagen: validar tipo/tamaño en API, consumir multipart sin guardar imagen y devolver estructura mock estable con campo que indique `simulated`.

**Alternativas consideradas**: guardar todos los datos de menú en PostgreSQL (descartado porque MongoDB está bloqueado para el catálogo); usar solo Mongo con consultas repetidas (descartado porque el usuario decidió Redis); autenticar cuentas ahora (descartado por quedar fuera del MVP); calcular calorías con una cifra manual (descartado por Mifflin–St Jeor bloqueado); inferencia real (descartada para este alcance).

## Fase 1: Diseño y contratos

- `data-model.md` define columnas relacionales, documentos Mongo, campos derivados, validaciones y estados de sesión.
- `contracts/openapi.yaml` describe payloads, respuestas y errores para los cinco endpoints acordados: `/health`, `/api/questionnaire`, `/api/menus`, `/api/calendar`, `/api/analyze-image`.
- `quickstart.md` prepara el flujo reproducible para Compose, inicialización de datos y comprobación manual de los recorridos.
- Revisar que cada campo de cuestionario tenga unidad/rango y que la fórmula pueda calcularse con datos completos; actualizar los checks constitucionales después de cerrar el diseño.

## Fase 2: implementación posterior

Tras aprobar los artefactos de diseño, `$speckit-tasks` derivará tareas concretas por historia. Orden inicial previsto: scaffold y salud/Compose; persistencia de sesión y cuestionario; catálogo, seed, filtros y caché; onboarding; menús; calendario; carga simulada; documentación e integración de Compose. Las pruebas smoke y la validación manual quedan incluidas porque el plan del usuario las pidió expresamente.

## Seguimiento de complejidad

No se registran excepciones a la constitución. Tres almacenes corresponden a decisiones bloqueadas de persistencia, flexibilidad del catálogo y caché del producto.
