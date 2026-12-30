# TIME CHAIN

**Layer 1 — Infraestructura de recopilación y registro de referencias temporales**

Time Chain es una infraestructura para consultar múltiples fuentes de tiempo, conservar sus respuestas con trazabilidad y generar bloques JSON enlazados criptográficamente. La frecuencia objetivo de generación es cada cinco minutos, mediante GitHub Actions.

> **Estado:** especificación y desarrollo inicial. La automatización descrita aquí es el objetivo del proyecto; cada componente se considerará operativo únicamente después de implementarse y superar sus pruebas.

## 1. Objetivo

Time Chain busca:

1. Mantener un catálogo extensible de fuentes temporales.
2. Consultar automáticamente las fuentes habilitadas.
3. Registrar respuestas, origen, momento de consulta, estado y metadatos de calidad disponibles.
4. Normalizar los datos sin confundir escalas temporales, protocolos o tipos de fuente.
5. Insertar los resultados en un esquema JSON común.
6. Generar bloques históricos enlazados mediante hashes.
7. Automatizar el ciclo con GitHub Actions, con una programación objetivo de cinco minutos.
8. Detectar fallos, intervalos sin observación y alteraciones de integridad.

## 2. Orden de implementación

La automatización periódica no debe activarse hasta validar las consultas y el formato de los bloques.

1. Investigar y documentar fuentes, protocolos, límites y condiciones de acceso.
2. Implementar conectores independientes para cada fuente o protocolo.
3. Probar la recopilación, respuestas, latencia y manejo de errores.
4. Crear el registro central de fuentes.
5. Definir el Bloque Génesis y los esquemas JSON.
6. Implementar el motor de normalización, validación, generación y encadenamiento.
7. Implementar recuperación, monitoreo y pruebas de integridad.
8. Activar y supervisar los workflows de GitHub Actions.

## 3. Fuentes temporales

Se investigarán fuentes de distintas categorías, priorizando diversidad, independencia, documentación y acceso automatizable.

| Categoría | Ejemplos por investigar | Método de acceso posible |
|---|---|---|
| Institutos nacionales de metrología | NIST, USNO, PTB, NPL y otros | NTP, servicios web o publicaciones oficiales |
| Infraestructura NTP | NTP Pool y servidores públicos identificados | Protocolo NTP |
| Servicios de tiempo por Internet | APIs y servicios públicos | HTTPS/API |
| Sistemas GNSS | GPS, Galileo, GLONASS y BeiDou | Receptor GNSS o proveedor intermediario documentado |
| Infraestructura del repositorio | Metadatos de GitHub y ejecuciones | API de GitHub; no equivalen a una referencia UTC independiente |

La lista es inicial: no implica que todos los servicios estén conectados ni que todos permitan acceso directo desde un runner de GitHub.

**Distinciones técnicas:** UTC es una escala de tiempo; NTP es un protocolo de sincronización; GPS y otros GNSS son sistemas de navegación que también proporcionan referencias temporales. No deben tratarse como fuentes equivalentes. Un runner hospedado por GitHub no dispone por defecto de un receptor GNSS físico.

Cada fuente deberá documentar su identificador, operador, método de consulta, escala temporal, formato, unidades, límites, condiciones de uso y limitaciones. La precisión o incertidumbre solo se registrará cuando la fuente o el método permitan justificarla.

## 4. Arquitectura objetivo del repositorio

```text
/
├── README.md
├── chain time/
│   ├── genesis_block.json
│   ├── blocks/
│   ├── chain_index.json
│   └── chain_status.json
├── time_sources/
│   ├── ntp/
│   ├── institutional/
│   ├── api/
│   ├── satellite/
│   ├── distributed/
│   └── source_registry.json
├── block_engine/
│   ├── collector.py
│   ├── normalizer.py
│   ├── validator.py
│   ├── generator.py
│   ├── hash_manager.py
│   └── chain_manager.py
├── recovery/
│   ├── gap_detector.py
│   ├── recovery_engine.py
│   └── integrity_check.py
├── monitoring/
│   ├── health_check.py
│   └── execution_report.py
├── schemas/
│   ├── genesis_schema.json
│   ├── block_schema.json
│   └── registry_schema.json
├── tests/
├── config/
│   └── settings.json
├── requirements.txt
└── .github/
    └── workflows/
        ├── time_chain.yml
        ├── recovery.yml
        └── integrity.yml
```

