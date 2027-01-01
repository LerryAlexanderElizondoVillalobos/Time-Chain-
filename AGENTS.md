# Instrucciones del repositorio para Codex y agentes de trabajo

## Activador: «iniciar proyecto»

Cuando el usuario escriba «iniciar proyecto» o una instrucción inequívoca equivalente, inicia el protocolo de este repositorio. No preguntes dónde está el protocolo ni solicites que el usuario lo copie.

1. Lee `Protocolos/WORKFLOW_INICIAR_PROYECTO.md`.
2. Lee `scripts/iniciar_proyecto.py` y ejecuta desde la raíz del repositorio:
   `python scripts/iniciar_proyecto.py --preguntas`
3. Presenta al usuario exactamente las tres preguntas devueltas por el script, sin agregar preguntas:
   - Nombre del proyecto:
   - País de construcción:
   - Ciudad de la construcción:
4. Detén el flujo y espera la respuesta del usuario. No inventes ni infieras ningún campo. Si falta alguno, pregunta solamente por el campo faltante.
5. Cuando estén disponibles los tres valores, ejecuta el script desde la raíz del repositorio con los argumentos `--nombre`, `--pais` y `--ciudad`. Pasa los valores como argumentos separados y correctamente escapados; no construyas comandos concatenando texto sin protección.
6. Interpreta el JSON de salida:
   - `CREATED`: verifica que exista la carpeta indicada en `project_directory` y que su único archivo sea el `README.md` esperado.
   - `ALREADY_EXISTS`: no sobrescribas ni alteres el destino; informa que ya existe.
   - `PENDING_INPUT`: solicita los datos que falten.
   - `ERROR` o código de salida distinto de cero: informa el error y no afirmes que se creó el proyecto.
7. Si el entorno tiene acceso de escritura al repositorio, guarda los cambios en la rama autorizada mediante el mecanismo Git disponible. Si no tiene acceso de escritura, explica que el resultado quedó en el espacio de trabajo local y no afirmes que fue publicado en GitHub.
8. Confirma al usuario la creación solamente después de verificar el archivo en el repositorio remoto o confirmar el commit/push. Informa el enlace al README cuando exista una URL verificable.

## Límites obligatorios

- El único resultado de esta fase es `Proyecto <Nombre del proyecto>/README.md` en la raíz.
- No crees subcarpetas, documentos adicionales ni datos no solicitados.
- No modifiques Layer 1, Layer 2, Time Chain, sus archivos, ni sus workflows existentes.
- No ejecutes el workflow de GitHub Actions como si fuera una consecuencia automática de la frase. El workflow `.github/workflows/iniciar-proyecto.yml` es una alternativa manual de GitHub Actions y solo debe despacharse si existe una herramienta autorizada para ello.
- No digas que un script o workflow se ejecutó si no lo ejecutaste realmente.
- No uses los valores de ejemplos, defaults o proyectos anteriores como respuestas del usuario actual.

## Fuente de verdad

El protocolo funcional es `Protocolos/WORKFLOW_INICIAR_PROYECTO.md`; la implementación de validación y creación es `scripts/iniciar_proyecto.py`. Ante discrepancias, detén la operación y explica el conflicto en lugar de improvisar.
