from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "crear_directorio_institucional.py"
SPEC = importlib.util.spec_from_file_location("crear_directorio_institucional", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class DirectorioInstitucionalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = self.root / "Proyecto LAEV Home"
        self.project.mkdir()
        (self.project / "README.md").write_text(
            "# LAEV Home\n\n"
            "**País de construcción:** Costa Rica\n\n"
            "**Ciudad de construcción:** Atenas\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_creates_structure_using_project_jurisdiction(self):
        result = MODULE.create_structure(self.project)
        target = self.project / "Directorio Institucional"
        self.assertEqual(result["status"], "CREATED")
        self.assertEqual(result["country"], "Costa Rica")
        self.assertEqual(result["city"], "Atenas")
        self.assertTrue((target / "00_Control_y_criterios" / ".gitkeep").is_file())
        self.assertTrue((target / "02_Permisos_licencias_y_tramites" / "Permisos_de_construccion" / ".gitkeep").is_file())
        self.assertTrue((target / "README.md").is_file())

    def test_second_run_is_idempotent_and_preserves_existing_content(self):
        MODULE.create_structure(self.project)
        target = self.project / "Directorio Institucional"
        custom = target / "nota-del-usuario.txt"
        custom.write_text("No sobrescribir", encoding="utf-8")

        result = MODULE.create_structure(self.project)

        self.assertEqual(result["status"], "ALREADY_EXISTS")
        self.assertEqual(custom.read_text(encoding="utf-8"), "No sobrescribir")
        self.assertEqual(
            (target / "README.md").read_text(encoding="utf-8").count("Costa Rica"),
            1,
        )

    def test_rejects_project_outside_repository_root(self):
        outside = self.root.parent / (self.root.name + "-outside")
        outside.mkdir()
        try:
            with self.assertRaises(ValueError):
                MODULE.resolve_project_dir(str(outside), self.root)
        finally:
            outside.rmdir()

    def test_rejects_missing_geographic_header(self):
        (self.project / "README.md").write_text("# Proyecto sin jurisdicción\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            MODULE.parse_header(self.project / "README.md")


if __name__ == "__main__":
    unittest.main()
