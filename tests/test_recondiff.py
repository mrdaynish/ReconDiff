from pathlib import Path
import tempfile
import unittest

from recondiff import classify, compare, read_scan
from report import publish


class RetestTests(unittest.TestCase):
    def test_samples(self):
        first, second = [read_scan(Path(f"samples/{name}.xml")) for name in ("baseline", "retest")]
        rows = list(compare(first, second))
        self.assertEqual([r[-1] for r in rows], ["Not retested", "Now closed",
                         "Service detail changed", "Newly open", "Review host identity",
                         "Review host identity"])

    def test_filtered_is_ambiguous(self):
        self.assertEqual(classify(("open", ()), ("filtered", ()), 22, set(), set()), "State changed")

    def test_summary_only(self):
        self.assertEqual(classify(("open", ()), None, 22, {22}, {22}), "Retest unclear")

    def test_absent_coverage(self):
        self.assertEqual(classify(None, ("open", ()), 22, set(), set()), "Baseline unclear")

    def test_invalid_xml_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.xml"
            path.write_text("<other/>")
            with self.assertRaises(ValueError):
                read_scan(path)

    def test_html_escapes_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.html"
            publish("Test", "", ["Host"], [["<script>"]], path, [])
            self.assertIn("&lt;script&gt;", path.read_text())
            with self.assertRaises(ValueError):
                publish("Test", "", [], [], path, [path])
