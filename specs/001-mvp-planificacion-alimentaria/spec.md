# Especificación: MVP de planificación alimentaria personalizada

**Rama de referencia**: `001-mvp-planificacion-alimentaria`

**Creada**: 2026-12-08

**Estado**: Borrador listo para planificación

**Entrada**: Solicitud del usuario: crear con Spec Kit el contexto y las primeras fases para el MVP Scy Mikhuy, a partir del plan de implementación y del texto adjunto.

## Escenarios de usuario y pruebas

### Historia 1: Crear perfil alimentario con consentimiento (Prioridad: P1)

Como persona cuidadora, quiero responder un cuestionario de hábitos y datos del niño, aceptar explícitamente el uso de esos datos y obtener un perfil anónimo con objetivo calórico, para iniciar la planificación.

**Por qué esta prioridad**: Es la entrada al recorrido principal y provee el perfil que personaliza las opciones posteriores.

**Prueba independiente**: Completar el cuestionario con valores válidos y consentimiento crea una sesión anónima, registra el consentimiento y devuelve un objetivo calculado; omitir el consentimiento o enviar datos inválidos impide guardar el cuestionario.

**Escenarios de aceptación**:

1. **Dado** un cuestionario válido con consentimiento aceptado, **cuando** la persona lo envía, **entonces** recibe un identificador de sesión anónima y un objetivo calórico calculado con Mifflin–St Jeor y el factor de actividad seleccionado.
2. **Dado** un cuestionario sin consentimiento, **cuando** la persona intenta enviarlo, **entonces** la interfaz explica que el consentimiento es obligatorio y el servidor no persiste el cuestionario.
3. **Dado** un dato fuera de los límites permitidos, **cuando** se envía el cuestionario, **entonces** se devuelve un error de validación comprensible y no se crea un registro incompleto.
4. **Dado** un cuestionario enviado correctamente, **cuando** se completa el onboarding, **entonces** la persona llega al dashboard y la sesión se conserva para consultar menús.

### Historia 2: Explorar menús según preferencias e ingredientes (Prioridad: P2)

Como persona cuidadora, quiero explorar platos de ejemplo, filtrar por preferidos, calorías o alimentación saludable y buscar por ingrediente, para encontrar alternativas relevantes al perfil.

**Por qué esta prioridad**: Permite comprobar el valor central del producto usando datos de platos precargados.

**Prueba independiente**: Consultar el catálogo muestra platos semilla; cambiar cada filtro y buscar un ingrediente modifica los resultados o presenta un estado vacío claro.

**Escenarios de aceptación**:

1. **Dado** el catálogo inicial, **cuando** se abre la página de menús, **entonces** aparecen tarjetas con nombre, porción, calorías e ingredientes disponibles.
2. **Dado** un filtro seleccionado, **cuando** se solicita la lista, **entonces** solo se muestran platos que cumplen ese filtro.
3. **Dado** una consulta de ingrediente, **cuando** coincide con ingredientes de platos, **entonces** se muestran los platos coincidentes y la consulta repetida puede servirse desde caché.
4. **Dado** que no existen coincidencias, **cuando** termina la búsqueda, **entonces** se muestra un estado vacío y la persona puede cambiar o limpiar los filtros.

### Historia 3: Consultar el calendario de planificación (Prioridad: P3)

Como persona cuidadora, quiero ver un calendario asociado a mi sesión, para tener el punto de entrada de la planificación semanal.

**Por qué esta prioridad**: Da estructura al dashboard, aunque la asignación persistente de comidas no pertenece al MVP.

**Prueba independiente**: Abrir el dashboard con una sesión válida muestra el calendario y su estado vacío; la consulta sin sesión válida se gestiona de forma clara.

**Escenarios de aceptación**:

1. **Dado** un identificador de sesión válido y sin comidas planificadas, **cuando** se consulta el calendario, **entonces** se devuelve una estructura vacía y el dashboard muestra fechas navegables sin inventar asignaciones.
2. **Dado** que falta el identificador de sesión, **cuando** se consulta el calendario, **entonces** se comunica que la sesión no está disponible.

### Historia 4: Probar la carga y análisis simulado de una imagen (Prioridad: P4)

Como persona cuidadora, quiero tomar o cargar una fotografía y ver una respuesta demostrativa, para conocer el flujo previsto de análisis sin depender de un modelo de visión.

**Por qué esta prioridad**: Valida una pantalla secundaria sin ampliar el alcance a aprendizaje automático.

**Prueba independiente**: Cargar una imagen aceptada produce una respuesta marcada como simulada; formatos no admitidos o archivos inválidos muestran un error recuperable.

**Escenarios de aceptación**:

1. **Dado** un archivo de imagen admitido, **cuando** se solicita el análisis, **entonces** la respuesta incluye un resultado mock y el aviso de que el análisis real está en desarrollo.
2. **Dado** un archivo ausente o no admitido, **cuando** se solicita el análisis, **entonces** se explica el error y se permite elegir otro archivo.

## Casos límite

- Rechazar consentimiento debe funcionar tanto con validación de interfaz como con petición directa al servidor.
- Prevenir números negativos, edades o medidas inverosímiles y niveles de actividad desconocidos; los rangos concretos se definen en el contrato de cuestionario.
- Sexo requerido por la ecuación Mifflin–St Jeor debe comunicarse claramente; el campo no implica identidad de género. No se calcula un objetivo si faltan datos requeridos.
- Una sesión desconocida o un objetivo ausente en caché debe resolverse desde la persistencia disponible o retornar un error de sesión recuperable, nunca valores inventados.
- Consultas de menú sin coincidencias, con texto vacío o filtros inválidos deben tener respuestas deterministas.
- Fallos temporales de Redis no deben impedir consultar el catálogo si MongoDB está disponible.
- Errores de MongoDB o PostgreSQL no deben exponer credenciales, datos del menor ni trazas internas al navegador.
- Imágenes demasiado grandes, corruptas o con tipo MIME no permitido se rechazan; el endpoint no retiene imágenes.
- El dashboard permanece vacío hasta que se incluya explícitamente una capacidad de planificación y persistencia de comidas.

