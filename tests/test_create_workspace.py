import json
import tempfile
import unittest
from pathlib import Path
from scripts.create_workspace import generate, safe_relative_path

class WorkspaceGeneratorTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.profiles = json.loads((root / "workspace_modes" / "profiles.json").read_text(encoding="utf-8"))
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.destination = Path(self.temp.name) / "workspace"

    def test_generates_client_structure(self):
        self.assertTrue(generate("client", self.destination, self.profiles))
        self.assertTrue((self.destination / "01_CONTRATACION" / "Contratos" / "README.md").is_file())
        self.assertTrue((self.destination / "04_DECISIONES_Y_APROBACIONES").is_dir())

    def test_generates_student_structure(self):
        generate("student", self.destination, self.profiles)
        self.assertTrue((self.destination / "03_PROYECTOS" / "Entregas").is_dir())

    def test_does_not_overwrite_existing_readme(self):
        self.destination.mkdir()
        readme = self.destination / "README.md"
        readme.write_text("contenido propio", encoding="utf-8")
        generate("client", self.destination, self.profiles)
        self.assertEqual(readme.read_text(encoding="utf-8"), "contenido propio")

    def test_rejects_parent_traversal(self):
        with self.assertRaises(ValueError):
            safe_relative_path("../outside")

    def test_rejects_unknown_mode(self):
        with self.assertRaises(ValueError):
            generate("unknown", self.destination, self.profiles)

if __name__ == "__main__":
    unittest.main()
