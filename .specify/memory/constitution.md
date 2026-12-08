# Constitución del proyecto Scy Mikhuy

## Principios fundamentales

### I. Entrega incremental centrada en el usuario
Cada incremento debe habilitar un recorrido demostrable de planificación alimentaria. Se prioriza completar onboarding y consulta de menús antes de añadir complejidad de autenticación, operación o modelado que no forme parte del MVP.

### II. Privacidad y consentimiento verificable
El consentimiento explícito es requisito para persistir datos del cuestionario de un menor. La interfaz bloquea el envío sin aceptación y el servidor vuelve a validar el requisito. Se registra la fecha de aceptación junto con la sesión anónima; se evita exponer esos datos en respuestas o registros innecesarios.

### III. Contratos y responsabilidades explícitos
Next.js presenta la experiencia y consume la API FastAPI. PostgreSQL almacena sesiones y cuestionarios; MongoDB almacena ingredientes, platos y su mapeo; Redis acelera consultas repetidas y objetivos calóricos de sesión. Las reglas de negocio residen en servicios del API y mantienen sincronizados los datos derivados.

### IV. Resultados alimentarios transparentes y acotados
El objetivo calórico se calcula con Mifflin–St Jeor y el factor de actividad declarado. La aplicación lo presenta como referencia calculada, no como diagnóstico. El análisis de imágenes del MVP es una simulación identificable como tal; no se presenta como inferencia real.

### V. Simplicidad operable
El MVP usa sesiones anónimas, datos de semilla y Docker Compose. Login, modelos reales de visión por computadora, asignación persistente de comidas al calendario y capacidades fuera de los recorridos definidos quedan fuera de alcance hasta ser aprobados en otra especificación.

## Restricciones técnicas y de privacidad

- El monorepo usa `apps/web` (Next.js App Router, React y TypeScript) y `apps/api` (FastAPI y Python), con PostgreSQL, MongoDB y Redis configurados en Docker Compose.
- Los contratos HTTP se documentan y validan de forma consistente entre frontend y backend. Los identificadores de sesión son anónimos y no sustituyen autenticación.
- El cálculo Mifflin–St Jeor requiere sexo biológico para seleccionar la ecuación; el cuestionario debe capturar ese dato con lenguaje claro. El servicio documenta las unidades y el factor aplicado. El objetivo resultante es informativo y requiere revisión antes de ofrecer recomendaciones clínicas.
- Cada plato mantiene referencias estructuradas a ingredientes y los campos intermedios textuales definidos por el modelo. Una única operación de servicio escribe los campos derivados para impedir divergencias.
- Los secretos y credenciales son configuración local, nunca valores sensibles versionados. Los datos de semilla son ficticios.
- El formulario de imagen acepta captura o archivo. La API limita y valida el archivo recibido y devuelve un resultado simulado, sin retener la imagen más allá del procesamiento de la petición.

## Flujo de desarrollo y calidad

- El trabajo se especifica antes de implementarse: cada capacidad nueva se describe con historias verificables, criterios de aceptación, contratos y tareas trazables.
- Las fases de implementación siguen el orden de dependencias de la especificación; una historia debe poder validarse de manera independiente cuando su alcance lo permita.
- Las comprobaciones de calidad del MVP incluyen pytest para la API y build y lint para la web, además de la comprobación manual del recorrido onboarding → menús → análisis simulado.
- Los cambios en endpoints, entidades o decisiones bloqueadas requieren actualizar los documentos de Spec Kit relacionados en el mismo cambio.
- Los errores de infraestructura se informan sin filtrar secretos ni datos personales.

## Gobierno

Esta constitución rige las especificaciones y decisiones de implementación del proyecto. Para cambiar una decisión bloqueada se actualizan esta constitución y los artefactos de diseño afectados, explicando la razón y el impacto. Cada revisión de especificación y plan verifica privacidad, alcance MVP, contratos y coherencia entre almacenes. Las excepciones deben describir el requisito que las justifica y su límite.

**Versión**: 1.0.0 | **Ratificada**: 2026-12-08 | **Última modificación**: 2026-12-08
