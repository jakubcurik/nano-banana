"""Offline tests for finish.py (exact size, web formats, transparent background).

They need Pillow and are skipped cleanly without it. CI installs Pillow so they run there.
"""
import importlib.util
import json
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "nano-banana" / "scripts" / "finish.py"
HAS_PILLOW = importlib.util.find_spec("PIL") is not None

if HAS_PILLOW:
    from PIL import Image

    spec = importlib.util.spec_from_file_location("finish", SCRIPT)
    finish = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(finish)


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with redirect_stdout(out), redirect_stderr(err):
        try:
            finish.main([str(a) for a in argv])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def icon(size=100, background=(240, 240, 240)):
    """A red square with a background-colored hole in the middle, on a flat background."""
    image = Image.new("RGB", (size, size), background)
    image.paste((200, 20, 20), (25, 25, 75, 75))
    image.paste(background, (45, 45, 55, 55))
    return image


@unittest.skipUnless(HAS_PILLOW, "Pillow is not installed")
class ParseTests(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual(finish.parse_size("1200x630"), (1200, 630))
        self.assertEqual(finish.parse_size("1200x"), (1200, None))
        self.assertEqual(finish.parse_size("x630"), (None, 630))
        for bad in ("x", "1200", "0x10", "abc"):
            with self.assertRaises(ValueError, msg=bad):
                finish.parse_size(bad)

    def test_colors(self):
        self.assertEqual(finish.parse_color("#F0f0f0"), (240, 240, 240))
        self.assertEqual(finish.parse_color("1,2,3"), (1, 2, 3))
        with self.assertRaises(ValueError):
            finish.parse_color("white")


@unittest.skipUnless(HAS_PILLOW, "Pillow is not installed")
class ImageTests(unittest.TestCase):
    def test_cover_fit_gives_exact_size_and_keeps_the_chosen_side(self):
        image = Image.new("RGB", (200, 100), "white")
        image.paste((0, 0, 255), (0, 0, 20, 100))  # blue stripe on the left
        left = finish.resize(image, 100, 100, "left")
        right = finish.resize(image, 100, 100, "right")
        self.assertEqual(left.size, (100, 100))
        self.assertEqual(left.getpixel((2, 50))[2], 255)
        self.assertEqual(right.getpixel((2, 50)), (255, 255, 255))

    def test_proportional_scale(self):
        self.assertEqual(finish.resize(Image.new("RGB", (2000, 1000)), 1000, None).size, (1000, 500))
        self.assertEqual(finish.resize(Image.new("RGB", (2000, 1000)), None, 250).size, (500, 250))

    def test_background_removed_but_enclosed_hole_kept(self):
        result, color, removed = finish.remove_background(icon())
        self.assertEqual(color, (240, 240, 240))
        self.assertEqual(result.mode, "RGBA")
        self.assertEqual(result.getpixel((5, 5))[3], 0)       # border-connected background: transparent
        self.assertEqual(result.getpixel((50, 50))[3], 255)   # same color inside the subject: kept
        self.assertEqual(result.getpixel((30, 30))[3], 255)   # subject: opaque
        self.assertAlmostEqual(removed, 1 - 0.25, places=1)

    def test_tolerance_covers_jpeg_noise(self):
        noisy = icon()
        noisy.putpixel((3, 3), (232, 247, 236))
        result, _, _ = finish.remove_background(noisy, tolerance=24)
        self.assertEqual(result.getpixel((3, 3))[3], 0)


@unittest.skipUnless(HAS_PILLOW, "Pillow is not installed")
class CommandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.source = self.dir / "logo.jpg"
        icon(200).save(self.source, "JPEG", quality=95)

    def tearDown(self):
        self.tmp.cleanup()

    def test_resize_and_convert_next_to_the_input(self):
        code, out, _ = run(self.source, "--size", "120x63", "--format", "webp")
        self.assertEqual(code, 0, out)
        result = self.dir / "logo-120x63.webp"
        with Image.open(result) as image:
            self.assertEqual((image.format, image.size), ("WEBP", (120, 63)))

    def test_transparent_jpeg_input_becomes_png(self):
        code, out, _ = run(self.source, "--transparent")
        self.assertEqual(code, 0, out)
        with Image.open(self.dir / "logo-transparent.png") as image:
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getpixel((2, 2))[3], 0)

    def test_format_follows_the_output_name(self):
        code, _, _ = run(self.source, "--transparent", "-o", self.dir / "out" / "icon.webp")
        self.assertEqual(code, 0)
        with Image.open(self.dir / "out" / "icon.webp") as image:
            self.assertEqual((image.format, image.mode), ("WEBP", "RGBA"))

    def test_refusals(self):
        self.assertIn("transparency", str(run(self.source, "--transparent", "--format", "jpeg")[0]))
        self.assertIn("overwrite", str(run(self.source, "-o", self.source)[0]))
        self.assertIn("skill", str(run(self.source, "-o", SCRIPT.parent / "x.png")[0]))
        self.assertFalse((SCRIPT.parent / "x.png").exists())
        self.assertIn("not found", str(run(self.dir / "missing.png")[0]))

    def test_nothing_to_do_is_an_error_not_a_silent_copy(self):
        code, _, _ = run(self.source)
        self.assertIn("Nothing to do", str(code))
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["logo.jpg"])

    def test_several_inputs_need_grid(self):
        self.assertIn("--grid", str(run(self.source, self.source, "--size", "10x10")[0]))

    def test_og_preset(self):
        code, out, _ = run(self.source, "--preset", "og")
        self.assertEqual(code, 0, out)
        with Image.open(self.dir / "logo-1200x630.webp") as image:
            self.assertEqual((image.format, image.size), ("WEBP", (1200, 630)))
        self.assertIn("drop --size", str(run(self.source, "--preset", "og", "--size", "10x10")[0]))
        code, _, _ = run(self.source, "--preset", "og", "-o", self.dir / "share.png")  # the name picks the format
        self.assertEqual(code, 0)
        with Image.open(self.dir / "share.png") as image:
            self.assertEqual((image.format, image.size), ("PNG", (1200, 630)))

    def test_icon_preset(self):
        wide = self.dir / "wide.png"
        Image.new("RGB", (900, 600), (10, 120, 200)).save(wide)
        code, out, err = run(wide, "--preset", "icons", "-o", self.dir / "public")
        self.assertEqual(code, 0, out)
        self.assertIn("centered square", err)
        public = self.dir / "public"
        with Image.open(public / "favicon.ico") as ico:
            self.assertEqual(sorted(ico.info["sizes"]), [(16, 16), (32, 32), (48, 48)])
        for name, size in (("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
            with Image.open(public / name) as image:
                self.assertEqual(image.size, (size, size), name)
        self.assertIn('<link rel="apple-touch-icon" href="/apple-touch-icon.png">', out)
        self.assertIn('"sizes": "512x512"', out)

    def test_transparent_icon_gets_a_filled_apple_touch_icon(self):
        code, out, err = run(self.source, "--preset", "icons", "--transparent", "--background", "#000000")
        self.assertEqual(code, 0, out)
        self.assertIn("scaled up", err)  # 200 px master
        with Image.open(self.dir / "logo-icons" / "icon-192.png") as image:
            self.assertEqual(image.getpixel((1, 1))[3], 0)
        with Image.open(self.dir / "logo-icons" / "apple-touch-icon.png") as image:
            self.assertEqual(image.mode, "RGB")
            self.assertEqual(image.getpixel((1, 1)), (0, 0, 0))

    def test_grid(self):
        paths = []
        for i, color in enumerate(["red", "green", "blue", "yellow"]):
            path = self.dir / f"v{i}.jpg"
            Image.new("RGB", (1792, 1024), color).save(path)
            paths.append(path)
        code, out, _ = run(*paths, "--grid")
        self.assertEqual(code, 0, out)
        with Image.open(self.dir / "v0-grid.jpg") as sheet:
            self.assertLessEqual(max(sheet.size), finish.GRID_MAX_SIDE)
            self.assertGreater(sheet.width, sheet.height)  # 2x2 of wide tiles
            self.assertEqual(sheet.getpixel((sheet.width // 4 + 40, sheet.height // 4 + 40))[0] > 200, True)
        self.assertIn("4: ", out)
        self.assertIn("at least 2", str(run(paths[0], "--grid")[0]))
        self.assertIn("cannot be combined", str(run(*paths, "--grid", "--size", "10x10")[0]))

    def test_grid_shapes(self):
        self.assertEqual([finish.grid_shape(n) for n in (2, 3, 4, 5, 6, 9, 10)],
                         [(2, 1), (3, 1), (2, 2), (3, 2), (3, 2), (3, 3), (4, 3)])

    def test_mark_draws_outside_the_area(self):
        photo = self.dir / "photo.jpg"
        Image.new("RGB", (400, 300), (200, 200, 200)).save(photo, quality=95)
        code, out, _ = run(photo, "--mark", "100,80,120,90")
        self.assertEqual(code, 0, out)
        with Image.open(self.dir / "photo-marked.jpg") as marked:
            rgb = marked.convert("RGB")
            red = rgb.getpixel((98, 120))
            self.assertTrue(red[0] > 200 and red[1] < 80, red)  # the line, just outside
            inside = rgb.getpixel((160, 125))
            self.assertTrue(all(abs(c - 200) < 8 for c in inside), inside)  # the area itself untouched
        self.assertIn("outside the image", str(run(photo, "--mark", "350,250,100,100")[0]))
        self.assertIn("X,Y,W,H", str(run(photo, "--mark", "1,2,3")[0]))
        self.assertIn("cannot be combined", str(run(photo, "--mark", "1,1,5,5", "--lock")[0]))

    def test_mask_area_writes_a_binary_png_of_the_image_size(self):
        photo = self.dir / "photo.jpg"
        Image.new("RGB", (640, 480), (200, 200, 200)).save(photo, quality=95)
        code, out, _ = run(photo, "--mask-area", "100,80,120,90", "--mask-area", "400,300,50,50")
        self.assertEqual(code, 0, out)
        with Image.open(self.dir / "photo-mask.png") as mask:
            self.assertEqual((mask.format, mask.mode, mask.size), ("PNG", "L", (640, 480)))
            self.assertEqual(sorted(set(mask.getdata())), [0, 255])
            self.assertEqual((mask.getpixel((100, 80)), mask.getpixel((219, 169)), mask.getpixel((220, 170))),
                             (255, 255, 0))
            self.assertEqual(mask.getpixel((420, 320)), 255)
        self.assertIn("--mask", out)
        self.assertIn("outside the image", str(run(photo, "--mask-area", "600,400,100,100")[0]))
        self.assertIn("must be a PNG", str(run(photo, "--mask-area", "1,1,5,5", "-o", self.dir / "m.jpg")[0]))
        self.assertIn("not both", str(run(photo, "--mask-area", "1,1,5,5", "--mark", "1,1,5,5")[0]))
        self.assertIn("cannot be combined", str(run(photo, "--mask-area", "1,1,5,5", "--size", "10x10")[0]))

    def test_mask_area_follows_the_exif_rotation(self):
        photo = self.dir / "camera.jpg"
        exif = Image.Exif()
        exif[0x0112] = 6  # stored landscape, displayed portrait
        Image.new("RGB", (600, 400), (90, 90, 90)).save(photo, exif=exif)
        code, out, _ = run(photo, "--mask-area", "10,10,50,50")
        self.assertEqual(code, 0, out)
        with Image.open(self.dir / "camera-mask.png") as mask:
            self.assertEqual(mask.size, (400, 600))

    def test_large_mask_image_gets_a_warning(self):
        photo = self.dir / "large.png"
        Image.new("RGB", (3000, 3000), (90, 90, 90)).save(photo)
        code, _, err = run(photo, "--mask-area", "10,10,50,50")
        self.assertEqual(code, 0)
        self.assertIn("up to 2K", err)

    def test_grid_shows_transparency_on_a_checkerboard(self):
        layer, opaque = self.dir / "layer.png", self.dir / "photo.png"
        Image.new("RGBA", (400, 400), (0, 0, 0, 0)).save(layer)
        Image.new("RGB", (400, 400), (10, 120, 10)).save(opaque)
        code, out, _ = run(layer, opaque, "--grid")
        self.assertEqual(code, 0, out)
        with Image.open(self.dir / "layer-grid.jpg") as sheet:
            # the middle of the first tile, away from its number label
            tile = sheet.crop((sheet.width // 8, sheet.height // 3, sheet.width * 3 // 8,
                               sheet.height * 2 // 3)).convert("L")
            low, high = tile.getextrema()
            self.assertGreater(low, 150)  # light and mid grey squares, not black
            self.assertGreater(high - low, 20)

    def test_large_background_removal_is_fast(self):
        import time
        big = icon().resize((2000, 2000), Image.Resampling.NEAREST)
        start = time.monotonic()
        result, _, removed = finish.remove_background(big)
        self.assertLess(time.monotonic() - start, 10)
        self.assertAlmostEqual(removed, 0.75, places=2)
        self.assertEqual(result.getpixel((1000, 1000))[3], 255)  # enclosed hole kept


@unittest.skipUnless(HAS_PILLOW, "Pillow is not installed")
class LockTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name) / "site"
        (self.project / ".git").mkdir(parents=True)
        self.cache = self.project / ".cache" / "nano-banana"
        self.cache.mkdir(parents=True)
        self.source = self.cache / "20261128-hero-1.jpg"
        Image.new("RGB", (400, 300), (30, 90, 160)).save(self.source)
        (self.project / "refs").mkdir()
        (self.project / "refs" / "mascot.jpg").write_bytes(b"x")
        meta = {"model": "2.1", "size": "2K", "aspect": "16:9", "inputs": [str(self.project / "refs" / "mascot.jpg")],
                "id": "v1_hero", "brand": str(self.project / ".nano-banana.json"), "cost": 0.0512}
        self.source.with_suffix(".txt").write_text(finish.nb_shared.format_sidecar(meta, "A hero image"),
                                                   encoding="utf-8")
        self.lock_path = self.project / finish.LOCK_FILE

    def tearDown(self):
        self.tmp.cleanup()

    def test_records_prompt_options_and_finishing_steps(self):
        out_file = self.project / "public" / "hero.webp"
        code, out, _ = run(self.source, "--size", "200x100", "--format", "webp", "-o", out_file, "--lock")
        self.assertEqual(code, 0, out)
        lock = json.loads(self.lock_path.read_text(encoding="utf-8"))
        entry = lock["assets"]["public/hero.webp"]
        self.assertEqual((entry["prompt"], entry["model"], entry["size"], entry["aspect"], entry["interaction_id"]),
                         ("A hero image", "2.1", "2K", "16:9", "v1_hero"))
        self.assertEqual(entry["finish"], {"size": "200x100", "keep": "center", "format": "webp", "quality": 82})
        self.assertEqual(entry["source_cost_usd"], 0.0512)
        self.assertEqual(entry["inputs"], ["refs/mascot.jpg"])  # no absolute paths in a committed file
        self.assertEqual(entry["brand"], ".nano-banana.json")
        self.assertNotIn(self.tmp.name, self.lock_path.read_text(encoding="utf-8"))
        self.assertEqual(len(entry["sha256"]), 64)

    def test_updates_an_entry_and_keeps_others(self):
        run(self.source, "--format", "png", "-o", self.project / "a.png", "--lock")
        run(self.source, "--format", "webp", "-o", self.project / "b.webp", "--lock")
        run(self.source, "--size", "100x", "-o", self.project / "a.png", "--lock")
        assets = json.loads(self.lock_path.read_text(encoding="utf-8"))["assets"]
        self.assertEqual(sorted(assets), ["a.png", "b.webp"])
        self.assertEqual(assets["a.png"]["finish"]["size"], "100x")

    def test_lock_goes_next_to_the_brand_kit(self):
        web = self.project / "web"
        web.mkdir()
        (web / ".nano-banana.json").write_text("{}", encoding="utf-8")
        run(self.source, "--format", "png", "-o", web / "public" / "x.png", "--lock")
        self.assertIn("public/x.png", json.loads((web / finish.LOCK_FILE).read_text(encoding="utf-8"))["assets"])

    def test_without_a_sidecar_only_the_finishing_is_recorded(self):
        plain = self.project / "plain.jpg"
        Image.new("RGB", (50, 50)).save(plain)
        code, _, err = run(plain, "--format", "webp", "-o", self.project / "plain.webp", "--lock")
        self.assertEqual(code, 0)
        self.assertIn("prompt and model are unknown", err)
        entry = json.loads(self.lock_path.read_text(encoding="utf-8"))["assets"]["plain.webp"]
        self.assertNotIn("prompt", entry)

    def test_icons_are_recorded_one_by_one(self):
        run(self.source, "--preset", "icons", "-o", self.project / "public", "--lock")
        assets = json.loads(self.lock_path.read_text(encoding="utf-8"))["assets"]
        self.assertEqual(sorted(assets), ["public/apple-touch-icon.png", "public/favicon.ico",
                                          "public/icon-192.png", "public/icon-512.png"])

    def test_damaged_lock_is_not_overwritten(self):
        self.lock_path.write_text("{oops", encoding="utf-8")
        code, _, _ = run(self.source, "--format", "png", "-o", self.project / "a.png", "--lock")
        self.assertIn("damaged", str(code))
        self.assertEqual(self.lock_path.read_text(encoding="utf-8"), "{oops")


if __name__ == "__main__":
    unittest.main()
