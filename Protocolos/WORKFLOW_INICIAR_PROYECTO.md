# Workflow — Iniciar proyecto

## Objetivo
Definir el procedimiento mínimo de inicialización de un proyecto dentro de este repositorio, sin modificar Layer 1, Layer 2 ni sus automatizaciones existentes.

## Activación desde Codex
El archivo `/AGENTS.md` es la instrucción de entrada para Codex y los agentes compatibles que cargan instrucciones del repositorio. Cuando el usuario escriba «iniciar proyecto», el agente debe seguir este protocolo automáticamente.

## Secuencia obligatoria
1. Leer este protocolo y el script `scripts/iniciar_proyecto.py`.
2. Ejecutar desde la raíz del repositorio `python scripts/iniciar_proyecto.py --preguntas`.
3. Presentar al usuario exactamente estas tres preguntas:
   - Nombre del proyecto:
   - País de construcción:
   - Ciudad de la construcción:
4. Esperar la respuesta. No inferir, completar ni reutilizar valores de otras conversaciones.
5. Validar que los tres campos estén presentes y no vacíos.
6. Ejecutar el script con `--nombre`, `--pais` y `--ciudad`, usando los tres valores recibidos.
7. Verificar la salida y el contenido del README. Si el entorno permite escribir en el repositorio remoto, publicar el cambio mediante el mecanismo Git autorizado.
8. Confirmar el resultado real. No afirmar que GitHub fue actualizado si solo se creó un archivo local.

## Contrato de entrada
Se requieren tres datos no vacíos: nombre_proyecto, pais_construccion y ciudad_construccion. No se solicitan provincia, dirección, cliente, arquitecto, fechas ni otros datos en esta fase.

## Resultado esperado
Crear en la raíz una carpeta con el nombre `Proyecto <Nombre del proyecto>`. Dentro debe existir únicamente `README.md` con este contenido:

    # <Nombre del proyecto>

    **País de construcción:** <País>

    **Ciudad de construcción:** <Ciudad>

El script normaliza caracteres no permitidos en el nombre de carpeta, conserva el nombre original en el README y no sobrescribe un destino existente.

## Estados
- `PENDING_INPUT`: faltan respuestas.
- `CREATED`: carpeta y README creados.
- `ALREADY_EXISTS`: el destino ya existe; no se sobrescribe.
- `ERROR`: ocurrió un error; no afirmar que el proyecto fue creado.

## Ejecución alternativa mediante GitHub Actions
El workflow `.github/workflows/iniciar-proyecto.yml` es una alternativa manual. Recibe los tres campos mediante `workflow_dispatch`, ejecuta el mismo script y guarda el resultado en el resumen de la ejecución. No se activa automáticamente por escribir «iniciar proyecto» en ChatGPT o Codex. Solo debe despacharse mediante una herramienta autorizada que realmente soporte el despacho.

## Regla de alcance
Esta implementación no modifica ni activa workflows de Time Chain, Layer 1 o Layer 2. Su único resultado funcional es la carpeta del proyecto y su README inicial.
