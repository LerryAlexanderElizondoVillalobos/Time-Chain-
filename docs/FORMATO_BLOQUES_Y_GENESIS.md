# Bloque Génesis y formato de bloques JSON

## Propósito

Definir el contrato de datos que utiliza el generador actual. El machote y el esquema deben evolucionar juntos y cada bloque debe validarse antes de escribirse.

## Archivos oficiales

- Machote: chain time/block_template.json.
- JSON Schema: schemas/block_schema.json (Draft 2020-12).
- Generador: block_engine/generate_block.py.

Los ejemplos ilustrativos no deben confundirse con bloques confirmados.

## Bloque Génesis

El Génesis representa el punto inicial de confianza de la cadena. La documentación de protocolo prevé que identifique cadena, versión de protocolo y esquema, política de tiempo, algoritmo de hash y estado inicial de fuentes. La existencia y el contenido de un archivo Génesis deben comprobarse en el repositorio antes de afirmar que está inicializado o verificado. No se debe inventar un hash Génesis.

El generador actual lee los bloques JSON presentes en chain time/blocks/ para determinar el bloque anterior. Si no encuentra bloques, comienza la secuencia en cero y previous_hash queda en null. Por tanto, la inicialización del Génesis como ancla externa requiere un paso explícito y verificación independiente.

## Estructura del bloque actual

El esquema exige estos grupos:

- chain: chain_id, protocol_version, schema_version.
- block: block_id, sequence, cycle_id, scheduled_at_utc.
- collection: started_at_utc, finished_at_utc, created_at_utc, scheduled_interval_seconds, duration_ms, execution_environment, clock_reference.
- time_sources: un objeto por endpoint, con identidad, protocolo, endpoint, estado, tiempos, métricas NTP, digest del paquete y error.
- collection_status: complete, partial o no_valid_sources.
- validation: validez del esquema, contadores y hora de validación.
- chain_integrity: previous_hash, hash_algorithm, canonicalization, block_hash.

Los nombres y tipos definitivos están en schemas/block_schema.json; ese archivo prevalece sobre ejemplos antiguos que describan otro formato.

## Semántica temporal

- queried_at_utc: instante real en que el generador consulta el endpoint.
- source_timestamp_utc: timestamp de transmisión reportado por la respuesta NTP.
- started_at_utc y finished_at_utc: límites reales de recopilación.
- created_at_utc: instante de creación del registro.
- cycle_id: identificador temporal basado en el inicio real del ciclo.
- scheduled_at_utc: puede ser null; no se debe inventar el instante programado.

El reloj del runner se utiliza como referencia local para estimar offset. RTT y offset dependen de red y reloj local; no son certificación metrológica.

## Estados

Cada endpoint queda como success, failed o not_queried según el esquema actual. Los errores se registran con tipo y mensaje cuando están disponibles.

El bloque es:
- complete: todos los endpoints consultados tuvieron éxito.
- partial: al menos uno tuvo éxito y otro falló.
- No se escribe un bloque cuando ninguna fuente NTP válida responde.

## Canonicalización y hash

- Algoritmo: SHA-256.
- Canonicalización: RFC 8785 (JCS).
- Antes de calcular, el generador establece chain_integrity.block_hash en null.
- previous_hash contiene el hash del bloque anterior, si existe.
- El hash calculado se escribe en chain_integrity.block_hash.

La verificación independiente debe canonicalizar el mismo objeto y comparar el digest. Un hash encadenado no evita por sí solo una reescritura completa de la historia por un actor con acceso de escritura.

## Secuencia y correcciones

Los bloques confirmados deben tratarse como inmutables. Una corrección o anotación posterior debe ser una nueva entrada que haga referencia al bloque afectado. No editar archivos históricos para ocultar o reemplazar una observación.

## Evolución del esquema

Cualquier cambio requiere:
1. Actualizar JSON Schema.
2. Actualizar machote.
3. Actualizar generador y pruebas.
4. Documentar compatibilidad y versión.
5. Validar ejemplos y bloques de prueba antes de desplegar.

Las entradas de Mempool Calendar no forman parte del esquema actual. Su modelo se define como propuesta en MEMPOOL_CALENDAR.md.
