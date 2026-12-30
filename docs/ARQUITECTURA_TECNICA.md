# Arquitectura técnica — Time Chain Layer 1

## Flujo lógico
~~~text
source_registry
  -> connectors
  -> collector
  -> normalizer
  -> validator
  -> block builder
  -> canonical JSON + SHA-256
  -> atomic persistence + index
  -> chain verifier
  -> Git commit/push
~~~

## Responsabilidades
| Componente | Responsabilidad |
|---|---|
| Source registry | Configuración de fuentes |
| Connector | Consulta protocolo o servicio |
| Collector | Coordina consultas y tiempos |
| Normalizer | Convierte formatos conservando semántica |
| Validator | Aplica reglas y esquemas |
| Block builder | Construye bloque desde plantilla |
| Hash manager | Canonicaliza y calcula hash |
| Chain manager | Secuencia, índice y continuidad |
| Recovery | Detecta huecos y registra incidentes |
| Monitoring | Salud, fallos y métricas |

## Contrato de salida de un conector
Cada resultado debe incluir source_id, versión de conector, protocolo, endpoint/servidor, instante informado por la fuente, inicio y fin de consulta, escala temporal, estado, respuesta original o digest seguro, datos normalizados, incertidumbre y método cuando estén justificados, código de error y mensaje seguro.

Estados recomendados: success, timeout, unavailable, invalid_response, not_queried y error.

## Reglas temporales
- Timestamps con offset explícito y normalización UTC.
- Diferenciar instante de fuente y momento de consulta.
- Conservar escala original si no es UTC.
- Medir duración con reloj monotónico.
- Documentar leap seconds, smear y conversiones cuando apliquen.
- No asumir independencia de servidores por tener hostnames distintos.

## Ciclos e idempotencia
Definir un ciclo lógico estable de cinco minutos y guardar también el instante real de ejecución. Si el ciclo ya fue confirmado, el reintento no crea otro bloque. Si la ejecución es tardía, registrar retraso real. Tras conflicto de Git, reconstruir desde el último estado remoto.

## Persistencia propuesta
~~~text
chain time/
  genesis_block.json
  blocks/
    YYYY/
      MM/
        BLOCK_<sequence>_<cycle-id>.json
  chain_index.json
  chain_status.json
~~~
La partición por año/mes reduce directorios excesivamente grandes. Escribir en archivo temporal y renombrar atómicamente. El índice debe poder reconstruirse desde los bloques.

## Índice y estado
El índice registra secuencia, identificador, ruta, hash y hash previo. El estado operativo conserva última ejecución, último bloque, ciclo procesado, huecos y estado de workflow. Los datos operativos no modifican bloques históricos.

## Escala de almacenamiento
Un bloque cada cinco minutos equivale a 288 diarios, 8.640 en 30 días y 105.120 en 365 días. Medir tamaño promedio, checkout, push, tamaño de índice y límites del repositorio. Definir archivado externo y publicación de checkpoints antes de que el historial crezca demasiado.