Esta es la estructura objetivo; los módulos y workflows se incorporarán por etapas y no se considerarán funcionales antes de probarse.

## 5. Registro de fuentes

`time_sources/source_registry.json` será el catálogo central. Cada fuente incluirá, como mínimo:

- Identificador estable, nombre, categoría y operador.
- Protocolo y conector correspondiente.
- Dirección o parámetros públicos de consulta, cuando aplique.
- Escala temporal, formato y unidades.
- Estado habilitado/deshabilitado.
- Documentación, límites, requisitos y condiciones de uso.
- Método de interpretación de precisión/incertidumbre, si existe.

Añadir una fuente no deberá exigir modificar el motor central: se implementará y probará su conector y se registrará conforme al esquema.

## 6. Bloque Génesis y bloques ordinarios

El Bloque Génesis establece la identidad y las reglas iniciales de Time Chain. Registrará la versión del protocolo y del esquema, el algoritmo de hash y las referencias iniciales al catálogo de fuentes. Tras inicializarse, se tratará como inmutable; cualquier modificación deberá detectarse y documentarse.

Todos los bloques ordinarios usarán un mismo esquema JSON. El generador rellenará ese machote con los resultados del ciclo.

Campos previstos:

- Identidad de cadena y versión de esquema.
- Identificador secuencial y/o identificador único del bloque.
- Inicio y final reales de la recopilación, expresados en UTC.
- Momento de creación del archivo.
- Resultado individual de cada fuente.
- Estado de cada consulta y detalle de errores, cuando existan.
- Hash del bloque anterior y hash del bloque actual.

Cada resultado distinguirá el instante informado por la fuente del instante en que se realizó la consulta. No se inventarán marcas temporales, precisión, incertidumbre ni datos faltantes.

Si una fuente falla, las demás consultas continuarán. El bloque registrará expresamente las fuentes no disponibles, las respuestas inválidas o las consultas no realizadas. La política para un ciclo en el que fallen todas las fuentes deberá definirse antes de producción; nunca se fabricarán datos para completar un bloque.

## 7. Integridad y encadenamiento

La propuesta inicial es SHA-256, calculado sobre una representación JSON canónica y determinista.

Cada bloque incluirá el hash del bloque anterior. El verificador comprobará:

1. Validez JSON y conformidad con el esquema.
2. Unicidad y secuencia de identificadores.
3. Correspondencia entre contenido y hash calculado.
4. Continuidad del campo `previous_hash`.
5. Correspondencia del índice con los bloques almacenados.
6. Integridad del Bloque Génesis.

**Límite de seguridad:** una cadena de hashes permite detectar alteraciones cuando existe una referencia confiable del historial. Por sí sola no impide que alguien con permisos suficientes reescriba todos los bloques y recalcule los hashes. Se evaluarán firmas digitales, protección de ramas y anclajes externos independientes para fortalecer la evidencia contra manipulaciones.

## 8. Automatización con GitHub Actions

La frecuencia objetivo es una ejecución programada cada cinco minutos mediante cron. También se prevé ejecución manual para pruebas y mantenimiento.

El workflow deberá:

1. Obtener el repositorio y el historial necesario.
2. Instalar una versión fijada de Python y sus dependencias.
3. Validar configuración y registro de fuentes.
4. Consultar y normalizar las fuentes habilitadas.
5. Generar el bloque con el esquema aprobado.
6. Verificar hashes y continuidad.
7. Guardar el bloque y actualizar el índice/estado.
8. Confirmar los cambios en Git cuando corresponda.

Se configurarán permisos mínimos, incluidos los necesarios para escribir contenido, y control de concurrencia para evitar escrituras incompatibles. Las acciones y dependencias de terceros deberán fijarse a versiones revisadas; para producción se recomienda fijar las GitHub Actions a SHA completos y actualizarlos de forma controlada.

### Limitaciones de la programación

GitHub Actions admite una programación de cinco minutos, pero **no garantiza que cada ejecución comience exactamente cada cinco minutos**. Las ejecuciones programadas pueden retrasarse o no iniciarse en determinadas circunstancias. Los workflows programados se ejecutan desde la rama predeterminada y los repositorios públicos pueden estar sujetos a desactivación de programaciones tras períodos prolongados de inactividad.

Por ello, Time Chain registrará el instante real de cada ejecución. No afirmará que se obtuvo una observación en un período en el que no hubo consulta.

## 9. Recuperación y continuidad

El sistema distinguirá entre:

