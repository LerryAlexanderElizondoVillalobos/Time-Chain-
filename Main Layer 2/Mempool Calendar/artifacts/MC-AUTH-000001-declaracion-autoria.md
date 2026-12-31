# Declaración de autoría original

**Identificador de expediente:** MC-AUTH-000001  
**Autor declarado:** LAEV  
**Título de la obra:** Metodología Mempool Calendar y arquitectura operativa de registro temporal Main Layer 2  
**Versión:** 1.0  
**Fecha de preparación:** 2026-12-31  
**Estado:** Declaración preparada para revisión y firma del autor; timestamping pendiente.

## 1. Declaración

Yo, identificado en este expediente con el seudónimo o nombre de autor **LAEV**, declaro que reivindico la autoría intelectual de la propuesta metodológica descrita en este documento, según las ideas y especificaciones que he definido para organizar la recepción, clasificación, trazabilidad, timestamping y registro por bloques de solicitudes y archivos digitales.

Esta declaración documenta la propuesta conceptual desarrollada en torno a **Mempool Calendar**, **Time Chain Layer 1**, **Main Layer 2** y el archivo de certificaciones **hashpaper**. Se limita a los elementos de diseño y funcionamiento descritos a continuación; no reclama la autoría de código preexistente de terceros, de componentes de GitHub, de software de OpenAI ni de implementaciones que no hayan sido creadas por el autor.

## 2. Descripción de la obra declarada

La metodología propone un flujo documental y temporal con los siguientes componentes:

1. **Mempool Calendar:** punto de recepción y organización de solicitudes y archivos destinados a su procesamiento. Cada elemento conserva su referencia de origen, estado y trazabilidad.
2. **Time Chain Layer 1:** capa temporal de referencia que debe registrar el hash del archivo o artefacto y proporcionar una referencia de bloque y evidencia temporal verificable.
3. **Main Layer 2:** capa de registro que agrupa eventos elegibles en bloques independientes, manteniendo la referencia al registro temporal de Layer 1.
4. **Ciclo de bloques Layer 2:** propuesta de ciclos de diez minutos, con una ventana inicial de cinco minutos para recibir y preparar elementos y un cierre que congela el conjunto elegible antes de finalizar el bloque.
5. **Manifiesto de bloques:** índice acumulativo que conserva la identificación y el hash de cada bloque cerrado, sin sustituir el contenido íntegro del bloque.
6. **Hashpaper:** expediente documental por artefacto que conserva el archivo original y una certificación con su hash, evidencia de timestamping de Layer 1 y referencia al bloque de Layer 2, una vez que esas pruebas existan y hayan sido verificadas.

## 3. Alcance de la declaración

La obra declarada es la organización conceptual, el flujo de procesamiento y las reglas de trazabilidad descritas en este documento. Los nombres de capas y carpetas se usan para identificar la arquitectura propuesta dentro del proyecto Time Chain.

La declaración no afirma por sí sola que:
- el archivo haya recibido ya un timestamp válido de Layer 1;
- exista una prueba criptográfica de inclusión en un bloque de Layer 2;
- el sistema haya superado una auditoría independiente;
- se haya determinado legalmente la titularidad o exclusividad de derechos.

## 4. Huella de integridad y registro

El archivo digital de esta declaración debe conservarse sin modificaciones. Su huella SHA-256 se calculará sobre los bytes exactos del archivo y se incorporará a la solicitud de timestamping.

- **SHA-256 del archivo:** se registra en el evento de ingreso asociado a este expediente.
- **Referencia de Time Chain Layer 1:** pendiente de emisión y verificación.
- **Bloque Main Layer 2:** pendiente de inclusión y confirmación.
- **Hashpaper:** pendiente de completar hasta contar con la evidencia de Layer 1 y el bloque de Layer 2 confirmados.

## 5. Confirmación del autor

Esta declaración se prepara para que el autor declarado la revise y, si está de acuerdo, la adopte y firme. La preparación automatizada del documento no sustituye la firma, identificación ni validación de identidad del autor.

**Autor declarado:** LAEV  
**Firma del autor:** __________________________________  
**Fecha de aceptación/firma:** _________________________

---

**Nota de trazabilidad:** el momento de recepción del archivo en el repositorio, el momento de su timestamping por Layer 1 y el momento de su inclusión en Layer 2 son eventos distintos. Deben registrarse por separado y no deben presentarse como equivalentes.
