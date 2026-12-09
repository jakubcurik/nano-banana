"""Offline tests for gallery.py (static HTML gallery). Standard library only."""
import importlib.util
import os
import io
import json
import re
import shlex
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "nano-banana" / "scripts"
spec = importlib.util.spec_from_file_location("gallery", SCRIPTS / "gallery.py")
gallery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gallery)
nb_shared = gallery.nb_shared


def page_data(html):
    return json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1))


class GalleryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "out"
        self.dir.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def image(self, name, prompt, **meta):
        path = self.dir / name
        path.write_bytes(b"\xff\xd8 fake jpeg")
        base = {"model": "2.1", "size": "1K", "aspect": "16:9", "cost": 0.0411, "seconds": 14.2}
        path.with_suffix(".txt").write_text(nb_shared.format_sidecar({**base, **meta}, prompt), encoding="utf-8")
        return path

    def build(self):
        with redirect_stdout(io.StringIO()):
            out, items, pending = gallery.build(self.dir)
        return out, out.read_text(encoding="utf-8"), items, pending

    def test_items_lineage_and_totals(self):
        first = self.image("20261128-100000-apple-1.jpg", "A red apple", id="v1_a")
        self.image("20261128-100100-apple-blue-1.jpg", "Make it blue", id="v1_b", follows="v1_a")
        (self.dir / "no-sidecar.jpg").write_bytes(b"x")  # not ours: skipped
        os.utime(first, (1_700_000_000, 1_700_000_000))
        out, html, items, _ = self.build()
        self.assertEqual(out, self.dir / "index.html")
        self.assertEqual([i["name"] for i in items], ["20261128-100100-apple-blue-1.jpg", "20261128-100000-apple-1.jpg"])
        data = page_data(html)
        self.assertEqual(data["total"], 0.0822)
        self.assertEqual(data["items"][0]["follows"], "v1_a")
        self.assertEqual(data["items"][0]["src"], "20261128-100100-apple-blue-1.jpg")  # relative to the page
        self.assertNotIn("http://", html.replace("http://www.w3.org", ""))  # no outside requests
        self.assertNotIn("https://", html)

    def test_prompt_cannot_break_out_of_the_page(self):
        self.image("x-1.jpg", "</script><script>alert(1)</script> & <b>")
        _, html, _, _ = self.build()
        self.assertEqual(html.count("</script>"), 2)  # the data block and the code block only
        self.assertEqual(page_data(html)["items"][0]["prompt"], "</script><script>alert(1)</script> & <b>")

    def test_repeat_command(self):
        self.image("x-1.jpg", "It's a cat", aspect="9:16", thinking="high", search=True,
                   inputs=["refs/cat one.jpg"], follows="v1_prev")
        _, _, items, _ = self.build()
        parts = shlex.split(items[0]["command"])
        self.assertEqual(parts[:4], ["uv", "run", "--script", str(gallery.GENERATE)])
        self.assertEqual(parts[4], "It's a cat")
        for flag, value in (("-m", "2.1"), ("-s", "1K"), ("-a", "9:16"), ("-t", "high"),
                            ("-i", "refs/cat one.jpg"), ("--follow-up", "v1_prev")):
            self.assertEqual(parts[parts.index(flag) + 1], value)
        self.assertIn("--search", parts)

    def test_repeat_command_of_model_3_tasks(self):
        self.image("up-1.jpg", "(upscale: no prompt)", model="3", size="8K", task="upscale", inputs=["a.png"])
        self.image("edit-1.png", "Replace it", model="3", task=None, background="opaque", inputs=["p.jpg"],
                   mask="p-mask.png")
        _, _, items, _ = self.build()
        commands = {item["name"]: shlex.split(item["command"]) for item in items}
        upscale = commands["up-1.jpg"]
        self.assertIn("--upscale", upscale)
        self.assertNotIn("(upscale: no prompt)", upscale)
        edit = commands["edit-1.png"]
        for flag, value in (("--background", "opaque"), ("--mask", "p-mask.png"), ("-i", "p.jpg")):
            self.assertEqual(edit[edit.index(flag) + 1], value)

    def test_svg_and_layer_parts_are_listed(self):
        svg = self.dir / "poster-1.svg"
        svg.write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
        svg.with_suffix(".txt").write_text(nb_shared.format_sidecar(
            {"model": "3", "size": "1K", "task": "svg", "cost": 0.05, "part": (1, 2)}, "Poster"), encoding="utf-8")
        _, _, items, _ = self.build()
        self.assertEqual([(i["name"], i["task"], tuple(i["part"])) for i in items], [("poster-1.svg", "svg", (1, 2))])

    def test_pending_batch_jobs_are_listed(self):
        jobs = [{"job": "batches/a", "submitted": "2026-11-28T10:00:00", "model": "2.1", "count": 2,
                 "prompt": "Banner", "collected": None},
                {"job": "batches/b", "collected": "2026-11-28T11:00:00"}]
        (self.dir / "batch-jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
        _, html, _, pending = self.build()
        self.assertEqual([p["job"] for p in pending], ["batches/a"])
        self.assertEqual(page_data(html)["pending"][0]["count"], 2)

    def test_missing_folder(self):
        with self.assertRaises(SystemExit):
            gallery.build(self.dir / "nope")

    def test_main_prints_the_path(self):
        self.image("x-1.jpg", "x")
        out = io.StringIO()
        with redirect_stdout(out):
            gallery.main([str(self.dir), "-o", str(self.dir.parent / "page.html")])
        self.assertIn("page.html (1 images)", out.getvalue())
        src = page_data((self.dir.parent / "page.html").read_text(encoding="utf-8"))["items"][0]["src"]
        self.assertEqual(src, "out/x-1.jpg")


if __name__ == "__main__":
    unittest.main()