- **Ejecución normal:** se consultaron las fuentes y se generó el bloque.
- **Fuente no disponible:** se registró el fallo de esa fuente y se continuó con las demás.
- **Ejecución fallida:** no se pudo completar o guardar el bloque.
- **Intervalo sin observación:** no existe una recopilación contemporánea para ese período.
- **Recuperación:** se documentó el incidente o se hizo una consulta nueva, conservando su instante real.

La recuperación nunca fabricará datos históricos ni presentará una consulta tardía como si hubiera ocurrido cinco minutos antes. Los intervalos no observados quedarán explícitos en el estado de la cadena.

En una fase posterior podrá añadirse un supervisor externo independiente para detectar workflows que no se ejecutaron y solicitar una nueva ejecución. Un workflow dentro de GitHub no puede garantizar por sí solo que la plataforma lo inicie cuando su programador no lo hace.

## 10. Pruebas y criterios de aceptación

Layer 1 no se considerará operativa hasta verificar:

- Conectores probados individualmente.
- Respuestas normalizadas y trazables.
- Fallo de una fuente sin detener las demás.
- Bloques JSON válidos y conformes con el esquema.
- Identificadores únicos y control de duplicados.
- Hashes reproducibles y encadenamiento correcto.
- Detección de alteraciones.
- Escritura automática en el repositorio.
- Ejecuciones programadas y manuales comprobadas.
- Detección y documentación de intervalos faltantes.
- Recuperación ante errores de red, fuentes y escritura.
- Supervisión de ejecuciones y registro de fallos.

## 11. Roadmap

| Fase | Resultado esperado |
|---|---|
| 1. Investigación | Inventario documentado de fuentes |
| 2. Conectores | Consultas automatizadas y pruebas |
| 3. Registro | Catálogo extensible de fuentes |
| 4. Génesis y esquema | Identidad y machote JSON |
| 5. Motor | Recopilación y generación de bloques |
| 6. Integridad | Hashes y verificación de cadena |
| 7. Automatización | GitHub Actions con frecuencia objetivo de cinco minutos |
| 8. Recuperación | Detección de fallos e intervalos sin observación |
| 9. Validación | Pruebas integrales y operación supervisada |

## 12. Alcance de Layer 1

Este repositorio desarrolla exclusivamente **Layer 1 — Time Chain**: recopilación de fuentes temporales, normalización, generación de bloques JSON, encadenamiento criptográfico, almacenamiento y automatización.

No incluye otras capas ni aplicaciones ajenas a esta infraestructura.

## 13. Principio rector

**Primero obtener y validar las fuentes de tiempo. Después definir el formato común. Finalmente automatizar la generación de bloques.**

La prioridad de Time Chain es conservar información temporal trazable y verificable, siendo honesta respecto de su origen, precisión, disponibilidad y momento real de recopilación.

---

**Estado:** especificación inicial.  
**Frecuencia objetivo:** 5 minutos.  
**Formato de registro:** JSON.  
**Automatización prevista:** GitHub Actions.  
**Integridad prevista:** SHA-256 y encadenamiento de hashes.


## Machote oficial de bloques

El formato único de los bloques está definido en [`chain time/block_template.json`](chain%20time/block_template.json). Un ejemplo poblado, con la procedencia y los datos no consultados claramente identificados, está disponible en [`chain time/examples/example_block_000001.json`](chain%20time/examples/example_block_000001.json). La especificación y las reglas de uso se documentan en [`docs/FORMATO_BLOQUES_Y_GENESIS.md`](docs/FORMATO_BLOQUES_Y_GENESIS.md).

El ejemplo no es un bloque confirmado ni demuestra conectividad NTP desde GitHub Actions. Los servidores externos que no se consultaron aparecen con estado `not_queried`; los hashes quedan pendientes hasta que exista un generador probado.


## Validación y generación inicial de bloques

El contrato de datos se encuentra en [`schemas/block_schema.json`](schemas/block_schema.json). El generador de un bloque está en [`block_engine/generate_block.py`](block_engine/generate_block.py), con dependencias fijadas en [`requirements.txt`](requirements.txt). Para una ejecución manual controlada se añadió [`build-one-block.yml`](.github/workflows/build-one-block.yml).

El generador solo consulta fuentes NTP aprobadas con `enabled: true`; si ninguna está habilitada, se detiene para evitar bloques vacíos. La generación automática cada cinco minutos aún no está activada.
