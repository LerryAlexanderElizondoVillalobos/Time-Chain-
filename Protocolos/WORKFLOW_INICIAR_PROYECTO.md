# Workflow — Iniciar proyecto

## Objetivo
Definir el primer procedimiento de inicialización de un proyecto dentro de este repositorio, sin modificar Layer 1, Layer 2 ni sus automatizaciones existentes.

## Frase de activación
Cuando el cliente solicite a ChatGPT «iniciar proyecto», el asistente debe:

1. Leer este protocolo antes de realizar cualquier operación.
2. Identificar el repositorio objetivo y la rama autorizada.
3. Consultar el procedimiento de preguntas implementado en scripts/iniciar_proyecto.py (modo --preguntas).
4. Enviar al cliente, en un mensaje de ChatGPT, exactamente estas tres preguntas:
   - Nombre del proyecto:
   - País de construcción:
   - Ciudad de la construcción:
5. Esperar la respuesta del cliente. No inventar, completar ni inferir datos.
6. Cuando reciba las tres respuestas, validarlas y solicitar la creación del proyecto mediante el modo de ejecución con los tres valores.
7. Confirmar al cliente el resultado real de la operación.

## Contrato de entrada
Se requieren tres datos no vacíos: nombre_proyecto, pais_construccion y ciudad_construccion. No se solicitan todavía provincia, dirección, cliente, arquitecto, fechas ni otros datos.

## Resultado esperado
Crear una carpeta en la raíz con el nombre "Proyecto <Nombre del proyecto>".
Dentro crear únicamente README.md con este contenido:

    # <Nombre del proyecto>

    **País de construcción:** <País>

    **Ciudad de construcción:** <Ciudad>

El script debe convertir caracteres no permitidos en nombres de carpeta, conservar el nombre legible en el README y evitar sobrescribir una carpeta preexistente.

## Estados
- PENDING_INPUT: faltan respuestas.
- CREATED: carpeta y README creados.
- ALREADY_EXISTS: el destino ya existe; no se sobrescribe.
- ERROR: ocurrió un error; no afirmar que el proyecto fue creado.

## Responsabilidades de ChatGPT y GitHub
El protocolo define el comportamiento conversacional: ChatGPT presenta las preguntas y recoge la respuesta del cliente. El script implementa la validación y la creación de archivos.

Una llamada de lectura a GitHub no ejecuta por sí sola código Python. Para ejecutar el script dentro de GitHub se utiliza el workflow manual .github/workflows/iniciar-proyecto.yml, que recibe los tres campos y ejecuta el script. El resultado queda registrado en el resumen de GitHub Actions.

ChatGPT solo debe decir que el proyecto fue creado después de recibir confirmación verificable de la ejecución. No debe afirmar que el workflow fue despachado si no dispone de una herramienta de despacho habilitada.

## Regla de alcance
Esta primera implementación no modifica ni activa workflows de Time Chain. No crea estructuras adicionales ni incorpora automatizaciones de arquitectura. Su único resultado funcional es la carpeta del proyecto y su README inicial.
