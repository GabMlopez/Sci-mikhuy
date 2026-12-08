# Quickstart de validación: Scy Mikhuy MVP

Este recorrido valida el entorno de desarrollo y los criterios funcionales acordados. Se ejecutará cuando exista la implementación.

## Requisitos

- Docker Desktop con Docker Compose.
- Node.js LTS y npm para ejecutar validaciones frontend fuera de contenedor.
- Python 3.12 y entorno virtual para ejecutar validaciones API fuera de contenedor.
- Puertos locales 3000, 8000, 5432, 27017 y 6379 disponibles, o puertos configurados equivalentes.

## Iniciar los servicios

Desde la raíz del repositorio:

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
```

Esperado: PostgreSQL, MongoDB y Redis aparecen saludables; API y web están disponibles. El seed Mongo y la migración relacional se completan según README.

## Validar salud y contrato

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Esperado: `{ "status": "ok" }`.

## Validar onboarding y consentimiento

1. Abrir `http://localhost:3000/`; debe redirigir a `/onboarding`.
2. Intentar continuar sin consentimiento; el formulario debe bloquear el envío.
3. Completar el cuestionario con datos de prueba, aceptar consentimiento y enviar.
4. Confirmar que el navegador llega a `/dashboard` con sesión anónima disponible.
5. En el nivel API, un envío equivalente con `consent_accepted: false` debe retornar error 422 y no crear sesión/cuestionario.

## Validar menús

1. Abrir `/menus` con la sesión iniciada.
2. Consultar por turno filtros `preferred`, `caloric` y `healthy`.
3. Buscar `quinua` u otro ingrediente presente en datos semilla.
4. Repetir una búsqueda; el resultado debe ser equivalente con caché o sin ella.
5. Probar término sin coincidencias; debe aparecer estado vacío recuperable.

## Validar dashboard y calendario

Abrir `/dashboard`; el calendario debe mostrar el estado vacío para la sesión y no inventar comidas asignadas.

## Validar análisis simulado

1. Abrir `/analyze` y seleccionar un archivo de imagen.
2. Enviar la imagen.
3. Confirmar que la respuesta incluye `simulated: true` y el mensaje de análisis en desarrollo.
4. Seleccionar un archivo no admitido o exceder el límite; debe aparecer un error recuperable y el archivo no debe persistirse.

## Comprobaciones de desarrollo

```powershell
Set-Location apps/api
pytest
Set-Location ../web
npm run build
npm run lint
```

Esperado: smoke tests de API pasan, y build/lint del frontend terminan sin errores. Desde la raíz, `docker compose down` detiene servicios. No usar `-v` si se desea conservar los datos locales.
