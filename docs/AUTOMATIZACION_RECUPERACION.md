# Automatización, GitHub Actions y recuperación

## Objetivo
Programar la recopilación y generación cada cinco minutos, persistir bloques y detectar fallos. Es una frecuencia objetivo, no una garantía de ejecución exacta.

## Workflows previstos
| Workflow | Disparador | Función |
|---|---|---|
| time_chain.yml | cron cada 5 min y manual | Recopilar, validar, generar, verificar y guardar |
| recovery.yml | cron periódico y manual | Detectar ciclos sin bloque y registrar huecos |
| integrity.yml | cron, push y manual | Verificar Génesis, hashes, secuencia e índice |
| tests.yml | pull_request y push | Lint, pruebas unitarias e integración |

Los workflows que escriben deben compartir una estrategia de concurrencia y un único escritor lógico.

## Flujo del generador
1. Checkout con historial necesario.
2. Configurar Python y dependencias fijadas.
3. Validar configuración y registro.
4. Ejecutar conectores con límites.
5. Normalizar y validar.
6. Calcular ciclo e idempotencia.
7. Leer último bloque confirmado.
8. Construir bloque desde esquema.
9. Calcular hash canónico.
10. Verificar cadena.
11. Escribir archivo temporal y renombrar.
12. Actualizar índice/estado.
13. Confirmar cambios.
14. Ante conflicto remoto, actualizar y reintentar de forma segura; nunca force push.

## Programación y límites
Cron recomendado: */5 * * * *. GitHub Actions puede retrasar u omitir ejecuciones; los workflows programados operan desde la rama predeterminada. Revisar límites de minutos, concurrencia, inactividad del repositorio y disponibilidad de runners. No prometer ejecución exacta ni disponibilidad absoluta.

## Permisos y secretos
Definir permissions explícitos. Solo el job escritor recibe contents: write; los demás usan contents: read. Usar GITHUB_TOKEN cuando alcance. Tokens adicionales deben ser secretos de Actions, alcance mínimo y rotación. Nunca escribir secretos en JSON, logs o commits. Proteger rama y cambios a workflows.

## Concurrencia e idempotencia
Usar concurrency.group común y cancel-in-progress false para procesos escritores. Clave única por ciclo. Comprobar existencia antes de guardar. Tras conflicto, reconstruir desde remoto. La concurrencia de Actions no sustituye protección ante ediciones manuales.

## Recuperación
Comparar ciclos esperados con bloques confirmados. Registrar cycle_id, missing_observation, hora de detección, evidencia de ejecución fallida o ausencia de datos y run ID cuando exista. Una consulta posterior es una nueva observación con su hora real; nunca reconstruir datos que no fueron capturados.

## Supervisor externo
En fase posterior, un servicio independiente consulta GitHub Actions y el último bloque, detecta retrasos y puede solicitar ejecución mediante API. Usar credenciales limitadas y auditoría. El supervisor también puede fallar; configurar alertas.

## Integridad
El verificador debe ser de solo lectura. Ante discrepancia, fallar visiblemente, conservar logs, alertar y no reescribir historia.

## Despliegue
1. Pruebas locales.
2. Workflow manual en rama de desarrollo.
3. Persistencia en entorno de ensayo.
4. Validación de recuperación e integridad.
5. Revisión de permisos y SHA de acciones.
6. Activación en rama predeterminada.
7. Período inicial de supervisión.

## Métricas
Medir runs iniciados/completados, retraso, bloques generados, fuentes exitosas/fallidas, errores de push, ciclos pendientes, duración y tamaño del repositorio.