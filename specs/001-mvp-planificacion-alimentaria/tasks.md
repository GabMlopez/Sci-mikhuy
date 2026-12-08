# Tareas: MVP de planificación alimentaria personalizada

**Input**: Documentos de diseño en `specs/001-mvp-planificacion-alimentaria/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/openapi.yaml`, `quickstart.md`

**Tests**: Incluidos porque el plan del usuario solicita pruebas smoke de API, build/lint de web y validación manual.

## Formato

Cada elemento sigue `- [ ] T### [P?] [US#?] Acción con ruta concreta`.

## Fase 1: Scaffold y entorno compartido

- [x] T001 Crear estructura `apps/api/app/{api/routes,core,db,models,schemas,services}`, `apps/api/migrations`, `apps/api/scripts`, `apps/api/tests` y `apps/web/app/{onboarding,dashboard,menus,analyze}`, `apps/web/components`, `apps/web/lib`.
- [x] T002 [P] Crear `apps/api/pyproject.toml` con FastAPI, Uvicorn, Pydantic Settings, SQLAlchemy, Alembic, psycopg, pymongo, redis, python-multipart y pytest.
- [x] T003 [P] Crear `apps/web/package.json`, configuración Next.js App Router con TypeScript y ESLint en `apps/web/`.
- [x] T004 [P] Crear `.gitignore` en la raíz con exclusiones para Node, Python, entornos locales y `.env`.
- [x] T005 [P] Crear `.dockerignore` en la raíz excluyendo `node_modules/`, `.git/`, `.venv/`, cachés Python, logs, cobertura y secretos `.env*`.
- [x] T006 Crear `.env.example` con variables locales para PostgreSQL, MongoDB, Redis, API y frontend sin credenciales de producción.
- [x] T007 Crear `docker-compose.yml` con servicios `postgres`, `mongo`, `redis`, `api` y `web`, volúmenes locales, puertos configurables y healthchecks para las tres bases.
- [x] T008 Crear `apps/api/Dockerfile` de desarrollo/producción reproducible con instalación de dependencias y arranque Uvicorn.
- [x] T009 Crear `apps/web/Dockerfile` multi-stage con instalación npm, build y servidor Next.js.

## Fase 2: Fundamentos bloqueantes

- [x] T010 [P] Crear `apps/api/app/core/config.py` con Settings para URLs, límites de imagen, CORS y expiraciones de caché.
- [x] T011 [P] Crear `apps/api/app/db/postgres.py`, `mongo.py` y `redis.py` con conexiones administradas y fallos de Redis degradables.
- [x] T012 Crear `apps/api/app/main.py` con router raíz, CORS local, manejo de errores y ruta `GET /health`.
- [x] T013 Crear `apps/api/alembic.ini`, `apps/api/migrations/env.py` y migración inicial para `sessions` y `questionnaires` conforme a `data-model.md`.
- [x] T014 Crear modelos de dominio y schemas Pydantic en `apps/api/app/models/` y `apps/api/app/schemas/` para sesión, cuestionario, platos y respuestas.
- [x] T015 [P] Crear `apps/web/next.config.ts`, `apps/web/tsconfig.json`, `apps/web/eslint.config.mjs` y estilos base con metadata de aplicación.
- [x] T016 Crear cliente API tipado y manejo de sesión anónima en `apps/web/lib/api.ts` y `apps/web/lib/session.ts`.
- [x] T017 [P] Crear `apps/api/tests/conftest.py` con dependencias de DB/cache sustituibles para pruebas deterministas.

## Fase 3: Historia 1 — Perfil y consentimiento (P1, MVP)

**Goal**: Guardar cuestionario validado con consentimiento, sesión anónima y estimación calórica informativa.

**Independent Test**: Cuestionario válido crea sesión y registro con timestamp server-side; sin consentimiento/datos válidos no persiste nada.

- [x] T018 [P] [US1] Implementar validación de entrada en `apps/api/app/schemas/questionnaire.py`: edad 1–18, peso 5–200 kg, altura 40–230 cm, nombre 1–100 caracteres, `sex_for_equation` female/male y actividad sedentary/light/moderate/high/very_high.
- [x] T019 [P] [US1] Implementar fórmula y factores de actividad documentados en `apps/api/app/services/calories.py`, con resultado positivo redondeado y advertencia de estimación.
- [x] T020 [US1] Implementar persistencia transaccional de sesión/cuestionario en `apps/api/app/services/questionnaire.py`; `consent_accepted` debe ser true y `consent_accepted_at` asignado por servidor.
- [x] T021 [US1] Implementar `POST /api/questionnaire` en `apps/api/app/api/routes/questionnaire.py` y registrar migración/schema necesarios.
- [x] T022 [P] [US1] Crear formulario accesible y validado en `apps/web/app/onboarding/page.tsx` con hábitos, alimentos, datos de menor, sexo explicado, actividad y consentimiento obligatorio.
- [x] T023 [US1] Implementar submit, guardar UUID anónimo y redirigir a `/dashboard` desde onboarding usando `apps/web/lib/session.ts` y `apps/web/lib/api.ts`.
- [x] T024 [US1] Implementar smoke tests `GET /health` y `POST /api/questionnaire` en `apps/api/tests/test_health.py` y `apps/api/tests/test_questionnaire.py`, incluyendo consentimiento rechazado y fórmula.

## Fase 4: Historia 2 — Explorar y buscar menús (P2)

**Goal**: Consultar platos semilla con tres filtros, búsqueda de ingrediente y caché prescindible.

**Independent Test**: Catálogo semilla visible, filtros cambian resultados, término coincide por nombre y búsqueda sin coincidencias muestra vacío; Redis caído no rompe consulta.

