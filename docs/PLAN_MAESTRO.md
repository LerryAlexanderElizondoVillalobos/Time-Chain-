# Plan maestro — Time Chain Layer 1

Estado: planificación técnica; no implica que el software esté implementado.
Alcance: exclusivamente Layer 1 — Time Chain.
Objetivo: recopilar referencias temporales y generar un bloque JSON con frecuencia programada objetivo de cinco minutos.

## Resultado esperado
Cada ciclo debe leer el registro de fuentes, consultar conectores, conservar procedencia y respuestas, normalizar y validar datos, construir un bloque con identificador único, enlazarlo al bloque anterior, calcular su hash, persistirlo y actualizar el índice. Fallos e intervalos sin observación deben quedar documentados. Nunca se inventarán mediciones históricas.

## Principios
- Trazabilidad de fuente, protocolo y método.
- Separación entre hora informada por la fuente y hora de consulta.
- No atribuir precisión o incertidumbre sin evidencia.
- Una fuente caída no detiene las demás.
- Idempotencia por ciclo lógico.
- Los bloques confirmados no se editan; las correcciones son eventos posteriores.
- Los hashes son verificables, pero no equivalen a consenso distribuido.
- Recuperación honesta: un hueco no se rellena con datos ficticios.
- Secretos fuera de archivos versionados.
- No desarrollar otras capas.

## Fases, tareas y entregables

### Fase 0 — Preparación
Confirmar rama predeterminada, permisos de Actions y protección de rama. Crear estructura, documentación, configuración de Python, dependencias fijadas, lint y pruebas.
Entregable: estructura base. Aceptación: repositorio preparado sin activar automatización productiva.

### Fase 1 — Investigación de fuentes
Identificar fuentes institucionales, NTP, APIs y GNSS. Verificar documentación oficial, protocolo, escala temporal, acceso desde runners, límites, términos, precisión declarada y dependencias entre proveedores. Evaluar independencia real.
Entregable: inventario documentado. Aceptación: cada fuente candidata tiene ficha técnica y método de prueba.

### Fase 2 — Registro y contrato de datos
Definir registro central, identificadores estables, conectores, estados, formatos y esquema JSON. Documentar fuentes habilitadas, deshabilitadas y fallidas.
Entregable: registro y JSON Schema. Aceptación: validación automática.

### Fase 3 — Conectores
Crear interfaz común. Implementar primero fuentes documentadas y accesibles. Añadir timeout, reintentos acotados, concurrencia limitada y manejo de errores. Conservar respuesta original sin secretos.
Entregable: conectores y pruebas unitarias. Aceptación: todos devuelven el contrato común.

### Fase 4 — Génesis y esquema de bloques
Definir identidad de cadena, versión de protocolo, esquema, secuencia, ciclos, política de fallos y canonicalización.
Entregable: Bloque Génesis y esquemas. Aceptación: ejemplos válidos e inválidos probados.

### Fase 5 — Motor de bloques
Implementar colector, normalizador, validador, generador, hash manager y chain manager. Construir desde plantilla, calcular hash canónico, guardar atómicamente y actualizar índice.
Entregable: motor integrado. Aceptación: hashes reproducibles y reintentos sin duplicados.

### Fase 6 — Persistencia Git
Definir nomenclatura y partición por fecha. Manejar conflictos de push sin force push. El índice debe poder reconstruirse desde bloques.
Entregable: persistencia confiable. Aceptación: un push fallido no corrompe índice ni historial.

### Fase 7 — GitHub Actions
Crear workflow principal cada cinco minutos, ejecución manual, verificación de integridad, recuperación y pruebas. Permisos mínimos, concurrencia compartida y acciones fijadas a SHA completos en producción.
Entregable: workflows probados. Aceptación: evidencia de ejecución y bloque persistido.

### Fase 8 — Recuperación y monitoreo
Detectar ciclos esperados sin bloque, registrar incidentes y diferenciar ausencia de observación de ejecución retrasada. Evaluar supervisor externo.
Entregable: detector de huecos y monitoreo. Aceptación: ningún dato histórico se inventa.

### Fase 9 — Validación y producción
Probar fallos de fuentes, red, Git, concurrencia, alteraciones y permisos. Ejecutar período de prueba, revisar logs y aprobar activación.
Entregable: informe de aceptación.

## Dependencias
No activar el workflow de producción antes de aprobar contrato de datos, conectores mínimos, generador, integridad y persistencia. La investigación puede continuar mientras se diseña el esquema.

## Prioridades
P0: fuentes, conectores, registro, Génesis, esquemas, motor, hashes, persistencia y workflow principal.
P1: recuperación, alertas, protección de rama y pruebas de resiliencia.
P2: más fuentes, supervisor externo, firmas, anclajes y archivado.

## Riesgos
| Riesgo | Mitigación |
|---|---|
| Cron retrasado u omitido | Detector de huecos y supervisor |
| Fuente caída | Conectores aislados y timeout |
| Fuentes correlacionadas | Documentar operadores y dependencias |
| Reloj del runner | Separar hora de fuente y consulta |
| Duplicados | Ciclo único e idempotencia |
| Conflicto Git | Concurrencia y reintento seguro |
| Reescritura de historia | Protección, firmas y anclaje externo |
| Crecimiento del repo | Medición y archivado |

## Criterio de finalización
Layer 1 estará terminada cuando genere y persista bloques, documente fuentes y fallos, verifique encadenamiento, detecte huecos y supere pruebas de recuperación. GitHub Actions permite programar cada cinco minutos, pero no garantiza inicio exacto ni disponibilidad absoluta.

## Fuera de alcance
No incluye aplicaciones de usuario, tokens, contratos inteligentes, consenso entre validadores, capas posteriores ni funcionalidades de arquitectura/construcción.