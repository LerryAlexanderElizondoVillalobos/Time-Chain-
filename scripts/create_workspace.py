#!/usr/bin/env python3
"""Generate a role-based professional workspace from workspace_modes/profiles.json."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROFILES_FILE = REPOSITORY_ROOT / "workspace_modes" / "profiles.json"

def load_profiles():
    with PROFILES_FILE.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data.get("modes"), dict) or not data["modes"]:
        raise ValueError("El archivo de perfiles no contiene modos válidos.")
    return data

def safe_relative_path(value):
    candidate = Path(value)
    if candidate.is_absolute() or not candidate.parts or any(p in ("..", ".") for p in candidate.parts):
        raise ValueError(f"Ruta no permitida en el perfil: {value}")
    return candidate

def generate(mode, destination, profiles):
    modes = profiles["modes"]
    if mode not in modes:
        raise ValueError(f"Modo desconocido: {mode}")
    destination = Path(destination).expanduser().resolve()
    profile = modes[mode]
    created = []
    destination.mkdir(parents=True, exist_ok=True)
    root_readme = destination / "README.md"
    if not root_readme.exists():
        root_readme.write_text(
            f"# Espacio de trabajo — {profile['label']}\n\n{profile['description']}\n\n"
            "Estructura generada por Time-Chain. La existencia de una carpeta no constituye "
            "una aprobación, una firma ni un permiso de acceso.\n", encoding="utf-8")
        created.append(root_readme)
    for relative, purpose in profile["directories"]:
        folder = destination / safe_relative_path(relative)
        folder.mkdir(parents=True, exist_ok=True)
        readme = folder / "README.md"
        if not readme.exists():
            readme.write_text(f"# {folder.name.replace('_', ' ')}\n\n{purpose}\n", encoding="utf-8")
            created.append(readme)
    return created

def main():
    try:
        profiles = load_profiles()
        parser = argparse.ArgumentParser(description="Genera directorios según un modo de trabajo.")
        parser.add_argument("--mode", choices=sorted(profiles["modes"]), help="Modo de trabajo.")
        parser.add_argument("--destination", default="./espacio-de-trabajo", help="Carpeta de destino.")
        parser.add_argument("--list-modes", action="store_true", help="Muestra los modos disponibles.")
        args = parser.parse_args()
        if args.list_modes:
            for key, profile in profiles["modes"].items():
                print(f"{key:16} {profile['label']} — {profile['description']}")
            return 0
        if not args.mode:
            parser.error("Debe indicar --mode o utilizar --list-modes.")
        created = generate(args.mode, args.destination, profiles)
        print(f"Modo '{args.mode}' generado en: {Path(args.destination).expanduser().resolve()}")
        print(f"Archivos README creados: {len(created)}")
        print("No se sobrescribieron archivos README existentes.")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
