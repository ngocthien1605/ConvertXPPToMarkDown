import unittest
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from parser import detect_ax_type, parse_ax_class, parse_ax_form, parse_ax_object, parse_ax_table

XML_PATTERN_DIR = PROJECT_ROOT / "xml_pattern"


class ParserPatternTests(unittest.TestCase):
    def _read_xml(self, filename: str) -> str:
        return (XML_PATTERN_DIR / filename).read_text(encoding="utf-8")

    def test_detect_ax_type(self) -> None:
        class_xml = self._read_xml("AxClass_Tax.xml")
        table_xml = self._read_xml("AxTable_SalesLine.xml")
        form_xml = self._read_xml("AxForm_SalesTable.xml")

        self.assertEqual(detect_ax_type(class_xml), "AxClass")
        self.assertEqual(detect_ax_type(table_xml), "AxTable")
        self.assertEqual(detect_ax_type(form_xml), "AxForm")

    def test_ax_class_uses_root_name_tag(self) -> None:
        class_xml = self._read_xml("AxClass_Tax.xml")
        result = parse_ax_class(class_xml)

        self.assertTrue(result.success)
        self.assertTrue(result.markdown.startswith("# Tax\n"))
        self.assertIn("## Declaration", result.markdown)
        self.assertIn("## Methods", result.markdown)
        self.assertIn("\n### ", result.markdown)

    def test_ax_table_uses_root_name_tag(self) -> None:
        table_xml = self._read_xml("AxTable_SalesLine.xml")
        result = parse_ax_table(table_xml)

        self.assertTrue(result.success)
        self.assertTrue(result.markdown.startswith("# SalesLine\n"))
        self.assertIn("## Declaration", result.markdown)
        self.assertIn("## Methods", result.markdown)
        self.assertIn("\n### ", result.markdown)

    def test_ax_form_uses_root_name_tag(self) -> None:
        form_xml = self._read_xml("AxForm_SalesTable.xml")
        result = parse_ax_form(form_xml)

        self.assertTrue(result.success)
        self.assertTrue(result.markdown.startswith("# SalesTable\n"))
        self.assertIn("## Declaration", result.markdown)
        self.assertIn("## Methods", result.markdown)
        self.assertIn("\n### ", result.markdown)
        self.assertNotIn("\n### classDeclaration\n", result.markdown)

    def test_generic_dispatcher(self) -> None:
        class_xml = self._read_xml("AxClass_Tax.xml")
        table_xml = self._read_xml("AxTable_SalesLine.xml")
        form_xml = self._read_xml("AxForm_SalesTable.xml")

        class_result = parse_ax_object(class_xml)
        table_result = parse_ax_object(table_xml)
        form_result = parse_ax_object(form_xml)

        self.assertTrue(class_result.success)
        self.assertTrue(table_result.success)
        self.assertTrue(form_result.success)
        self.assertTrue(class_result.markdown.startswith("# Tax\n"))
        self.assertTrue(table_result.markdown.startswith("# SalesLine\n"))
        self.assertTrue(form_result.markdown.startswith("# SalesTable\n"))


if __name__ == "__main__":
    unittest.main()
