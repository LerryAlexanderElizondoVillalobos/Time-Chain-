# Mempool Calendar — especificación funcional futura

> **Estado: propuesta, no implementada.** El generador actual no lee una carpeta mempool, no ofrece una ventana de escritura y no asigna documentos de usuario a bloques. Este documento registra el diseño para una fase posterior, después de observar la estabilidad de la generación automática.

## 1. Propósito

Mempool Calendar será una bandeja de entrada temporal de información. Desde una ventana de escritura, el usuario podrá redactar o pegar texto, añadir archivos y decidir a qué bloque debe asociarse la entrada. La Mempool conservará cada elemento pendiente hasta que el bloque destino exista y la incorporación se haya confirmado.

No debe confundirse con una mempool tradicional de transacciones financieras: en Time Chain se utilizará el concepto como cola de entradas de información programadas para registro temporal.

## 2. Experiencia de usuario

La interfaz será un editor, no solamente un selector de archivos. Campos funcionales:
- Título opcional.
- Área de escritura para texto libre.
- Adjuntar documentos, imágenes y otros archivos permitidos.
- Fecha/hora de recepción generada por el sistema.
- Selector de destino.
- Vista previa de entrada y estado.
- Acción Guardar en Mempool.

Destinos iniciales:
1. Siguiente bloque disponible.
2. Número de bloque específico.
3. Fecha/hora futura.

La selección por fecha deberá definir zona horaria, conversión a UTC, significado de “bloque correspondiente” y política cuando el slot se retrasa o no se produce. Una fecha pasada no modifica un bloque confirmado: genera una nueva entrada que referencia el período histórico.

## 3. Estados del ciclo de vida

- draft: el usuario todavía edita.
- pending: entrada guardada y esperando asignación/procesamiento.
- assigned: destino de bloque resuelto.
- processing: el generador la está incorporando.
- confirmed: bloque y commit verificados.
- failed: validación o incorporación fallida; requiere revisión.
- cancelled: cancelada antes de confirmarse, conservando auditoría.

No eliminar una entrada hasta confirmar bloque y persistencia del estado. Las operaciones deben ser idempotentes para que un reintento no duplique una entrada.

## 4. Estructura conceptual

Estructura orientativa; no crearla en producción hasta implementar consumidor, pruebas y política de almacenamiento:

    mempool/
      pending/
      assigned/
      processing/
      processed/
      failed/
      metadata/

Cada entrada podría tener un manifiesto JSON con:
- entry_id estable.
- created_at_utc y zona horaria de entrada si aplica.
- content_type, título y texto o referencia al contenido.
- attachments: nombre, tipo, tamaño, hash SHA-256 y ubicación persistente.
- target: next, block number o fecha/hora.
- resolved_block_sequence cuando se asigne.
- status, intentos y registro de eventos.
- confirmed_block_id, hash del bloque y commit que confirman la incorporación.

## 5. Incorporación en un bloque

La propuesta es registrar un manifiesto verificable, no incrustar indiscriminadamente archivos pesados. El bloque podría incluir una sección versionada de entradas de Mempool con ID, hash de contenido, metadatos mínimos y referencia durable.

El contenido original debe permanecer disponible en almacenamiento persistente con controles de acceso. Un hash prueba que el contenido presentado coincide con el digest registrado; no demuestra que el archivo siga disponible ni certifica su veracidad.

Antes de marcar una entrada como confirmada, el sistema debe:
1. Validar destino y manifiesto.
2. Calcular hashes de contenido y adjuntos.
3. Resolver bloque destino sin modificar bloques existentes.
4. Incorporar la entrada de forma determinista.
5. Validar esquema y hash del bloque.
6. Confirmar el commit.
7. Verificar que bloque y commit están disponibles.
8. Cambiar estado a confirmed y conservar trazabilidad.

## 6. Integridad y seguridad

- No sobrescribir bloques confirmados.
- No descartar entradas por errores transitorios.
- No confirmar antes del commit.
- No procesar dos veces el mismo entry_id.
- Validar tamaño, tipo y contenido de adjuntos.
- No ejecutar adjuntos ni tratarlos como instrucciones.
- Definir límites de tamaño y cuota.
- No guardar secretos o datos personales sensibles en repositorios públicos.
- Definir privacidad, acceso, retención y borrado de originales.
- Conservar registro de cambios de estado.
- Proteger operaciones de escritura y rama principal.

## 7. Integración técnica futura

La implementación deberá incorporar:
- Editor web/ventana de escritura en el explorador.
- Mecanismo autenticado para crear entradas.
- Persistencia de texto y adjuntos.
- Validador de manifiestos.
- Resolutor de destino calendario/bloque.
- Consumidor integrado con el generador.
- Actualización transaccional/idempotente de estados.
- Pruebas de reintento, concurrencia, bloque inexistente, fecha retrasada y fallo de commit.

No es suficiente crear una carpeta: el generador actual debe aprender a leer la cola, validar entradas, incluirlas en el esquema del bloque y confirmar estados después del commit.

## 8. Criterios de aceptación

Mempool Calendar no se considerará implementada hasta demostrar:
- Guardado desde la ventana de escritura.
- Persistencia tras recargar la página.
- Adjuntos disponibles e íntegros.
- Asignación correcta a siguiente bloque, número y fecha.
- Incorporación exactamente una vez.
- Verificación del hash de contenido.
- Estado confirmado solo después de commit verificable.
- Recuperación sin pérdida ni duplicación.
- Bloques anteriores inmutables.
- Pruebas de seguridad, límites y privacidad.

## 9. Orden de implementación

1. Observar y estabilizar la generación automática actual.
2. Aprobar esquema de entrada y política de almacenamiento.
3. Implementar persistencia y editor.
4. Implementar asignación temporal y validación.
5. Integrar el consumidor con el generador.
6. Probar idempotencia, concurrencia y recuperación.
7. Publicar la interfaz y documentar el estado real.
