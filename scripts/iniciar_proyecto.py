#!/usr/bin/env python3
"""Inicialización mínima de un proyecto."""
from __future__ import annotations
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

QUESTIONS = [
    "Nombre del proyecto:",
    "País de construcción:",
    "Ciudad de la construcción:",
]

def question_payload() -> dict:
    return {
        "status": "PENDING_INPUT",
        "message": "Para iniciar el proyecto, responde estas tres preguntas:",
        "questions": QUESTIONS,
        "reply_instruction": "Envía las tres respuestas juntas, conservando los nombres de los campos.",
    }

def clean_folder_name(name: str) -> str:
    normalized = unicodedata.normalize("NFC", name).strip()
    normalized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip(" .")
    normalized = normalized.rstrip(".")
    if not normalized:
        raise ValueError("El nombre del proyecto no produce un nombre de carpeta válido.")
    return normalized

def create_project(name: str, country: str, city: str, root: Path) -> dict:
    values = {
        "nombre_proyecto": name.strip(),
        "pais_construccion": country.strip(),
        "ciudad_construccion": city.strip(),
    }
    missing = [key for key, value in values.items() if not value]
    if missing:
        raise ValueError("Faltan campos obligatorios: " + ", ".join(missing))
    folder = root / f"Proyecto {clean_folder_name(values['nombre_proyecto'])}"
    readme = folder / "README.md"
    if folder.exists():
        return {
            "status": "ALREADY_EXISTS",
            "message": "El destino ya existe; no se modificó ningún archivo.",
            "project_directory": str(folder),
        }
    folder.mkdir(parents=False, exist_ok=False)
    content = (
        f"# {values['nombre_proyecto']}\n\n"
        f"**País de construcción:** {values['pais_construccion']}\n\n"
        f"**Ciudad de construcción:** {values['ciudad_construccion']}\n"
    )
    try:
        readme.write_text(content, encoding="utf-8")
    except Exception:
        try:
            folder.rmdir()
        except OSError:
            pass
        raise
    return {
        "status": "CREATED",
        "message": "Proyecto creado correctamente.",
        "project_directory": str(folder),
        "readme": str(readme),
        "fields": values,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nombre", help="Nombre del proyecto")
    parser.add_argument("--pais", help="País de construcción")
    parser.add_argument("--ciudad", help="Ciudad de construcción")
    parser.add_argument("--root", default=".", help="Directorio raíz de creación")
    parser.add_argument("--preguntas", action="store_true", help="Imprime el mensaje de preguntas")
    args = parser.parse_args()
    supplied = [args.nombre, args.pais, args.ciudad]
    if args.preguntas or not any(supplied):
        print(json.dumps(question_payload(), ensure_ascii=False, indent=2))
        return 0
    if not all(supplied):
        print(json.dumps({
            "status": "PENDING_INPUT",
            "message": "Se requieren los tres campos: --nombre, --pais y --ciudad.",
            "questions": QUESTIONS,
        }, ensure_ascii=False, indent=2))
        return 2
    try:
        result = create_project(args.nombre, args.pais, args.ciudad, Path(args.root).resolve())
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "ERROR", "message": str(exc)}, ensure_ascii=False, indent=2))
        return 1

if __name__ == "__main__":
    sys.exit(main())