- [x] T025 [P] [US2] Crear seed ficticio idempotente con al menos 20 ingredientes/platos e intermediarios en `apps/api/app/db/seed.py`, con IDs únicos, porciones y kcal coherentes.
- [x] T026 [US2] Implementar escritor único que sincronice `ingredient_ids`, `ingredient_ids_str` con IDs separados por espacios y `portions_str` con `/` en `apps/api/app/services/catalog_writer.py`.
- [x] T027 [US2] Implementar búsqueda de plato, resolución de término por nombre normalizado y filtros preferred/caloric/healthy en `apps/api/app/services/menus.py`.
- [x] T028 [US2] Implementar caché Redis en `apps/api/app/services/menu_cache.py` con clave normalizada y versionada, TTL configurable 300–600s y fallback a Mongo ante fallo.
- [x] T029 [US2] Implementar `GET /api/menus` en `apps/api/app/api/routes/menus.py`, permitiendo filtro obligatorio preferred/caloric/healthy, ingredient opcional, session_id opcional y limit 1–50.
- [x] T030 [P] [US2] Crear componente de tarjeta de plato en `apps/web/components/DishCard.tsx` mostrando nombre, porción, kcal e ingredientes legibles.
- [x] T031 [US2] Crear página `apps/web/app/menus/page.tsx` con tabs/filtros, búsqueda de ingrediente, estado de carga, error y vacío.
- [x] T032 [US2] Añadir control de navegación entre onboarding, dashboard, menús y análisis en `apps/web/components/AppNav.tsx` y layout de aplicación.

## Fase 5: Historia 3 — Calendario vacío (P3)

**Goal**: Mostrar andamiaje calendario asociado a sesión sin inventar comidas.

**Independent Test**: Sesión válida recibe `meals: []`; sesión desconocida/ausente es manejada con respuesta clara.

- [x] T033 [US3] Implementar `GET /api/calendar` en `apps/api/app/api/routes/calendar.py` validando UUID y existencia de sesión, respondiendo estructura vacía.
- [x] T034 [US3] Crear calendario navegable con estado vacío en `apps/web/app/dashboard/page.tsx` y `apps/web/components/CalendarScaffold.tsx`.
- [x] T035 [US3] Obtener resumen de perfil/objetivo desde sesión en `apps/web/app/dashboard/page.tsx` sin exponer datos innecesarios.

## Fase 6: Historia 4 — Análisis de imagen simulado (P4)

**Goal**: Cargar/capturar imagen y mostrar respuesta mock, claramente identificada.

**Independent Test**: Imagen admitida retorna simulated=true; ausente, MIME inválido o excedida produce error recuperable sin persistir archivo.

- [x] T036 [US4] Implementar endpoint multipart `POST /api/analyze-image` en `apps/api/app/api/routes/analyze.py` con allowlist MIME, validación del contenido/tamaño y respuesta simulada estable.
- [x] T037 [US4] Crear página `apps/web/app/analyze/page.tsx` con input image/capture environment, preview local, envío multipart, resultado mock y errores recuperables.

## Fase 7: Pulido e integración

- [x] T038 [P] Crear `README.md` con prerrequisitos, variables, Compose, migraciones, seed, pruebas, build/lint y límites de privacidad/estimación.
- [x] T039 [P] Crear pruebas de servicio de calorías, seed/mapeo, filtros/cache fallback y validación de imagen en `apps/api/tests/`.
- [x] T040 Conectar startup de API para migración explícita y seed idempotente según política documentada en `apps/api/app/main.py` o script de entrypoint.
- [x] T041 Verificar contrato OpenAPI del runtime contra `specs/001-mvp-planificacion-alimentaria/contracts/openapi.yaml` y resolver divergencias.
- [x] T042 Ejecutar `docker compose config`, `docker compose up --build -d`, `cd apps/api && pytest`, `cd apps/web && npm run build && npm run lint`; corregir fallos e informar si Docker/entorno no está disponible.
- [ ] T043 Ejecutar recorrido manual del `quickstart.md`: onboarding, consentimiento obligatorio, menú con filtros/búsqueda, calendario vacío y análisis simulado.

## Dependencias y orden

- Fase 1 precede a Fase 2; ambas bloquean historias.
- US1 comienza al completar fundamentos. US2 necesita la base compartida y sesión para el filtro calórico; US3 necesita sesión creada en US1; US4 solo necesita API/web común.
- Orden sugerido para un solo implementador: US1 → US2 → US3 → US4 → pulido; US3 y US4 pueden desarrollarse en paralelo con capacidad adicional.
- La Fase 7 valida integración después de completar las historias.

## Oportunidades paralelas

- T002–T006 en scaffold pueden trabajarse en archivos separados.
- T010, T011, T015 y T017 son fundamentos en archivos independientes.
- Dentro de US1, T018 y T019 y el formulario T022 pueden avanzar en archivos separados; la integración depende de T020–T023.
- En US2, seed (T025), componente (T030) pueden avanzar separados; writer precede a filtros y endpoint.
- US3 y US4 usan rutas/páginas separadas y pueden avanzar independientemente tras fundamentos.

## Estrategia de implementación

1. Completar scaffold y fundamentos.
2. Entregar US1 primero como MVP demostrable.
3. Añadir consulta de menús y semilla para validar personalización.
4. Añadir calendario vacío y flujo simulado de imagen.
5. Ejecutar pruebas solicitadas y revisión manual antes de la fase de converge.

## Notas

- Cada tarea es un checkbox con ID secuencial y ruta(s) concretas.
- Datos semilla son ficticios y las kcal son demostrativas, no recomendación clínica.
- No crear login ni persistencia de comidas.
- El flujo se detiene tras implementar y validar; la fase `$speckit-converge` queda fuera de esta ejecución.
