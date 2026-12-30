# Bloque Génesis y formato de bloques JSON

## Propósito
Definir un contrato estable para el Génesis y todos los bloques posteriores. El generador rellena la misma plantilla en cada ciclo.

## Bloque Génesis
Ruta: chain time/genesis_block.json.
Debe registrar chain_id, nombre y versión de protocolo, versión de esquema, inicialización y procedencia, política de intervalos, algoritmo y canonicalización, hash inicial y snapshot/hash del registro inicial de fuentes. El Génesis se considera inmutable y su hash se conserva también fuera del propio archivo.

## Ejemplo ilustrativo
Los valores siguientes son marcadores, no mediciones reales.
~~~json
{
  "chain_id": "TIME_CHAIN",
  "protocol_version": "0.1.0",
  "schema_version": "1.0.0",
  "block_id": "BLOCK_000001",
  "sequence": 1,
  "cycle_id": "2026-12-29T22:00:00Z",
  "collection": {
    "started_at_utc": "2026-12-29T22:00:02Z",
    "finished_at_utc": "2026-12-29T22:00:04Z",
    "created_at_utc": "2026-12-29T22:00:04Z",
    "scheduled_interval_seconds": 300
  },
  "time_sources": [
    {
      "source_id": "EXAMPLE_SOURCE",
      "connector_version": "0.1.0",
      "protocol": "NTP",
      "status": "success",
      "source_timestamp": "2026-12-29T22:00:03Z",
      "source_time_scale": "UTC",
      "queried_at_utc": "2026-12-29T22:00:02Z",
      "response_time_ms": 35,
      "uncertainty": {
        "value": null,
        "unit": "ms",
        "method": null
      },
      "raw_response_digest": "PLACEHOLDER",
      "error": null
    }
  ],
  "collection_status": "partial",
  "previous_hash": "GENESIS_HASH",
  "hash_algorithm": "SHA-256",
  "block_hash": "CALCULATED_HASH"
}
~~~

## Semántica
- source_timestamp: instante declarado por la fuente.
- queried_at_utc: instante real de consulta.
- started_at_utc y finished_at_utc: ventana de recopilación.
- cycle_id: intervalo lógico, no sustituye el instante real.
- response_time_ms: duración monotónica.
- uncertainty: null si no existe método sustentado.
- collection_status: complete, partial o no_valid_sources.
- previous_hash: hash del bloque previo o referencia al Génesis.
- block_hash: hash del objeto canónico sin el propio campo.

## Estados de fuente
success, timeout, unavailable, invalid_response, not_queried, error.

## Canonicalización
Fijar una regla determinista, recomendación RFC 8785 o implementación equivalente probada. Definir UTF-8, orden de claves, números y Unicode. Construir el objeto sin block_hash, canonicalizar, calcular SHA-256 e insertar el resultado. Verificar con el mismo procedimiento.

## Secuencia y correcciones
Un ciclo lógico solo puede confirmarse una vez. No editar bloques confirmados. Correcciones posteriores deben ser eventos separados que referencien el bloque afectado y expliquen la razón.

## Esquemas
Crear JSON Schema para Génesis, bloque, registro de fuentes, índice y estado. Versionar semánticamente. Cambios incompatibles requieren nueva versión y transición documentada.

## Archivos oficiales del machote y ejemplo

- Machote permanente: [`chain time/block_template.json`](../chain%20time/block_template.json).
- Ejemplo poblado: [`chain time/examples/example_block_000001.json`](../chain%20time/examples/example_block_000001.json).

El machote es el contrato estructural común. Cada bloque ordinario debe conservar exactamente sus grupos y nombres de campos; los valores se completan con los resultados de cada ejecución. Cuando un dato no se conoce, se registra como `null` y se explica mediante el estado o el campo de error correspondiente. No se permite sustituir un dato ausente por una estimación no identificada.

El ejemplo incluido es una captura demostrativa basada en la marca temporal UTC proporcionada por la utilidad de hora de esta sesión. Esa marca no es una consulta NTP externa ni una fuente independiente apta para el consenso. NIST y Cloudflare aparecen explícitamente como `not_queried`: sus valores no se inventan y quedan pendientes de una ejecución real desde GitHub Actions. Por esta razón, el archivo se identifica como ejemplo y no como bloque confirmado de la cadena.

Los campos `block_hash` y `previous_hash` permanecen en `null` en el ejemplo porque todavía no se ha ejecutado el motor de canonicalización y encadenamiento. Un bloque de producción no podrá publicarse como confirmado hasta validar el esquema, calcular SHA-256 sobre JSON canonicalizado (RFC 8785/JCS) y verificar el enlace con el bloque anterior.


## 15. JSON Schema y motor inicial de bloques

- Esquema de validación: `schemas/block_schema.json` (JSON Schema Draft 2020-12).
- Generador de un bloque: `block_engine/generate_block.py`.
- Dependencias fijadas: `requirements.txt` (`jsonschema` y `rfc8785`).
- Workflow manual de generación: `.github/workflows/build-one-block.yml`.

El generador consulta únicamente fuentes NTP con `enabled: true` en el registro. Para cada consulta guarda hora de consulta, hora transmitida por el servidor, RTT, offset estimado respecto al reloj del runner, estrato, LI y SHA-256 del paquete NTP recibido. La medición de offset depende del reloj local del runner y del trayecto de red; no debe interpretarse como exactitud metrológica certificada.

El hash de bloque se calcula con SHA-256 sobre la representación JSON canonicalizada mediante RFC 8785/JCS, sustituyendo temporalmente `chain_integrity.block_hash` por `null`. El hash anterior se incorpora antes del cálculo. Los archivos se escriben secuencialmente en `chain time/blocks/`.

**Protecciones:** el generador se detiene si no hay fuentes NTP aprobadas habilitadas; no crea bloques vacíos. El workflow de construcción es manual y no está programado cada cinco minutos. No activar el schedule hasta que las pruebas de red, validación, encadenamiento, concurrencia y recuperación hayan pasado.
