# Automatización, GitHub Actions y recuperación

## Propósito

Time Chain utiliza GitHub Actions para generar bloques, actualizar el estado, solicitar el despliegue del explorador y detectar retrasos. El intervalo nominal es de 300 segundos. No se garantiza que los eventos programados comiencen exactamente en el minuto previsto.

## Workflows presentes

| Archivo | Disparadores | Responsabilidad |
|---|---|---|
| .github/workflows/build-one-block.yml | Cron 2-59/5 * * * *, push filtrado y manual | Consultar NTP, validar y generar un bloque, actualizar estado, commit/push, solicitar Pages y handoff |
| .github/workflows/time-chain-watchdog.yml | Cron 2-59/5 * * * * y manual | Detectar un bloque atrasado y solicitar dispatch del generador |
| .github/workflows/deploy-explorer.yml | Push en docs/** o bloques, cambios al workflow y manual | Publicar docs/ en GitHub Pages |

La existencia del workflow no prueba que una ejecución haya ocurrido. Confirmar cada operación en Actions, commits, archivos de bloque y estado del explorador.

## Flujo del generador

1. Checkout con historial completo.
2. Configurar Python 3.12.
3. Instalar dependencias fijadas.
4. Leer plantilla, registro y JSON Schema.
5. Consultar endpoints NTP habilitados.
6. Rechazar respuestas inválidas y registrar fallos individuales.
7. Detenerse si ninguna fuente devuelve respuesta válida.
8. Construir el bloque, validar esquema y calcular hash canónico.
9. Escribir el archivo en chain time/blocks/.
10. Actualizar chain time/chain_status.json.
11. Hacer commit y push a main.
12. Solicitar despliegue del explorador.
13. Esperar el tiempo restante para completar aproximadamente 300 segundos desde la creación y solicitar el handoff siguiente.

El workflow intenta la generación hasta tres veces, esperando 15 segundos entre intentos fallidos. El handoff comprueba la antigüedad del último bloque para evitar una generación prematura.

## Cron y tiempo nominal

Expresión actual: 2-59/5 * * * * en UTC. Los slots nominales son minutos 2, 7, 12, 17 y así sucesivamente. chain time/chain_status.json registra el próximo slot nominal, no una garantía de inicio.

GitHub puede retrasar o saltar eventos programados. Los workflows schedule se ejecutan desde la rama predeterminada. El sistema debe conservar el tiempo real y nunca representar un slot perdido como si hubiera sido observado.

## Watchdog y recuperación

El watchdog:
1. Lee chain time/chain_status.json.
2. Calcula la antigüedad del último bloque.
3. Considera atrasada la cadena si no puede leer una marca válida o si el último bloque supera 420 segundos.
4. Consulta ejecuciones recientes del generador.
5. Si no hay ejecuciones activas, solicita workflow_dispatch de build-one-block.yml.

El watchdog solicita recuperación; no puede forzar disponibilidad de GitHub Actions ni garantizar que el dispatch termine con éxito.

## Heartbeat

monitoring/schedule_status.py escribe:
- status_updated_at_utc.
- schedule.cron, zona horaria e intervalo.
- next_nominal_slot_utc.
- latest_block con archivo, secuencia, ID, fecha y hash.
- block_count.

El heartbeat se actualiza como parte del workflow escritor después de la generación.

## Permisos y seguridad

El generador declara contents: write y actions: write para confirmar bloques y despachar workflows. El watchdog declara contents: read y actions: write. Pages utiliza permisos de lectura de contenido, escritura de Pages y OIDC.

Mantener GITHUB_TOKEN con alcance mínimo, proteger main, no guardar secretos en archivos versionados y revisar actualizaciones de acciones. No resolver conflictos con force-push.

## Diagnóstico

| Síntoma | Revisar |
|---|---|
| No aparece ejecución schedule | Rama predeterminada, pestaña Actions, cron y estado del repositorio |
| Generador falla | Fuentes NTP habilitadas, conectividad UDP/123, logs y validación |
| No hay commit | Permiso contents: write, cambios staged y conflictos en main |
| No se despacha siguiente bloque | Permiso actions: write, nombre del workflow y logs del handoff |
| Watchdog no recupera | chain_status.json, antigüedad, ejecuciones activas y permisos |
| Pages no refleja cambios | Workflow deploy, artifact docs/, environment GitHub Pages y URL |

## Criterios de confirmación

- Ejecución real y exitosa del generador.
- Nuevo JSON en chain time/blocks/.
- Hash actual y enlace anterior coherentes.
- Commit visible en main.
- Estado actualizado en chain_status.json.
- Handoff o siguiente ejecución comprobados.
- Watchdog probado en condiciones controladas.
- Despliegue Pages completado.

Un ciclo no observado debe identificarse como intervalo faltante. Una consulta posterior conserva su timestamp real y no rellena falsamente el pasado.

## Referencias

- Generador: .github/workflows/build-one-block.yml
- Watchdog: .github/workflows/time-chain-watchdog.yml
- Pages: .github/workflows/deploy-explorer.yml
- Heartbeat: monitoring/schedule_status.py
- Generador Python: block_engine/generate_block.py
