# Investigación y decisiones: MVP de planificación alimentaria

**Fecha**: 2026-12-08

Este documento consolida las decisiones necesarias para diseñar la primera versión. Las tecnologías marcadas como bloqueadas provienen del plan aprobado por el usuario.

## Ecuación de objetivo energético

**Decisión**: Aplicar Mifflin–St Jeor con peso en kg, altura en cm y edad en años; usar la ecuación correspondiente al sexo fisiológico requerido por el modelo y multiplicar por un nivel de actividad cerrado.

**Razón**: Es la fórmula seleccionada en el alcance y requiere explícitamente el dato para resolver el coeficiente. La interfaz debe explicar el propósito del dato y el resultado como referencia no clínica.

**Alternativas consideradas**: Omitir el dato (no permite calcular con la fórmula acordada); mostrar número sin indicar método/unidades (no es transparente); usar otra ecuación (cambia decisión aprobada).

**Decisión de seguridad**: El resultado no se utilizará para afirmar que un menor debe consumir una cantidad determinada. Para población infantil/adolescente el método puede ser inadecuado como recomendación individual; la pantalla y README lo etiquetarán como estimación del MVP pendiente de validación profesional. No se deducirá sexo a partir de nombre u otros datos.

## Consentimiento y datos del menor

**Decisión**: Requerir consentimiento explícito tanto en interfaz como en endpoint. La API asigna el instante de aceptación al persistir; no confía en una fecha enviada por el navegador. Mantener cuestionario y sesión en PostgreSQL y restringir datos personales de respuestas/logs.

**Razón**: El alcance exige bloqueo y registro temporal. La doble validación conserva la regla ante peticiones fuera de la interfaz.

**Alternativas consideradas**: Solo checkbox del frontend (eludible); timestamp controlado por cliente (modificable); cuenta de usuario (fuera de alcance y añade datos).

**Pendiente de producto antes de producción**: Definir texto legal revisado, responsable/tutor que consiente, periodo de retención y proceso de eliminación. Estos detalles no bloquean el MVP local con datos ficticios, pero sí una puesta en producción.

## Modelo Mongo y búsqueda de ingredientes

**Decisión**: Guardar referencias de ingredientes como array de IDs para integridad de aplicación/render; persistir los campos derivados especificados: IDs únicos separados por espacio en `ingredient_ids_str` y porciones alineadas, separadas por `/`, en `portions_str`. Generar ambos derivados desde una única función escritora. Resolver término de búsqueda de usuario contra nombre normalizado de ingrediente y después buscar IDs coincidentes.

**Razón**: Preserva el modelo decidido, evita que el `$text` sobre identificadores opacos prometa búsqueda por nombre y permite mostrar ingredientes sin uniones innecesarias.

**Alternativas consideradas**: Guardar solo el string (pierde tipado y facilidad de actualización); índice de texto en IDs (no busca el nombre que escribe el usuario); duplicar escritura de campos desde múltiples endpoints (genera divergencia).

## Redis

**Decisión**: Clave normalizada por versión de catálogo, filtro y consulta normalizada; TTL configurable inicialmente entre cinco y diez minutos. El caché faltante o caído no cambia la respuesta funcional cuando Mongo está disponible. Guardar objetivo por sesión con caducidad coherente a la política local de sesión.

**Razón**: Limita consultas repetidas y hace que la caché sea prescindible para corrección.

**Alternativas consideradas**: Clave con texto sin normalizar (duplicación de entradas equivalentes); depender de Redis para el catálogo (error innecesario durante reinicio); clave global compartida entre filtros (mezcla resultados).

## Monorepo y entorno local

**Decisión**: Mantener Next.js en `apps/web`, FastAPI en `apps/api` y servicios locales PostgreSQL, MongoDB y Redis en Docker Compose. Fijar versiones y healthchecks en la fase de scaffold. Los datos iniciales son ficticios y sembrados idempotentemente.

**Razón**: Coincide con la arquitectura bloqueada y hace reproducible la demostración del MVP.

**Alternativas consideradas**: Backend Next.js como reemplazo (contradice FastAPI); base única (contradice los almacenes elegidos); dependencia de servicios externos (innecesaria para demo local).

## Análisis de imagen

**Decisión**: Recibir multipart, verificar que exista un archivo de imagen admitido y responder con un esquema mock explícito (`simulated: true`, resultado demostrativo y mensaje de desarrollo). No escribir el archivo a disco ni persistirlo.

**Razón**: Permite probar captura/carga y contrato HTTP sin inferencia ni retención.

**Alternativas consideradas**: Inferencia real (fuera del MVP); pantalla sin endpoint (no valida integración); almacenar imágenes (sin finalidad aprobada).

## Criterios de operación local

**Decisión**: Compose contiene PostgreSQL, MongoDB, Redis, API y web; usar comprobaciones de salud para almacenes, migración explícita y seed repetible. README explica variables de entorno, arranque, parada y pruebas.

**Razón**: El criterio de aceptación requiere que `docker compose up` levante el entorno de desarrollo.

**Alternativas consideradas**: Levantar bases manualmente (menos reproducible); usar datos simulados solo en frontend (no valida los servicios elegidos).
