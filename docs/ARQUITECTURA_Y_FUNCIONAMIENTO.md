# Arquitectura y funcionamiento detallado de Time Chain

Este documento explica el comportamiento implementado en el repositorio. Las funciones futuras se identifican expresamente como propuestas.

## 1. Visión general

Time Chain es una cadena de registros temporales. En cada ciclo intenta consultar varios endpoints NTP habilitados, conserva el resultado de cada consulta, valida un documento JSON y lo enlaza criptográficamente con el bloque anterior.

Flujo:

    Registro de fuentes NTP
             |
             v
    Generador Python de un bloque
             |
             +--> Consultas NTP/UDP --> Respuestas y errores
             |
             v
    Construcción desde machote JSON
             |
             v
    Validación JSON Schema
             |
             v
    Canonicalización RFC 8785 + SHA-256
             |
             v
    Archivo del bloque + hash anterior
             |
             v
    Commit en main y actualización de estado
             |
             +--> Despliegue del explorador
             +--> Handoff del siguiente ciclo
             ^
             |
        Watchdog de recuperación

## 2. Catálogo de fuentes

Ruta: time_sources/source_registry.json.

El generador selecciona únicamente entradas con enabled: true y protocolo cuyo nombre comienza por NTP. Cada fuente puede declarar uno o más endpoints. Las consultas se realizan por UDP, usando el puerto configurado (por defecto 123), timeout y una pausa breve entre endpoints.

## 3. Protocolo NTP

El generador prepara una solicitud NTP de 48 bytes, incluye el timestamp de origen y envía el paquete al endpoint. Al recibir respuesta valida longitud, modo esperado, coincidencia del timestamp de origen y stratum dentro del rango sincronizado aceptado.

Interpreta los timestamps de recepción y transmisión del servidor. Calcula RTT con reloj monotónico y offset estimado comparando timestamps del servidor con el reloj del runner.

El offset depende del reloj local, latencia y asimetría de red. No es una medición metrológica certificada. El paquete recibido se resume mediante SHA-256; el paquete bruto no se incluye en el bloque.

Los errores se registran por endpoint. Una fuente fallida no impide consultar las siguientes. Si ninguna respuesta es válida, el proceso termina sin escribir bloque.

## 4. Construcción del bloque

El generador carga:
- chain time/block_template.json
- time_sources/source_registry.json
- schemas/block_schema.json

Lee los archivos de bloques existentes, identifica el último por orden de nombre y obtiene secuencia y hash anterior. El nuevo bloque recibe la secuencia siguiente e ID único.

Los tiempos se guardan en UTC y se distinguen:
- queried_at_utc: instante de consulta del endpoint.
- source_timestamp_utc: instante declarado por el servidor NTP.
- started_at_utc y finished_at_utc: ventana real de recopilación.
- created_at_utc: momento de creación del registro.

El estado global es complete cuando todos los endpoints consultados tuvieron éxito y partial cuando solo algunos respondieron. La ausencia total de respuestas válidas bloquea la creación.

## 5. Validación y hash

El contrato está en schemas/block_schema.json (JSON Schema Draft 2020-12). La validación comprueba campos obligatorios, tipos y formatos.

El hash usa:
- SHA-256.
- RFC 8785 (JSON Canonicalization Scheme).
- chain_integrity.block_hash establecido temporalmente en null durante el cálculo.

El campo previous_hash contiene el hash del bloque anterior. El bloque se escribe bajo chain time/blocks/ con secuencia y block ID.

El encadenamiento detecta cambios si se contrasta con una referencia confiable. No protege por sí solo contra un actor que reescriba todos los bloques y recalcule hashes. Se recomiendan protección de rama, revisión de cambios, firmas o anclajes externos.

## 6. Automatización del ciclo

### Generador

Archivo: .github/workflows/build-one-block.yml.

Disparadores:
- Cron 2-59/5 * * * * (UTC).
- Push en rutas específicas de configuración y generador.
- Ejecución manual (workflow_dispatch).

El job:
1. Hace checkout con historial completo.
2. Configura Python 3.12.
3. Instala requirements.txt.
4. Intenta generar hasta tres veces, con 15 segundos entre fallos.
5. Actualiza el estado/heartbeat.
6. Añade los bloques nuevos y chain_status.json.
7. Falla si no existe cambio que commitear.
8. Hace commit y push a main.
9. Solicita el workflow de despliegue del explorador.
10. Espera el tiempo restante aproximado para completar 300 segundos desde la creación y solicita el siguiente handoff interno.

El handoff tiene una comprobación de antigüedad para no generar demasiado pronto. Schedule y ejecución manual permanecen como puntos de entrada.

### Heartbeat

monitoring/schedule_status.py escribe chain time/chain_status.json con instante real de actualización, expresión cron, UTC, intervalo nominal, próximo slot nominal, datos del último bloque y conteo. El próximo slot es una referencia matemática, no una predicción garantizada de inicio de Actions.

### Watchdog

Archivo: .github/workflows/time-chain-watchdog.yml.

El watchdog corre por schedule y manualmente. Lee el estado y calcula la edad del último bloque. Si supera 420 segundos o no hay una marca válida, lista ejecuciones recientes del generador. Si no encuentra ejecución activa, solicita workflow_dispatch de build-one-block.yml.

El watchdog solicita recuperación; no garantiza disponibilidad de GitHub Actions ni que el dispatch termine correctamente. El propio watchdog también requiere supervisión.

## 7. Despliegue del explorador

Archivo: .github/workflows/deploy-explorer.yml.

Se activa ante cambios en docs/**, bloques o el workflow, y también manualmente. Configura GitHub Pages y publica el contenido del directorio docs/.

El generador solicita el despliegue explícitamente porque un push con el token automático de Actions no necesariamente dispara workflows posteriores mediante evento push.

## 8. Comprobar una ejecución real

1. Confirmar una ejecución real y exitosa de Build one Time Chain block.
2. Revisar que los pasos de consulta NTP y generación terminen correctamente.
3. Confirmar archivo nuevo en chain time/blocks/.
4. Verificar secuencia y previous_hash.
5. Confirmar actualización de chain_status.json.
6. Confirmar commit en main.
7. Revisar que Deploy Time Chain Explorer termine correctamente y Pages muestre el contenido.

Una definición cron en YAML sin ejecución real solo prueba que existe una programación declarada.

## 9. Limitaciones operativas

- GitHub Actions no promete puntualidad exacta de cron; puede retrasar u omitir ejecuciones.
- Un runner hospedado no es un reloj atómico ni un receptor GNSS.
- NTP sobre Internet tiene latencia y posibles asimetrías.
- El hash prueba integridad del contenido, no la verdad de la fuente ni la disponibilidad futura de archivos.
- Watchdog y handoff también dependen de Actions y permisos.
- Los datos que nunca se consultaron no pueden reconstruirse retroactivamente como observaciones contemporáneas.

## 10. Funciones futuras

Mempool Calendar, editor de escritura, adjuntos, asignación por fecha o bloque y consumo de entradas pendientes no forman parte del generador descrito. Se especifican en MEMPOOL_CALENDAR.md y solo deberán marcarse como implementados después de añadir código, pruebas e integración funcional.
