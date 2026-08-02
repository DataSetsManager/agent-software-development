import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<!!)\[[^]]+\]\(([^)]+)\)")


class ContractsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = {
            path.name: json.loads(path.read_text(encoding="utf-8"))
            for path in (ROOT / "schemas").glob("*.schema.json")
        }
        cls.registry = Registry().with_resources(
            [
                (schema["$id"], Resource.from_contents(schema))
                for schema in cls.schemas.values()
            ]
        )

    def validate(self, schema_name, fixture_name):
        schema = self.schemas[schema_name]
        Draft202012Validator.check_schema(schema)
        fixture = json.loads((ROOT / "fixtures" / fixture_name).read_text(encoding="utf-8"))
        Draft202012Validator(
            schema,
            registry=self.registry,
            format_checker=FormatChecker(),
        ).validate(fixture)

    def test_development_authorization_fixture(self):
        self.validate(
            "development-authorization.schema.json",
            "development-authorization.valid.json",
        )

    def test_execution_result_fixture_with_local_reference(self):
        self.validate("execution-result.schema.json", "execution-result.valid.json")

    def test_five_architecture_views_in_both_languages(self):
        for name in ("architecture.md", "architecture.uk.md"):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            self.assertEqual(5, text.count("```mermaid"), name)

    def test_bilingual_document_parity_and_local_links(self):
        documents = sorted(path for path in ROOT.rglob("*.md") if ".git" not in path.parts)
        for english in documents:
            if english.stem.endswith(".uk"):
                continue
            ukrainian = english.with_name(
                "README.uk.md" if english.name == "README.md" else f"{english.stem}.uk.md"
            )
            self.assertTrue(ukrainian.is_file(), english)
            self.assertIn(ukrainian.name, english.read_text(encoding="utf-8"), english)
            self.assertIn(english.name, ukrainian.read_text(encoding="utf-8"), ukrainian)
        for document in documents:
            for raw in LINK.findall(document.read_text(encoding="utf-8")):
                target = raw.strip().strip("<>").split(maxsplit=1)[0]
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target = unquote(target.split("#", 1)[0].split("?", 1)[0])
                if target:
                    self.assertTrue((document.parent / target).resolve().exists(), f"{document}: {raw}")


if __name__ == "__main__":
    unittest.main()
