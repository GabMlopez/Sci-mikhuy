# Scy Mikhuy

MVP de planificación alimentaria personalizada para personas cuidadoras. El flujo incluye onboarding con consentimiento, un catálogo de menús con filtros, un calendario vacío y una pantalla de análisis de imagen simulado.

## Stack

- `apps/web`: Next.js App Router, React y TypeScript.
- `apps/api`: FastAPI y Python 3.12.
- PostgreSQL: sesiones anónimas y cuestionarios.
- MongoDB: ingredientes, platos y mapeos derivados.
- Redis: caché opcional de búsquedas y objetivo calórico.
- Docker Compose: entorno local coordinado.

## Inicio con Docker

Requiere Docker Desktop con el motor Linux activo.

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
```

Compose crea la base PostgreSQL `scymikhuy` y el usuario local `scymikhuy`, además de MongoDB y Redis. Las variables por defecto son solo para desarrollo local. El contenedor API ejecuta la migración Alembic y siembra 20 ingredientes y 20 platos ficticios al iniciar.

- Frontend: http://localhost:3000
- API: http://localhost:8000
- OpenAPI interactivo: http://localhost:8000/docs
- Salud: http://localhost:8000/health

Para detener los servicios y conservar datos: `docker compose down`. Los volúmenes de datos solo se eliminan al ejecutar explícitamente `docker compose down -v`.

## API local con venv

Requiere Python 3.12 y que PostgreSQL, MongoDB y Redis estén disponibles. En la raíz, arranca solo las bases con `docker compose up -d postgres mongo redis`. Luego:

```powershell
Set-Location apps/api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e '.[dev]'
$env:POSTGRES_URL = 'postgresql+psycopg://scymikhuy:local-dev-only@localhost:5432/scymikhuy'
$env:MONGO_URL = 'mongodb://localhost:27017'
$env:MONGO_DB = 'scymikhuy'
$env:REDIS_URL = 'redis://localhost:6379/0'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe scripts\seed_mongo.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

En otra terminal:

```powershell
Set-Location apps/web
npm ci
$env:NEXT_PUBLIC_API_URL = 'http://localhost:8000'
npm run dev
```

## Endpoints

- `GET /health`
- `POST /api/questionnaire`
- `GET /api/menus?filter=preferred|caloric|healthy&ingredient=...&session_id=...`
- `GET /api/calendar?session_id=...`
- `POST /api/analyze-image` con multipart `image`

## Validación

```powershell
Set-Location apps/api
.\.venv\Scripts\python.exe -m pytest
Set-Location ../web
npm run build
npm run lint
```

Recorrido manual: abrir `/` y completar onboarding; comprobar que el consentimiento es obligatorio; probar en `/menus` cada filtro y buscar un ingrediente; revisar el calendario vacío en `/dashboard`; cargar una imagen en `/analyze` y confirmar que la respuesta indica `simulated: true`.

## Límites y privacidad

- No hay cuentas de usuario: el perfil usa UUID anónimo guardado en el navegador.
- El consentimiento se valida en la API y su instante se asigna en el servidor.
- Los datos semilla y calorías de platos son ficticios para desarrollo.
- El objetivo basado en Mifflin–St Jeor es una estimación informativa. No constituye recomendación clínica para un menor y debe validarse profesionalmente antes de cualquier uso real.
- El endpoint de imagen valida y procesa el archivo en memoria; la respuesta es mock y la imagen no se persiste.
- Antes de producción se debe aprobar el texto legal de consentimiento y definir retención y eliminación de datos.
- La captura desde cámara requiere HTTPS en producción; los navegadores permiten localhost durante el desarrollo.
