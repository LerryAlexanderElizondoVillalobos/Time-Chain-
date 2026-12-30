# TIME CHAIN

**Layer 1 — Infraestructura de recopilación temporal, generación de bloques y registro verificable.**

Time Chain consulta fuentes NTP públicas habilitadas, registra las respuestas y metadatos de cada consulta, genera bloques JSON y enlaza sus hashes mediante SHA-256 sobre JSON canonicalizado con RFC 8785 (JCS). GitHub Actions ejecuta el ciclo de generación, supervisa retrasos y solicita la publicación del explorador de GitHub Pages.

> **Estado y alcance:** este README describe el código y los workflows presentes en el repositorio en la fecha de esta actualización. La programación y el mecanismo de recuperación están configurados, pero no garantizan ejecuciones puntuales. Mempool Calendar es una fase futura y todavía no forma parte del generador actual.

## Índice

- [1. Qué hace Time Chain](#1-qué-hace-time-chain)
- [2. Arquitectura](#2-arquitectura)
- [3. Fuentes de tiempo](#3-fuentes-de-tiempo)
- [4. Cómo se genera un bloque](#4-cómo-se-genera-un-bloque)
- [5. Estructura e integridad](#5-estructura-e-integridad)
- [6. Automatización y recuperación](#6-automatización-y-recuperación)
- [7. Explorador y GitHub Pages](#7-explorador-y-github-pages)
- [8. Mempool Calendar — fase futura](#8-mempool-calendar--fase-futura)
- [9. Ejecución manual](#9-ejecución-manual)
- [10. Seguridad y límites](#10-seguridad-y-límites)
- [11. Documentación](#11-documentación)

## 1. Qué hace Time Chain

Cada ejecución intenta consultar endpoints NTP habilitados, conserva el resultado de cada consulta, valida un documento JSON y lo enlaza criptográficamente con el bloque anterior.

1. Lee el machote JSON, el registro de fuentes y el JSON Schema.
2. Selecciona fuentes habilitadas cuyo protocolo sea NTP.
3. Consulta sus endpoints UDP y conserva resultados.
4. Rechaza respuestas NTP inválidas o servidores no sincronizados.
5. Si al menos una fuente responde válidamente, construye y valida un bloque.
6. Calcula el hash del bloque y enlaza el bloque nuevo con el hash anterior.
7. Escribe el bloque en el repositorio.
8. El workflow actualiza el estado, hace commit y solicita el despliegue del explorador.

Un bloque puede tener estado complete o partial. Si ninguna fuente NTP habilitada devuelve una respuesta válida, el generador se detiene y no crea un bloque vacío.

## 2. Arquitectura

| Componente | Responsabilidad |
|---|---|
| time_sources/source_registry.json | Catálogo de fuentes, endpoints, protocolo y habilitación |
| chain time/block_template.json | Machote común de los bloques |
| schemas/block_schema.json | Contrato JSON Schema Draft 2020-12 |
| block_engine/generate_block.py | Consulta NTP, construye, valida y guarda un bloque |
| chain time/blocks/ | Archivos JSON de bloques generados |
| chain time/chain_status.json | Último bloque conocido, conteo y siguiente slot nominal |
| monitoring/schedule_status.py | Actualiza heartbeat y estado de programación |
| .github/workflows/build-one-block.yml | Generador programado, manual y handoff |
| .github/workflows/time-chain-watchdog.yml | Detecta retrasos y solicita recuperación |
| .github/workflows/deploy-explorer.yml | Publica docs/ en GitHub Pages |
| docs/ | Documentación y archivos del explorador |

La tabla identifica rutas relevantes presentes en el repositorio; no implica que todos los módulos de arquitecturas conceptuales anteriores ya existan.

## 3. Fuentes de tiempo

El generador actual consulta NTP sobre UDP. No consulta automáticamente todas las categorías de fuentes mencionadas en ideas anteriores. Solo procesa entradas del registro que cumplan ambas condiciones:

- enabled: true
- El campo protocol comienza por NTP.

Para cada endpoint registra, cuando la respuesta es válida, identificador y nombre, operador, categoría, endpoint, hora real de consulta, timestamp reportado por el servidor, RTT, offset estimado, stratum, leap indicator y SHA-256 del paquete recibido. Los errores incluyen código y mensaje.

El reloj del runner de GitHub Actions se utiliza como referencia local para estimar el offset. RTT y offset son mediciones de red/host y no equivalen a una certificación metrológica de exactitud. NTP es un protocolo de sincronización; UTC es una escala de tiempo. No se debe afirmar que se consultó una fuente si la ejecución no la consultó realmente.

## 4. Cómo se genera un bloque

Punto de entrada: block_engine/generate_block.py.

1. **Lectura:** carga plantilla, registro y esquema.
2. **Selección:** reúne endpoints NTP habilitados.
3. **Historial:** identifica el bloque anterior y obtiene hash y secuencia.
4. **Consulta:** envía una solicitud NTP con timeout; valida tamaño, modo, timestamp de origen y stratum.
5. **Resultados:** cada endpoint queda como success o failed.
6. **No-fabricación:** si no hay respuesta válida, finaliza con error y no escribe bloque.
7. **Construcción:** asigna secuencia, ID, tiempos, entorno y resultados.
8. **Validación:** valida el objeto con schemas/block_schema.json.
9. **Hash:** calcula SHA-256 sobre la representación RFC 8785/JCS con chain_integrity.block_hash temporalmente en null.
10. **Persistencia:** escribe el JSON en chain time/blocks/.

El generador ejecuta un solo ciclo. La programación y los reintentos pertenecen a GitHub Actions.

## 5. Estructura e integridad

El esquema oficial está en schemas/block_schema.json y el machote en chain time/block_template.json. Los grupos principales son:

- chain: identidad de cadena y versiones.
- block: ID, secuencia, ciclo y slot programado si se conoce.
- collection: inicio, fin, creación, intervalo nominal, duración, entorno y referencia del reloj.
- time_sources: observaciones individuales.
- collection_status: complete, partial o no_valid_sources.
- validation: validez del esquema y contadores.
- chain_integrity: hash anterior, algoritmo, canonicalización y hash actual.

### Encadenamiento

El algoritmo es SHA-256 y la canonicalización RFC 8785 (JCS). Para calcular el hash actual, el generador coloca temporalmente block_hash en null, canonicaliza el objeto y calcula SHA-256. El bloque nuevo contiene el hash del bloque anterior.

Un hash enlazado ayuda a detectar cambios cuando se compara con una referencia confiable. No es por sí solo una garantía absoluta contra reescrituras: quien pueda reemplazar toda la historia podría recalcular una cadena nueva. La protección adicional requiere controles de acceso, protección de rama, firmas o anclajes externos.

Los bloques confirmados no deben editarse retroactivamente. Una corrección debe registrarse como un evento nuevo que haga referencia al bloque afectado.

## 6. Automatización y recuperación

### Generador

Archivo: .github/workflows/build-one-block.yml.

- Schedule: 2-59/5 * * * * en UTC, un slot nominal cada cinco minutos desplazado al minuto 2.
- Push filtrado: cambios en rutas específicas de configuración y generador.
- Manual: workflow_dispatch.
- Handoff: después de guardar un bloque, solicita el despliegue del explorador y programa un dispatch del siguiente bloque tras esperar hasta completar aproximadamente cinco minutos.
- Reintentos: hasta tres intentos, con pausas de 15 segundos.
- Concurrencia: grupo time-chain-block-writer, sin cancelar el proceso anterior.
- Permisos: contents: write y actions: write para persistir y solicitar workflows.

El guard del handoff consulta chain_status.json y evita generar demasiado pronto cuando puede calcular la antigüedad del último bloque.

### Heartbeat

monitoring/schedule_status.py actualiza chain time/chain_status.json con el momento real, cron, intervalo, siguiente slot nominal, último bloque y conteo. El siguiente slot es una referencia de calendario, no una promesa de que GitHub iniciará la ejecución en ese instante.

### Watchdog

Archivo: .github/workflows/time-chain-watchdog.yml.

El watchdog se programa con el mismo cron nominal y admite ejecución manual. Lee chain_status.json, considera atrasada la cadena cuando el último bloque supera 420 segundos o no puede determinarse y revisa si ya hay un workflow de generación activo. Si no hay uno activo, solicita un dispatch de build-one-block.yml.

El watchdog puede solicitar recuperación; no puede obligar a GitHub a ejecutar una tarea ni sustituir supervisión externa. Un fallo del propio servicio de Actions también puede impedir la recuperación.

### Límites de programación

Los eventos programados pueden retrasarse o no ejecutarse exactamente en el minuto previsto. Por eso Time Chain registra tiempos reales, mantiene un heartbeat y tiene un watchdog. La cuenta regresiva del próximo slot es nominal, no una garantía de ejecución exacta. Revisar ejecuciones reales en Actions y chain_status.json.

## 7. Explorador y GitHub Pages

El workflow .github/workflows/deploy-explorer.yml se activa por cambios en docs/**, cambios en bloques o ejecución manual. Configura GitHub Pages, empaqueta docs/ y publica el sitio.

El generador también solicita explícitamente el workflow de despliegue después de confirmar un bloque, ya que un push realizado con GITHUB_TOKEN no necesariamente inicia otros workflows mediante el evento push.

El explorador es la capa de consulta visual. La generación y la integridad de los bloques no dependen de que el despliegue visual haya terminado.

## 8. Mempool Calendar — fase futura

Mempool Calendar es una ampliación planificada, no implementada en el generador actual. Su objetivo es ofrecer una ventana de escritura donde el usuario pueda redactar o pegar información, adjuntar archivos y asignar cada entrada al siguiente bloque, a un número de bloque o a una fecha futura.

Flujo previsto:
1. La ventana crea una entrada pendiente con ID único.
2. Se guardan contenido o referencia, metadatos, fecha de recepción y destino.
3. Un validador comprueba que la entrada está completa y que el destino es válido.
4. La entrada espera hasta que exista el bloque destino.
5. El generador futuro incorpora al bloque ID, hash, metadatos mínimos y referencia durable.
6. Tras verificar commit y bloque, la entrada pasa a procesada; se conserva historial y no se elimina antes de confirmar.

Los archivos grandes no deberían incrustarse directamente en cada bloque. Se recomienda conservarlos en almacenamiento persistente y registrar hashes y referencias. Un hash permite comprobar integridad, pero no garantiza disponibilidad futura.

La especificación conceptual está en docs/MEMPOOL_CALENDAR.md. No se debe presentar esta función como activa hasta implementar el editor, persistencia, consumidor, esquema y pruebas.

## 9. Ejecución manual

Requisitos: Python 3.12, dependencias de requirements.txt, al menos un endpoint NTP habilitado y accesible por UDP/123.

Desde la raíz del repositorio:

    python -m pip install -r requirements.txt
    python block_engine/generate_block.py

El comando genera un solo bloque si al menos una fuente habilitada responde válidamente. La conectividad UDP depende de la red local.

Desde GitHub:
1. Abrir Actions.
2. Seleccionar Build one Time Chain block.
3. Usar Run workflow para una ejecución manual normal.
4. Revisar consulta, validación, commit y dispatch.
5. Confirmar archivo nuevo en chain time/blocks/ y actualización de chain_status.json.
6. Revisar que Deploy Time Chain Explorer finalice correctamente.

No usar el input interno chain_handoff como sustituto de la ejecución manual normal.

## 10. Seguridad y límites

- No guardar tokens, claves ni secretos en bloques, archivos versionados o logs.
- Mantener permisos mínimos y proteger main.
- Revisar y actualizar de forma controlada las versiones de acciones de terceros.
- Evitar escritores concurrentes y no usar force-push para resolver conflictos.
- No crear bloques sin datos NTP válidos.
- Distinguir observación de fuente, consulta y creación del archivo.
- No convertir una consulta tardía en una observación histórica.
- Registrar fallos e intervalos sin observación; no inventar datos.
- Verificar hashes antes de considerar confiable una secuencia.
- Confirmar la operación mediante ejecuciones reales, commits y estado publicado; un YAML por sí solo no prueba que el cron se ejecutó.

## 11. Documentación

- [Arquitectura y funcionamiento detallado](docs/ARQUITECTURA_Y_FUNCIONAMIENTO.md)
- [Automatización, watchdog y recuperación](docs/AUTOMATIZACION_RECUPERACION.md)
- [Génesis, esquema y formato de bloques](docs/FORMATO_BLOQUES_Y_GENESIS.md)
- [Especificación futura de Mempool Calendar](docs/MEMPOOL_CALENDAR.md)
- [Workflow del generador](.github/workflows/build-one-block.yml)
- [Workflow del watchdog](.github/workflows/time-chain-watchdog.yml)
- [Workflow de GitHub Pages](.github/workflows/deploy-explorer.yml)

---

**Protocolo:** TIME_CHAIN  
**Esquema:** 1.0.0  
**Intervalo nominal:** 300 segundos  
**Fuente implementada actualmente:** NTP/UDP  
**Hash:** SHA-256 sobre RFC 8785/JCS  
**Automatización:** GitHub Actions  
**Mempool Calendar:** planificada, pendiente de implementación
