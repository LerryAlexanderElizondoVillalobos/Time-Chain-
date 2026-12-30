import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def structure(value):
    """Compare JSON keys and array item structure, not populated scalar types."""
    if isinstance(value, dict):
        return {key: structure(child) for key, child in sorted(value.items())}
    if isinstance(value, list):
        return ["array", structure(value[0]) if value else None]
    return "value"


class BlockContractTests(unittest.TestCase):
    def setUp(self):
        self.template = json.loads((ROOT / "chain time" / "block_template.json").read_text())
        self.example = json.loads((ROOT / "chain time" / "examples" / "example_block_000001.json").read_text())
        self.schema = json.loads((ROOT / "schemas" / "block_schema.json").read_text())

    def test_schema_is_valid_draft_2020_12(self):
        Draft202012Validator.check_schema(self.schema)

    def test_template_and_example_have_identical_field_structure(self):
        self.assertEqual(structure(self.template), structure(self.example))

    def test_template_has_all_contract_sections(self):
        expected = {"chain", "block", "collection", "time_sources",
                    "collection_status", "validation", "chain_integrity"}
        self.assertEqual(set(self.template), expected)

    def test_production_schema_rejects_unpopulated_template(self):
        errors = list(Draft202012Validator(self.schema).iter_errors(self.template))
        self.assertTrue(errors, "The blank template must not be accepted as a production block.")


if __name__ == "__main__":
    unittest.main()
