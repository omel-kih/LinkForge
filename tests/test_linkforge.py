import json
import pathlib
import unittest

from linkforge.analyzer import analyze_html
from linkforge.cli import main

FIXTURE = pathlib.Path(__file__).with_name("fixture.html")
HTML = FIXTURE.read_text(encoding="utf-8")


class AnalyzeTests(unittest.TestCase):
    def setUp(self):
        self.r = analyze_html(HTML, url="https://bakery.example/")

    def test_basic_metadata(self):
        self.assertEqual(self.r["title"], "Example Bakery - Fresh Bread Daily")
        self.assertEqual(self.r["language"], "en")
        self.assertEqual(self.r["canonical"], "https://bakery.example/")
        self.assertEqual(self.r["preview_image"], "https://bakery.example/cover.jpg")

    def test_links_and_images(self):
        self.assertEqual(self.r["links"], {"internal": 2, "external": 1})
        self.assertEqual(self.r["images"], {"total": 2, "missing_alt": 1})

    def test_technologies(self):
        for tech in ("WordPress", "Google Tag Manager"):
            self.assertIn(tech, self.r["technologies"])

    def test_structured_data(self):
        self.assertEqual(self.r["structured_data"][0]["@type"], "Bakery")

    def test_seo_checks(self):
        checks = self.r["seo"]["checks"]
        self.assertTrue(checks["title"]["ok"])
        self.assertTrue(checks["h1"]["ok"])
        self.assertFalse(checks["image_alt"]["ok"])
        self.assertEqual(self.r["seo"]["score"], 89)

    def test_empty_page_does_not_crash(self):
        r = analyze_html("")
        self.assertEqual(r["title"], "")
        self.assertLess(r["seo"]["score"], 30)


class CliTests(unittest.TestCase):
    def test_file_mode_json(self):
        import contextlib
        import io

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = main([str(FIXTURE), "--file", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(buf.getvalue())["title"], "Example Bakery - Fresh Bread Daily")

    def test_missing_file_returns_error(self):
        self.assertEqual(main(["nope.html", "--file"]), 1)


if __name__ == "__main__":
    unittest.main()
