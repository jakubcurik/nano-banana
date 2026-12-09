"""Offline tests for nb_shared.py: folders, atomic writes, sidecars, brand kit, spending ledger. Standard library only."""
import importlib.util
import json
import os
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "nano-banana" / "scripts"
spec = importlib.util.spec_from_file_location("nb_shared", SCRIPTS / "nb_shared.py")
nb_shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nb_shared)


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()


class FolderTests(unittest.TestCase):
    def test_overrides_win(self):
        with patch.dict(os.environ, {"NANO_BANANA_STATE_DIR": "/x/state", "NANO_BANANA_CACHE_DIR": "/x/cache"}):
            self.assertEqual(nb_shared.state_dir(), Path("/x/state"))
            self.assertEqual(nb_shared.cache_dir(), Path("/x/cache"))
            self.assertEqual(nb_shared.ledger_path(), Path("/x/state") / "ledger.jsonl")

    def test_platform_defaults(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("NANO_BANANA_")}
        with patch.dict(os.environ, {**env, "LOCALAPPDATA": "C:/Local", "XDG_STATE_HOME": "/xdg/state",
                                     "XDG_CACHE_HOME": "/xdg/cache"}, clear=True):
            if os.name == "nt":
                self.assertEqual(nb_shared.state_dir(), Path("C:/Local/nano-banana"))
                self.assertEqual(nb_shared.cache_dir(), Path("C:/Local/nano-banana/cache"))
            else:
                self.assertEqual(nb_shared.state_dir(), Path("/xdg/state/nano-banana"))
                self.assertEqual(nb_shared.cache_dir(), Path("/xdg/cache/nano-banana"))


class AtomicWriteTests(TempDirTest):
    def test_writes_and_leaves_no_temporary_file(self):
        path = self.dir / "sub" / "state.json"
        nb_shared.atomic_write_json(path, {"b": 1, "a": [1, 2]}, sort_keys=True)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"a": [1, 2], "b": 1})
        self.assertEqual([p.name for p in path.parent.iterdir()], ["state.json"])

    def test_failed_write_keeps_the_old_file(self):
        path = self.dir / "state.json"
        nb_shared.atomic_write_text(path, "old")
        with patch.object(nb_shared.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                nb_shared.atomic_write_text(path, "new")
        self.assertEqual(path.read_text(encoding="utf-8"), "old")


class SidecarTests(unittest.TestCase):
    def test_round_trip(self):
        meta = {"model": "2.1", "size": "2K", "aspect": "16:9", "thinking": "high", "search": True,
                "inputs": ["refs/a.jpg", "b.png"], "follows": "v1_a", "id": "v1_b", "batch_job": None,
                "brand": "/p/.nano-banana.json", "seconds": 12.34, "cost": 0.0411}
        text = nb_shared.format_sidecar(meta, "A red apple\non two lines", ["<div>s</div>"])
        parsed = nb_shared.parse_sidecar(text)
        for key in ("model", "size", "aspect", "thinking", "search", "inputs", "follows", "id", "brand", "cost"):
            self.assertEqual(parsed[key], meta[key], key)
        self.assertEqual(parsed["seconds"], 12.3)
        self.assertEqual(parsed["prompt"], "A red apple\non two lines")
        self.assertEqual(parsed["suggestions"], ["<div>s</div>"])

    def test_reads_a_1x_sidecar(self):
        text = ("# model 2.1 | 1K | aspect auto | inputs cart.jpg | id v1_x | took 17.9 s | cost 0.0426 USD\n\n"
                "Make the cap blue.\n")
        parsed = nb_shared.parse_sidecar(text)
        self.assertEqual((parsed["model"], parsed["size"], parsed["aspect"], parsed["id"], parsed["cost"]),
                         ("2.1", "1K", None, "v1_x", 0.0426))
        self.assertEqual(parsed["inputs"], ["cart.jpg"])
        self.assertEqual(parsed["prompt"], "Make the cap blue.")
        self.assertEqual(parsed["suggestions"], [])

    def test_batch_sidecar_without_size(self):
        parsed = nb_shared.parse_sidecar("# model unknown | size unknown | aspect auto | batch job batches/1\n\nx\n")
        self.assertEqual((parsed["size"], parsed["batch_job"], parsed["id"]), (None, "batches/1", None))

    def test_round_trip_of_model_3_fields(self):
        meta = {"model": "3", "size": "1920x1080", "aspect": None, "thinking": "high", "search": False,
                "task": "layers", "background": "transparent", "mask": "out/photo-mask.png",
                "video": "https://www.youtube.com/watch?v=x", "inputs": ["photo.jpg"], "id": "v1_c",
                "cost": 0.0449, "part": (2, 5)}
        parsed = nb_shared.parse_sidecar(nb_shared.format_sidecar(meta, "Decompose"))
        for key in ("model", "size", "aspect", "thinking", "task", "background", "mask", "video", "inputs", "id",
                    "cost", "part"):
            self.assertEqual(parsed[key], meta[key], key)
        self.assertEqual(nb_shared.parse_sidecar("# model 3 | 8K | aspect auto | upscale\n\nx\n")["size"], "8K")

    def test_normalize_size(self):
        self.assertEqual([nb_shared.normalize_size(s) for s in ("0.5k", "512", "2k", "8K", "1920X1080", "640×480")],
                         ["512", "512", "2K", "8K", "1920x1080", "640x480"])


def png_header(width, height, color_type=2, trns=False):
    """The first bytes of a PNG: signature, IHDR, an optional tRNS chunk, IEND. Enough for image_info."""
    def chunk(kind, data):
        return len(data).to_bytes(4, "big") + kind + data + b"\0\0\0\0"
    ihdr = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, color_type, 0, 0, 0])
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + (chunk(b"tRNS", b"\0\0") if trns else b"")
            + chunk(b"IEND", b""))


