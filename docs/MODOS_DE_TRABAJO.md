# Generador de espacios de trabajo por modo

El generador crea estructuras de directorios locales según el rol de cada participante. Es independiente de Layer 1, Layer 2 y GitHub Actions.

## Requisitos
- Python 3.9 o superior.
- No requiere paquetes externos.

## Consultar modos
```bash
python scripts/create_workspace.py --list-modes
```

## Generar estructuras
```bash
python scripts/create_workspace.py --mode student --destination ./Proyecto/Estudiante
python scripts/create_workspace.py --mode client --destination ./Proyecto/Cliente
python scripts/create_workspace.py --mode architect --destination ./Proyecto/Arquitectura
python scripts/create_workspace.py --mode project_manager --destination ./Proyecto/Gestion
python scripts/create_workspace.py --mode legal_advisor --destination ./Proyecto/Legal
python scripts/create_workspace.py --mode constructor --destination ./Proyecto/Construccion
```
En Windows también puede utilizarse `py` en lugar de `python`.

## Perfiles
| Identificador | Perfil |
|---|---|
| `student` | Estudiante |
| `client` | Cliente |
| `architect` | Arquitecto |
| `project_manager` | Administrador de proyecto |
| `legal_advisor` | Asesor legal |
| `constructor` | Constructor |

## Comportamiento y límites
- Solo crea directorios y archivos README dentro del destino indicado.
- No elimina archivos ni sobrescribe README existentes.
- Rechaza rutas inseguras en los perfiles.
- No modifica archivos del repositorio, Layer 1, Layer 2 ni GitHub Actions cuando se usa una carpeta de proyecto como destino.
- Las carpetas organizan documentos; no conceden permisos ni sustituyen controles de acceso, revisiones, aprobaciones o firmas.

## Personalización
Las estructuras se definen en `workspace_modes/profiles.json`. Cada modo contiene una etiqueta, descripción y pares `[ruta, propósito]`. Se pueden añadir perfiles sin cambiar el motor.
