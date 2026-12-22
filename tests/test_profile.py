import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "scripts"))
import metrics
import validate

class MetricsTests(unittest.TestCase):
    def test_collect_paginates_and_sums(self):
        with patch.object(metrics, "get", side_effect=[
            {"public_repos": 101, "followers": 7},
            [{"stargazers_count": 2}]*100,
            [{"stargazers_count": 3}],
        ]) as get:
            self.assertEqual(metrics.collect(), {
                "Public repositories": 101, "Followers": 7, "Repository stars": 203
            })
            self.assertEqual(get.call_count, 3)
    def test_render_escapes(self):
        source = metrics.render({"<A>": 10}, "<TIME>")
        self.assertIn("&lt;A&gt;", source)
        self.assertIn("&lt;TIME&gt;", source)
    def test_public_metrics_render(self):
        source = metrics.render({"Public repositories":1,"Followers":2,"Repository stars":3},"2026-12-21 00:00")
        self.assertIn("2026-12-21 00:00 UTC", source)
        self.assertIn("Repository stars", source)

class ValidationTests(unittest.TestCase):
    def test_initial_assets(self):
        validate.validate(ROOT / "assets" / "live")
    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                validate.validate(Path(tmp))
    def test_invalid_svg(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for name in validate.NAMES:
                (folder/name).write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
            (folder/validate.NAMES[0]).write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>bad</script></svg>')
            with self.assertRaises(ValueError):
                validate.validate(folder)
    def test_event_attributes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for name in validate.NAMES:
                (folder/name).write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
            (folder/validate.NAMES[0]).write_text('<svg xmlns="http://www.w3.org/2000/svg" onload="bad"/>')
            with self.assertRaises(ValueError):
                validate.validate(folder)

if __name__ == "__main__":
    unittest.main()