## Requisitos

### Requisitos funcionales

- **FR-001**: La aplicación MUST dirigir la ruta inicial al onboarding.
- **FR-002**: El cuestionario MUST recopilar hábitos alimentarios, alimentos preferidos, nombre del niño, edad, peso, altura, sexo requerido por la ecuación y nivel de actividad, con validación de límites.
- **FR-003**: El consentimiento explícito MUST ser obligatorio antes de persistir el cuestionario; debe almacenarse su instante de aceptación junto al registro.
- **FR-004**: El sistema MUST crear o asociar una sesión anónima y devolver su identificador al guardar un cuestionario válido.
- **FR-005**: El sistema MUST calcular el objetivo con Mifflin–St Jeor y el factor de actividad seleccionado, documentando las unidades y presentándolo como referencia informativa.
- **FR-006**: La interfaz MUST impedir navegar al dashboard como sesión iniciada si el onboarding requerido no ha sido completado.
- **FR-007**: El catálogo MUST permitir seleccionar los filtros preferidos, calóricos y saludables y buscar por nombre de ingrediente.
- **FR-008**: Cada plato mostrado MUST incluir nombre, tamaño de porción, calorías e ingredientes legibles cuando estén disponibles.
- **FR-009**: El sistema MUST mantener en MongoDB documentos de ingredientes y platos, referencias estructuradas de ingredientes y el mapeo intermedio de IDs únicos y porciones acordado.
- **FR-010**: El sistema MUST poder cachear búsquedas de menú por filtro y consulta, y objetivos por sesión; la pérdida de caché no debe cambiar el resultado funcional.
- **FR-011**: El calendario MUST aceptar una sesión y devolver un andamiaje vacío cuando no existan comidas planificadas.
- **FR-012**: La pantalla de análisis MUST permitir seleccionar archivo o captura desde cámara en dispositivos compatibles.
- **FR-013**: El endpoint de imagen MUST validar la carga y devolver una respuesta mock claramente identificada; no se implementará inferencia real en este MVP.
- **FR-014**: La aplicación MUST ofrecer una comprobación de salud del servicio API.
- **FR-015**: El entorno local MUST permitir iniciar web, API, PostgreSQL, MongoDB y Redis de forma coordinada y documentada.
- **FR-016**: El sistema MUST limitar el tratamiento de datos a los fines descritos por el consentimiento y no incluir datos personales en registros rutinarios.

### Entidades clave

- **Sesión anónima**: Identificador opaco y fecha de creación; agrupa un cuestionario sin cuenta de usuario.
- **Cuestionario**: Hábitos, alimentos preferidos, datos de crecimiento, sexo utilizado por la ecuación, nivel de actividad, consentimiento con fecha y objetivo calculado; pertenece a una sesión.
- **Ingrediente**: Nombre, grupo alimentario, kilocalorías por unidad y unidad.
- **Plato**: Nombre, porción, kilocalorías, distribución opcional por grupos, ingredientes relacionados y datos derivados para búsquedas o mapeo.
- **Mapeo plato-ingredientes**: Relación de un plato con IDs de ingredientes únicos y porciones representadas según el formato acordado.
- **Plan diario**: Resultado de consulta por sesión y fecha; colección vacía en el MVP mientras no se creen comidas.
- **Resultado de análisis**: Respuesta simulada para una carga de imagen, no persistida.

## Criterios de éxito

### Resultados medibles

- **SC-001**: Una persona puede completar el cuestionario válido y llegar al dashboard en menos de 3 minutos.
- **SC-002**: El 100% de los cuestionarios persistidos tiene una sesión y un instante de consentimiento no nulo.
- **SC-003**: Los cuatro tipos de filtro o búsqueda (preferidos, calóricos, saludables e ingrediente) producen resultados coherentes con los datos semilla en una demostración manual.
- **SC-004**: El recorrido de onboarding, menús y carga de imagen simulada se puede completar desde la interfaz local sin pasos de base de datos manuales.
- **SC-005**: Cuando no existe planificación, el calendario presenta claramente un estado vacío y no atribuye comidas inexistentes al usuario.

## Suposiciones

- El producto es un MVP web de demostración para personas cuidadoras y datos ficticios de desarrollo.
- Los planes de implementación del usuario son decisiones aprobadas. El plan más detallado de esta solicitud prevalece cuando el texto adjunto propone una alternativa incompatible.
- Mifflin–St Jeor tiene coeficientes distintos según sexo biológico; se solicita ese dato explícitamente para la fórmula, se registra con minimización de acceso y se explica en la interfaz. El resultado no representa una recomendación clínica.
- Los filtros de preferidos usan los alimentos preferidos declarados; los filtros calóricos priorizan platos compatibles con el objetivo de sesión; los filtros saludables usan grupos y reglas explícitas del catálogo, sin afirmaciones médicas.
- Los IDs de ingrediente y porciones se conservan tanto de forma estructurada para lectura como en los campos derivados requeridos para el mapeo. El separador concreto se documentará en el modelo de datos para evitar conflictos con `$text`.
- El calendario no guarda comidas y el análisis de imágenes no identifica alimentos reales.
- La captura de cámara requiere un contexto seguro en producción; localhost se usa para desarrollo.
- No se incluye login, cuentas persistentes, administración de platos ni despliegue a producción.
