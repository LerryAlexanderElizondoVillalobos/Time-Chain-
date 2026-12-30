# Pruebas, seguridad y aceptación — Time Chain

## Pruebas unitarias
- Parsing de protocolos y normalización temporal.
- Estados de fuente.
- Canonicalización JSON y SHA-256.
- Cálculo de cycle ID.
- Detección de duplicados y huecos.

## Pruebas de integración
- Varias fuentes en un ciclo.
- Una fuente falla y otras responden.
- Todas las fuentes fallan.
- Timeout, respuesta inválida y fuente deshabilitada.
- Generación, persistencia y reconstrucción de índice.

## Pruebas de resiliencia
- Repetición del mismo ciclo.
- Ejecución retrasada.
- Dos ejecuciones concurrentes.
- Push rechazado por avance remoto.
- Interrupción antes/después de escribir.
- JSON truncado, índice corrupto y Génesis modificado.
- Bloque antiguo alterado.
- Workflow no iniciado y hueco temporal.

## Matriz de aceptación
| ID | Prueba | Resultado requerido |
|---|---|---|
| AC-01 | Conector responde | Resultado atribuido y trazable |
| AC-02 | Fuente caída | Fallo registrado; otras continúan |
| AC-03 | Todas fallan | No inventar datos; aplicar política explícita |
| AC-04 | Bloque | JSON pasa esquema |
| AC-05 | Hash | Verificación reproduce hash |
| AC-06 | Encadenamiento | previous_hash coincide |
| AC-07 | Duplicado | No se confirma segundo bloque del ciclo |
| AC-08 | Hueco | Detectado y documentado |
| AC-09 | Recuperación tardía | Hora real conservada |
| AC-10 | Alteración | Verificador falla sin modificar archivo |
| AC-11 | Conflicto Git | Reintento sin force push |
| AC-12 | Workflow | Run y resultado observables |
| AC-13 | Índice | Reconstruible desde bloques |
| AC-14 | Secretos | Ningún secreto en repo o logs |

## Seguridad
- Proteger rama predeterminada.
- Revisar cambios a workflows y código criptográfico.
- Permisos mínimos por job.
- Fijar acciones de terceros a SHA completos.
- Fijar y revisar dependencias Python.
- Activar escaneo de secretos y dependencias.
- Validar todos los datos externos.
- No ejecutar código no confiable con permisos privilegiados.
- No usar force push.
- Mantener exportaciones y checkpoints periódicos.

## Amenazas y límites
Los hashes encadenados no proporcionan consenso distribuido ni impiden reescritura completa por alguien con control de la rama. Evaluar firmas digitales, claves protegidas fuera del runner, checkpoints firmados, almacenamiento WORM y anclajes externos. Un hash tampoco demuestra por sí solo la precisión de una medición: se necesita procedencia y método.

## Checklist de producción
- [ ] Fuentes evaluadas y aprobadas.
- [ ] Registro validado.
- [ ] Conectores probados.
- [ ] Génesis revisado y hash guardado fuera del archivo.
- [ ] Esquemas versionados.
- [ ] Canonicalización probada.
- [ ] Motor idempotente.
- [ ] Índice reconstruible.
- [ ] Persistencia atómica.
- [ ] Workflows con permisos mínimos.
- [ ] Acciones fijadas a SHA.
- [ ] Protección de rama.
- [ ] Pruebas de fallos aprobadas.
- [ ] Supervisión y alertas configuradas.
- [ ] Política de archivado definida.
- [ ] Período de prueba completado.
- [ ] Aprobación de producción documentada.

No declarar Time Chain operativa por la sola existencia de un cron YAML. La aceptación exige evidencia de ejecución, bloques persistidos, fuentes consultadas, integridad comprobada y fallos documentados.