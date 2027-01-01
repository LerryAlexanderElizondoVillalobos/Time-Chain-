# Workflow — Crear Directorio Institucional

## Objetivo
Definir la segunda acción del ciclo de inicialización del proyecto: crear la estructura de carpetas y subcarpetas donde posteriormente se recopilará la información de instituciones y entidades relacionadas con arquitectura y construcción.

Esta fase es exclusivamente estructural. El script no investiga, no consulta servicios externos y no incorpora teléfonos, correos, enlaces ni nombres de instituciones.

## Precondiciones
- Debe existir una carpeta `Proyecto <Nombre>`.
- Su `README.md` debe contener los campos `País de construcción` y `Ciudad de construcción`.
- Esos campos son la referencia geográfica del proyecto. No se debe sustituirlos por la ubicación actual del usuario o del agente.

## Secuencia de ejecución
1. Leer este protocolo y `scripts/crear_directorio_institucional.py`.
2. Identificar la carpeta del proyecto que se va a procesar. Si hay más de un proyecto, solicitar al usuario que indique cuál.
3. Ejecutar:
   `python scripts/crear_directorio_institucional.py --proyecto "Proyecto <Nombre>"`
4. El script lee país y ciudad desde el README del proyecto y crea `Directorio Institucional` con las categorías y subcarpetas definidas en el propio script.
5. Verificar el JSON de salida y la existencia de las carpetas.
6. Informar que la estructura está creada y que todavía no contiene investigación institucional.
7. La etapa posterior de completado se ejecutará mediante tareas de GitHub dirigidas a un agente autorizado (Codex, Copilot u otro). Cada tarea deberá indicar proyecto, país, ciudad, carpeta asignada, objetivo, fuentes oficiales prioritarias y entregables.
8. El agente que complete información deberá registrar fuente, enlace, fecha de consulta, datos de contacto y estado de verificación. Los cambios se entregarán para revisión mediante el mecanismo Git autorizado.

## Contrato del script
- Entrada: ruta de la carpeta del proyecto; país y ciudad se leen desde su README.
- Salida: carpeta `Directorio Institucional`, categorías y subcarpetas; cada directorio lleva `.gitkeep` para que Git pueda versionarlo mientras esté vacío.
- Idempotencia: se puede ejecutar varias veces. No elimina ni sobrescribe archivos existentes.
- Si la carpeta de destino ya existe, agrega únicamente los directorios o marcadores que falten; conserva el contenido existente.
- Estados: `CREATED`, `ALREADY_EXISTS` o `ERROR`.

## Regla geográfica
La investigación posterior debe limitarse a instituciones competentes para el país y ciudad declarados en el README del proyecto. La ubicación del dispositivo del usuario o del agente no es una fuente de jurisdicción.

## Límite de automatización
Crear una Issue o solicitud en GitHub no garantiza por sí solo que ChatGPT/Codex ejecute una tarea. La ejecución requiere una integración o agente autorizado y configurado. No se debe afirmar que una tarea fue ejecutada si solo se creó la solicitud.

## Protección de Time Chain
Este protocolo y su script no modifican Layer 1, Layer 2, Time Chain ni sus workflows existentes.