def jpeg_header(width, height, orientation=None):
    """SOI, an optional APP1 Exif segment with the orientation tag, and a baseline frame header."""
    data = b"\xff\xd8"
    if orientation:
        tiff = b"MM\x00\x2a" + (8).to_bytes(4, "big") + (1).to_bytes(2, "big")
        tiff += (0x0112).to_bytes(2, "big") + (3).to_bytes(2, "big") + (1).to_bytes(4, "big")
        tiff += orientation.to_bytes(2, "big") + b"\0\0" + b"\0\0\0\0"
        app1 = b"Exif\x00\x00" + tiff
        data += b"\xff\xe1" + (len(app1) + 2).to_bytes(2, "big") + app1
    sof = bytes([8]) + height.to_bytes(2, "big") + width.to_bytes(2, "big") + bytes([3, 1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1])
    return data + b"\xff\xc0" + (len(sof) + 2).to_bytes(2, "big") + sof + b"\xff\xd9"


class ImageInfoTests(TempDirTest):
    def info(self, data, name="x.bin"):
        path = self.dir / name
        path.write_bytes(data)
        return nb_shared.image_info(path)

    def test_png_size_and_alpha(self):
        self.assertEqual(self.info(png_header(1024, 768)),
                         {"format": "png", "width": 1024, "height": 768, "alpha": False, "orientation": 1})
        self.assertTrue(self.info(png_header(10, 10, color_type=6))["alpha"])
        self.assertTrue(self.info(png_header(10, 10, color_type=3, trns=True))["alpha"])

    def test_jpeg_size_and_exif_orientation(self):
        info = self.info(jpeg_header(4032, 3024))
        self.assertEqual((info["format"], info["width"], info["height"], info["orientation"]), ("jpeg", 4032, 3024, 1))
        rotated = self.info(jpeg_header(4032, 3024, orientation=6))
        self.assertEqual(rotated["orientation"], 6)
        self.assertEqual(nb_shared.displayed_size(rotated), (3024, 4032))

    def test_webp_sizes(self):
        lossy = b"RIFF\0\0\0\0WEBPVP8 " + b"\0" * 10 + (300).to_bytes(2, "little") + (200).to_bytes(2, "little")
        self.assertEqual((self.info(lossy)["width"], self.info(lossy)["height"]), (300, 200))
        extended = (b"RIFF\0\0\0\0WEBPVP8X" + b"\0\0\0\0" + bytes([0x10, 0, 0, 0])
                    + (299).to_bytes(3, "little") + (199).to_bytes(3, "little"))
        self.assertEqual(self.info(extended), {"format": "webp", "width": 300, "height": 200, "alpha": True,
                                               "orientation": 1})

    def test_other_files_give_none(self):
        self.assertIsNone(self.info(b"GIF89a...."))
        self.assertIsNone(self.info(b"\xff\xd8\xff\xe0broken"))
        self.assertIsNone(nb_shared.image_info(self.dir / "missing.png"))

    def test_patches(self):
        self.assertEqual(nb_shared.patches(2048, 2048), 4096)
        self.assertEqual(nb_shared.patches(2720, 1530), 85 * 48)
        self.assertEqual(nb_shared.patches(1, 1), 1)


