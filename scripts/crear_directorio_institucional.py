#!/usr/bin/env python3
"""Crea la estructura vacía del Directorio Institucional de un proyecto.

Lee país y ciudad desde el README.md del proyecto. No busca instituciones,
no consulta internet y no completa contactos ni datos.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DIRECTORY_NAME = "Directorio Institucional"

# Taxonomía base transversal. Los agentes completarán su contenido según
# el país y la ciudad registrados en el encabezado del proyecto.
DIRECTORY_TREE = {
    "00_Control_y_criterios": [
        "Fuentes_oficiales",
        "Criterios_de_verificacion",
        "Historial_de_actualizaciones",
    ],
    "01_Gobierno_y_administracion_publica": [
        "Nivel_nacional",
        "Nivel_regional_o_provincial",
        "Nivel_local_o_municipal",
    ],
    "02_Permisos_licencias_y_tramites": [
        "Uso_de_suelo_y_planificacion",
        "Permisos_de_construccion",
        "Alineamientos_y_retiros",
        "Visados_y_aprobaciones",
        "Inspecciones_y_recepciones",
    ],
    "03_Colegios_profesionales_y_organismos_de_registro": [
        "Arquitectura",
        "Ingenieria_y_especialidades",
        "Topografia_y_catastro",
        "Otros_colegios_y_registros",
    ],
    "04_Servicios_publicos_y_telecomunicaciones": [
        "Agua_potable_y_saneamiento",
        "Electricidad",
        "Telecomunicaciones",
        "Residuos_y_servicios_municipales",
        "Otros_servicios",
    ],
    "05_Ambiente_territorio_y_recursos_naturales": [
        "Evaluacion_y_permisos_ambientales",
        "Agua_y_cuencas",
        "Areas_protegidas_y_cobertura_forestal",
        "Gestion_de_residuos_y_contaminacion",
        "Patrimonio_y_restricciones_territoriales",
    ],
    "06_Catastro_registro_y_ordenamiento_territorial": [
        "Catastro",
        "Registro_de_la_propiedad",
        "Planes_reguladores_y_ordenamiento",
        "Cartografia_y_datos_geoespaciales",
    ],
    "07_Riesgos_y_seguridad": [
        "Emergencias_y_proteccion_civil",
        "Riesgo_geologico_e_hidrometeorologico",
        "Seguridad_humana_y_salud_ocupacional",
        "Normativa_de_seguridad",
    ],
    "08_Infraestructura_y_conectividad": [
        "Vialidad_y_transporte",
        "Drenajes_y_control_pluvial",
        "Infraestructura_publica",
        "Accesibilidad_y_movilidad",
    ],
    "09_Entidades_tecnicas_y_sectoriales": [
        "Normalizacion_y_normativa_tecnica",
        "Investigacion_y_documentacion",
        "Instituciones_sectoriales",
        "Otras_entidades_relevantes",
    ],
    "10_Contactos_y_directorio_consolidado": [
        "Telefonos",
        "Correos_electronicos",
        "Sitios_web_y_portales",
        "Personas_o_departamentos_de_contacto",
    ],
}


def parse_header(readme: Path) -> tuple[str, str]:
    if not readme.is_file():
        raise FileNotFoundError(f"No existe el README del proyecto: {readme}")
    content = readme.read_text(encoding="utf-8")
    country = re.search(r"^\*\*Pa[ií]s de construcci[oó]n:\*\*\s*(.+?)\s*$", content, re.I | re.M)
    city = re.search(r"^\*\*Ciudad de construcci[oó]n:\*\*\s*(.+?)\s*$", content, re.I | re.M)
    if not country or not city or not country.group(1).strip() or not city.group(1).strip():
        raise ValueError(
            "El README debe incluir los campos 'País de construcción' y "
            "'Ciudad de construcción' en su encabezado."
        )
    return country.group(1).strip(), city.group(1).strip()


def resolve_project_dir(value: str | None, root: Path) -> Path:
    root = root.resolve()
    if value:
        project = Path(value)
        resolved = project.resolve() if project.is_absolute() else (root / project).resolve()
        # Impide que una ruta absoluta, ../ o un enlace simbólico desvíe
        # la operación fuera de la raíz autorizada del repositorio.
        try:
            resolved.relative_to(root)
        except ValueError as exc:
            raise ValueError(
                "El proyecto debe estar dentro de la raíz indicada por --root."
            ) from exc
        if not resolved.is_dir():
            raise NotADirectoryError(f"No existe la carpeta del proyecto: {resolved}")
        return resolved

    candidates = sorted(
        path.parent.resolve() for path in root.glob("Proyecto */README.md")
        if path.parent.is_dir()
    )
    if len(candidates) != 1:
        raise ValueError(
            "No se pudo determinar un único proyecto. Indica --proyecto "
            "con la ruta de la carpeta del proyecto."
        )
    return candidates[0]


def create_structure(project_dir: Path) -> dict:
    readme = project_dir / "README.md"
    country, city = parse_header(readme)
    target = project_dir / DIRECTORY_NAME

    if target.exists() and not target.is_dir():
        raise FileExistsError(f"Existe un archivo con el nombre reservado: {target}")

    created = []
    existing = []
    target.mkdir(parents=True, exist_ok=True)

    # Cada carpeta contiene .gitkeep para que Git registre también
    # los directorios que todavía no tienen información.
    for parent, children in DIRECTORY_TREE.items():
        parent_dir = target / parent
        parent_dir.mkdir(exist_ok=True)
        for folder in [parent_dir, *(parent_dir / child for child in children)]:
            folder.mkdir(parents=True, exist_ok=True)
            marker = folder / ".gitkeep"
            if marker.exists():
                existing.append(str(folder.relative_to(project_dir)))
            else:
                marker.touch()
                created.append(str(folder.relative_to(project_dir)))

    metadata = target / "README.md"
    if not metadata.exists():
        metadata.write_text(
            "# Directorio Institucional\n\n"
            f"**País de construcción:** {country}\n\n"
            f"**Ciudad de construcción:** {city}\n\n"
            "Esta estructura está preparada para recopilar instituciones y entidades "
            "relacionadas con la arquitectura y la construcción del proyecto. "
            "La creación de carpetas no implica que la información institucional "
            "haya sido investigada o verificada. Cada registro deberá completarse "
            "posteriormente con fuentes y fecha de verificación.\n",
            encoding="utf-8",
        )
        created.append(str(metadata.relative_to(project_dir)))
    else:
        existing.append(str(metadata.relative_to(project_dir)))

    return {
        "status": "CREATED" if created else "ALREADY_EXISTS",
        "message": (
            "Estructura institucional creada. No se consultaron ni agregaron contactos."
            if created else
            "La estructura ya existía; no se modificó su contenido."
        ),
        "project_directory": str(project_dir),
        "institutional_directory": str(target),
        "country": country,
        "city": city,
        "created": created,
        "already_present": existing,
        "directories_defined": sum(1 + len(children) for children in DIRECTORY_TREE.values()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--proyecto",
        help="Ruta de la carpeta 'Proyecto ...'. Si se omite, debe existir un único proyecto.",
    )
    parser.add_argument("--root", default=".", help="Raíz donde buscar el proyecto (por defecto: directorio actual).")
    parser.add_argument("--preguntas", action="store_true", help="Muestra los requisitos de ejecución.")
    args = parser.parse_args()

    if args.preguntas:
        print(json.dumps({
            "status": "READY_FOR_PROJECT",
            "required_header_fields": ["País de construcción", "Ciudad de construcción"],
            "usage": "python scripts/crear_directorio_institucional.py --proyecto 'Proyecto <Nombre>'",
            "behavior": "Crea carpetas y archivos .gitkeep; no investiga ni completa contactos.",
        }, ensure_ascii=False, indent=2))
        return 0

    try:
        root = Path(args.root).resolve()
        project_dir = resolve_project_dir(args.proyecto, root)
        result = create_structure(project_dir)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "ERROR", "message": str(exc)}, ensure_ascii=False, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