class ProjectTests(TempDirTest):
    def make_repo(self):
        repo = self.dir / "repo"
        (repo / ".git").mkdir(parents=True)
        (repo / "web" / "src").mkdir(parents=True)
        return repo

    def test_brand_kit_found_upwards_but_not_past_the_repository(self):
        repo = self.make_repo()
        (self.dir / nb_shared.BRAND_FILE).write_text("{}", encoding="utf-8")  # outside the repo: ignored
        self.assertIsNone(nb_shared.find_upwards(repo / "web" / "src", nb_shared.BRAND_FILE))
        kit = repo / "web" / nb_shared.BRAND_FILE
        kit.write_text("{}", encoding="utf-8")
        self.assertEqual(nb_shared.find_upwards(repo / "web" / "src", nb_shared.BRAND_FILE), kit.resolve())

    def test_project_root(self):
        repo = self.make_repo()
        self.assertEqual(nb_shared.project_root(repo / "web" / "src"), repo.resolve())
        (repo / "web" / nb_shared.BRAND_FILE).write_text("{}", encoding="utf-8")
        self.assertEqual(nb_shared.project_root(repo / "web" / "src"), (repo / "web").resolve())

    def test_load_brand_kit(self):
        path = self.dir / nb_shared.BRAND_FILE
        path.write_text(json.dumps({"style": "flat", "palette": ["#112233"], "size": "2k",
                                    "references": ["brand/mascot.jpg"], "notes": "free text"}), encoding="utf-8")
        kit = nb_shared.load_brand_kit(path)
        self.assertEqual(kit["size"], "2K")
        self.assertEqual(kit["references"], [str((self.dir / "brand" / "mascot.jpg").resolve())])
        self.assertEqual(kit["notes"], "free text")

    def test_brand_kit_cannot_set_personal_limits(self):
        path = self.dir / nb_shared.BRAND_FILE
        path.write_text(json.dumps({"style": "flat", "max_cost": 50, "daily_limit": 99}), encoding="utf-8")
        with self.assertRaises(ValueError) as caught:
            nb_shared.load_brand_kit(path)
        self.assertIn("daily_limit, max_cost", str(caught.exception))

    def test_broken_brand_kits(self):
        path = self.dir / nb_shared.BRAND_FILE
        for text in ("[1]", "{broken", json.dumps({"palette": 3})):
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(ValueError, msg=text):
                nb_shared.load_brand_kit(path)


def at(day, hour=12):
    return datetime(2026, 11, day, hour, tzinfo=timezone(timedelta(hours=1)))


class LedgerTests(TempDirTest):
    def setUp(self):
        super().setUp()
        self.path = self.dir / "state" / "ledger.jsonl"

    def add(self, usd, when, **fields):
        nb_shared.append_ledger(nb_shared.ledger_record("2.1", "1K", usd, now=when, **fields), self.path)

    def test_today_month_and_search(self):
        self.add(0.04, at(28, 9), search=True)
        self.add(0.05, at(28, 10))
        self.add(0.10, at(3), search=True)
        self.add(1.00, datetime(2026, 10, 31, 12, tzinfo=timezone.utc))
        totals = nb_shared.spending(nb_shared.read_ledger(self.path), at(28, 15))
        self.assertAlmostEqual(totals["today"], 0.09)
        self.assertAlmostEqual(totals["month"], 0.19)
        self.assertEqual(totals["search_month"], 2)

    def test_batch_job_counts_once_with_its_last_record(self):
        self.add(0.0336, at(28), job="batches/1", batch=True, pending=True, calls=2, images=2)
        totals = nb_shared.spending(nb_shared.read_ledger(self.path), at(28))
        self.assertAlmostEqual(totals["today"], 0.0336)
        self.assertEqual(totals["pending"], 1)
        self.add(0.0201, at(28), job="batches/1", batch=True, calls=2, images=2)
        totals = nb_shared.spending(nb_shared.read_ledger(self.path), at(28))
        self.assertAlmostEqual(totals["today"], 0.0201)
        self.assertEqual(totals["pending"], 0)

    def test_uncertain_calls_are_counted_and_named(self):
        self.add(0.034, at(28), uncertain=True, images=0)
        totals = nb_shared.spending(nb_shared.read_ledger(self.path), at(28))
        self.assertAlmostEqual(totals["uncertain_today"], 0.034)
        self.assertAlmostEqual(totals["today"], 0.034)

    def test_damaged_lines_are_skipped(self):
        self.add(0.04, at(28))
        with open(self.path, "a", encoding="utf-8") as f:
            f.write("{half a line\n[1, 2]\n")
        self.add(0.05, at(28))
        self.assertEqual(len(nb_shared.read_ledger(self.path)), 2)
        self.assertEqual(nb_shared.read_ledger(self.dir / "missing.jsonl"), [])

    def test_record_holds_the_project_folder(self):
        record = nb_shared.ledger_record("pro", "4K", 0.24, now=at(28))
        self.assertEqual(record["project"], str(Path.cwd()))
        self.assertEqual(record["ts"], "2026-11-28T12:00:00+01:00")

    def test_parallel_appends_keep_every_line_whole(self):
        def writer(n):
            for i in range(25):
                self.add(0.001, at(28), job=None, images=n * 100 + i)

        threads = [threading.Thread(target=writer, args=(n,)) for n in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        lines = self.path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 100)
        self.assertEqual(len(nb_shared.read_ledger(self.path)), 100)


if __name__ == "__main__":
    unittest.main()
