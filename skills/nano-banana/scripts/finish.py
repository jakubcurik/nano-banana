#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1"]
# ///
"""Finish generated images for the web: exact size, web format, transparent background, icon sets,
a numbered contact sheet of variants, a marked area or a mask for an edit, and the project's asset lockfile.

Run it with uv, which installs Pillow on the fly:
    uv run --script finish.py image.jpg --size 1200x630 --format webp
    uv run --script finish.py logo.jpg --transparent --format png
    uv run --script finish.py a.jpg b.jpg c.jpg d.jpg --grid
    uv run --script finish.py logo.jpg --preset icons -o public/
    uv run --script finish.py photo.jpg --mark 820,310,240,180
    uv run --script finish.py photo.jpg --mask-area 820,310,240,180
    uv run --script finish.py hero.jpg --size 1920x1080 --format webp -o public/hero.webp --lock

Steps for one image, in this order (each one optional):
  --transparent [COLOR]  make a flat background transparent. Without COLOR the color is taken from the
                         corners. Only background connected to the image border is removed, so the same
                         color inside the subject stays. It is a color key, not a matting model: soft
                         shadows, gradients and fine hair are not separated cleanly.
  --size WxH             scale and crop to exactly W x H pixels (cover fit). "1200x" or "x630" scales
                         to that width or height and keeps the aspect ratio.
  --keep                 which part to keep when cropping: center (default), top, bottom, left, right,
                         top-left, top-right, bottom-left, bottom-right.
  --format               webp, jpeg, png, avif (default: the input's format; png for a transparent JPEG).
  --preset og            the same as --size 1200x630, as WebP unless --format says otherwise.
  --preset icons         favicon.ico (16/32/48), apple-touch-icon.png (180), icon-192.png, icon-512.png
                         into a folder, plus the HTML <link> tags and the manifest "icons" entry.
  --lock                 record the result in the project's nano-banana.lock.json (prompt, model and
                         options from the image's sidecar .txt, plus these finishing steps).

Separate modes:
  --grid                 lay 2 or more images out in a numbered contact sheet (long side at most 1568 px).
  --mark X,Y,W,H         draw a box around that area on a copy, to point the model at the part to edit.
  --mask-area X,Y,W,H    write a binary PNG mask of the image's exact size, white inside the area(s) and black
                         elsewhere, for generate.py --mask (model 3 edits only the white area). Repeatable.

Images are read in their displayed orientation (EXIF rotation applied), as the API and viewers see them.

Results go next to the input unless -o gives a path. Nothing is written into the skill's own folder.
"""
import argparse
import hashlib
import json
import math
import re
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps, features

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import nb_shared  # noqa: E402  (next to this script; standard library only)

SKILL_DIR = HERE.parent
KEEP = {
    "center": (0.5, 0.5), "top": (0.5, 0.0), "bottom": (0.5, 1.0), "left": (0.0, 0.5), "right": (1.0, 0.5),
    "top-left": (0.0, 0.0), "top-right": (1.0, 0.0), "bottom-left": (0.0, 1.0), "bottom-right": (1.0, 1.0),
}
FORMATS = {"webp": "WEBP", "jpeg": "JPEG", "jpg": "JPEG", "png": "PNG", "avif": "AVIF"}
EXTENSIONS = {"WEBP": ".webp", "JPEG": ".jpg", "PNG": ".png", "AVIF": ".avif"}
ALPHA_FORMATS = {"WEBP", "PNG", "AVIF"}
GRID_MAX_SIDE = 1568  # Claude scales larger images down to this anyway, so the sheet arrives whole
GRID_GAP = 8
LOCK_FILE = "nano-banana.lock.json"
ICON_SIZES = {"favicon.ico": None, "apple-touch-icon.png": 180, "icon-192.png": 192, "icon-512.png": 512}
ICON_HTML = """<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">"""
ICON_MANIFEST = {"icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                           {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}


# ---------- parsing ----------

def parse_size(text):
    """'1200x630' -> (1200, 630); '1200x' -> (1200, None); 'x630' -> (None, 630)."""
    m = re.fullmatch(r"\s*(\d*)\s*[xX×]\s*(\d*)\s*", text or "")
    if not m or not (m.group(1) or m.group(2)):
        raise ValueError(f"Size must look like 1200x630, 1200x or x630, not {text!r}.")
    width, height = (int(v) if v else None for v in m.groups())
    if (width is not None and width < 1) or (height is not None and height < 1):
        raise ValueError("Width and height must be at least 1 pixel.")
    return width, height


def parse_color(text):
    """'#f0f0f0', 'f0f0f0' or '240,240,240' -> (240, 240, 240)."""
    text = text.strip()
    hex_match = re.fullmatch(r"#?([0-9a-fA-F]{6})", text)
    if hex_match:
        value = hex_match.group(1)
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    parts = [p.strip() for p in text.split(",")]
    if len(parts) == 3 and all(p.isdigit() and int(p) <= 255 for p in parts):
        return tuple(int(p) for p in parts)
    raise ValueError(f"Color must look like #f0f0f0 or 240,240,240, not {text!r}.")


def parse_box(text, option="--mark"):
    """'820,310,240,180' -> (820, 310, 240, 180): left, top, width, height in pixels."""
    parts = [p.strip() for p in (text or "").split(",")]
    if len(parts) != 4 or not all(p.isdigit() for p in parts):
        raise ValueError(f"{option} needs X,Y,W,H in pixels (left, top, width, height), not {text!r}.")
    x, y, w, h = (int(p) for p in parts)
    if w < 1 or h < 1:
        raise ValueError("The marked area needs a width and height of at least 1 pixel.")
    return x, y, w, h


# ---------- single-image steps ----------

def resize(image, width, height, keep="center"):
    """Cover fit to exactly width x height, or a proportional scale when one side is None."""
    if width and height:
        return ImageOps.fit(image, (width, height), Image.Resampling.LANCZOS, centering=KEEP[keep])
    if width:
        height = max(1, round(image.height * width / image.width))
    else:
        width = max(1, round(image.width * height / image.height))
    return image.resize((width, height), Image.Resampling.LANCZOS)


def corner_color(image):
    """The background color guessed from the four corners (their per-channel median)."""
    rgb = image.convert("RGB")
    w, h = rgb.size
    corners = [rgb.getpixel(xy) for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
    return tuple(sorted(c[i] for c in corners)[1] for i in range(3))


def distance_map(rgb, color):
    """Per pixel, the largest channel difference to `color` (0 = same color), as an L image."""
    flat = Image.new("RGB", rgb.size, color)
    r, g, b = ImageChops.difference(rgb, flat).split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b)


def remove_background(image, color=None, tolerance=24):
    """Make the background transparent: pixels within `tolerance` of `color` that connect to the border.

    Edge pixels next to the removed area get partial transparency, which softens the outline a little.
    Returns (RGBA image, color used, share of pixels removed).
    """
    color = color or corner_color(image)
    rgba = image.convert("RGBA")
    distance = distance_map(rgba.convert("RGB"), color)
    close = distance.point(lambda v: 255 if v <= tolerance else 0)
    w, h = close.size
    # A one-pixel frame of "close" joins every border pixel that matches, so a single flood fill from the
    # corner reaches all border-connected background (instead of one fill per border pixel).
    framed = ImageOps.expand(close, border=1, fill=255)
    ImageDraw.floodfill(framed, (0, 0), 128)
    background = framed.crop((1, 1, w + 1, h + 1)).point(lambda v: 255 if v == 128 else 0)
    edge = ImageChops.subtract(background.filter(ImageFilter.MaxFilter(3)), background)
    ramp = distance.point(lambda v: 0 if v <= tolerance else min(255, (v - tolerance) * 255 // max(tolerance, 1)))
    alpha = rgba.getchannel("A")
    alpha = Image.composite(ImageChops.multiply(alpha, ramp), alpha, edge)
    alpha = Image.composite(Image.new("L", alpha.size, 0), alpha, background)
    rgba.putalpha(alpha)
    removed = background.histogram()[255] / (w * h)
    return rgba, color, removed


def flatten(image, background=(255, 255, 255)):
    """An RGB image with any transparency filled with `background`."""
    if image.mode not in ("RGBA", "LA", "P"):
        return image.convert("RGB")
    image = image.convert("RGBA")
    flat = Image.new("RGB", image.size, background)
    flat.paste(image, mask=image.getchannel("A"))
    return flat


def save(image, path, fmt, quality):
    if fmt == "JPEG":
        flatten(image).save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    elif fmt == "PNG":
        image.save(path, "PNG", optimize=True)
    elif fmt == "WEBP":
        image.save(path, "WEBP", quality=quality, method=6)
    else:
        image.save(path, fmt, quality=quality)


def output_path(source, out, fmt, size_label, transparent):
    if out:
        return Path(out)
    suffix = "-".join(part for part in (size_label, "transparent" if transparent else None) if part) or "web"
    return source.with_name(f"{source.stem}-{suffix}{EXTENSIONS[fmt]}")


def refuse_unsafe(path, sources=()):
    """Stop before writing over an input or into the skill's own folder."""
    resolved = Path(path).resolve()
    if any(resolved == Path(s).resolve() for s in sources):
        sys.exit("The output would overwrite the input; pass another path with -o.")
    if resolved.is_relative_to(SKILL_DIR):
        sys.exit(f"Refusing to write into the skill's folder ({SKILL_DIR}); pass -o with a project path.")


# ---------- contact sheet ----------

def grid_shape(n):
    """(columns, rows) for n tiles: a row up to 3, then 2x2, 3x2, 3x3, then as square as possible."""
    cols = n if n <= 3 else 2 if n == 4 else 3 if n <= 9 else math.ceil(math.sqrt(n))
    return cols, math.ceil(n / cols)


def label_font(size):
    try:
        return ImageFont.load_default(size=size)
    except (TypeError, OSError):  # Pillow without FreeType: the small bitmap font
        return ImageFont.load_default()


def checkerboard(size, square=12, light=(236, 236, 236), dark=(198, 198, 198)):
    """A grey checkerboard, the usual backdrop that shows where an image is transparent."""
    board = Image.new("RGB", size, light)
    draw = ImageDraw.Draw(board)
    for y in range(0, size[1], square):
        for x in range((y // square) % 2 * square, size[0], square * 2):
            draw.rectangle((x, y, x + square - 1, y + square - 1), fill=dark)
    return board


def on_checkerboard(image):
    """An RGB copy with transparent parts shown over a checkerboard (opaque images are returned as RGB)."""
    if image.mode not in ("RGBA", "LA", "P") or image.convert("RGBA").getextrema()[3][0] == 255:
        return image.convert("RGB")
    rgba = image.convert("RGBA")
    board = checkerboard(rgba.size)
    board.paste(rgba, mask=rgba.getchannel("A"))
    return board


def make_grid(images, max_side=GRID_MAX_SIDE, gap=GRID_GAP):
    """A numbered contact sheet; tiles share the first image's aspect ratio, others are fitted inside.
    Transparent images (layers, cutouts) sit on a checkerboard so their edges stay visible."""
    cols, rows = grid_shape(len(images))
    aspect = images[0].width / images[0].height
    cell_w = min((max_side - gap * (cols + 1)) / cols, (max_side - gap * (rows + 1)) / rows * aspect)
    cell_w, cell_h = int(cell_w), int(cell_w / aspect)
    sheet = Image.new("RGB", (cols * cell_w + gap * (cols + 1), rows * cell_h + gap * (rows + 1)), (32, 32, 32))
    draw = ImageDraw.Draw(sheet)
    font = label_font(max(14, min(cell_w, cell_h) // 10))
    for i, image in enumerate(images):
        col, row = i % cols, i // cols
        x0, y0 = gap + col * (cell_w + gap), gap + row * (cell_h + gap)
        tile = ImageOps.contain(on_checkerboard(image), (cell_w, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(tile, (x0 + (cell_w - tile.width) // 2, y0 + (cell_h - tile.height) // 2))
        text = str(i + 1)
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        pad = max(4, (bottom - top) // 3)
        box = (x0 + pad, y0 + pad, x0 + pad * 3 + right - left, y0 + pad * 3 + bottom - top)
        draw.rounded_rectangle(box, radius=pad, fill=(0, 0, 0), outline=(255, 255, 255), width=2)
        draw.text((box[0] + pad - left, box[1] + pad - top), text, font=font, fill=(255, 255, 255))
    return sheet


# ---------- icon set ----------

def make_icons(image, out_dir, background=(255, 255, 255)):
    """Write the icon set into out_dir and return the paths. A non-square image is center-cropped."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    side = min(image.size)
    square = ImageOps.fit(image.convert("RGBA"), (side, side), Image.Resampling.LANCZOS)
    paths = []
    for name, size in ICON_SIZES.items():
        path = out_dir / name
        if size is None:
            square.save(path, "ICO", sizes=[(16, 16), (32, 32), (48, 48)])
        elif name == "apple-touch-icon.png":  # iOS paints transparency black, so fill it
            flatten(square.resize((size, size), Image.Resampling.LANCZOS), background).save(path, "PNG", optimize=True)
        else:
            square.resize((size, size), Image.Resampling.LANCZOS).save(path, "PNG", optimize=True)
        paths.append(path)
    return paths, side


# ---------- marked area ----------

def draw_mark(image, box, color=(255, 0, 0)):
    """A copy with a rectangle drawn just outside the area (x, y, w, h); the area itself stays untouched."""
    x, y, w, h = box
    if x + w > image.width or y + h > image.height:
        raise ValueError(f"The area {x},{y},{w},{h} reaches outside the image ({image.width}x{image.height}).")
    line = max(3, round(max(image.size) / 200))
    marked = flatten(image)
    ImageDraw.Draw(marked).rectangle(
        (max(0, x - line), max(0, y - line), min(image.width - 1, x + w + line - 1),
         min(image.height - 1, y + h + line - 1)), outline=color, width=line)
    return marked


def make_mask(size, boxes):
    """A binary mask (mode L): white (255) inside the boxes, black elsewhere, exactly `size`."""
    width, height = size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for x, y, w, h in boxes:
        if x + w > width or y + h > height:
            raise ValueError(f"The area {x},{y},{w},{h} reaches outside the image ({width}x{height}).")
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill=255)
    return mask


# ---------- lockfile ----------

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def project_relative(path, root):
    """A path relative to the project root (as recorded at generation, relative to that run's folder), or
    just the file name when it lies outside the project."""
    path = Path(path)
    resolved = path.resolve() if path.is_absolute() or path.exists() else None
    if resolved and resolved.is_relative_to(Path(root).resolve()):
        return resolved.relative_to(Path(root).resolve()).as_posix()
    return path.as_posix() if not path.is_absolute() else path.name


def record_lock(outputs, source, finish_params, today=None):
    """Add or update the outputs in the project's nano-banana.lock.json; returns (lock path, warning)."""
    root = nb_shared.project_root(Path(outputs[0]).resolve().parent)
    lock_path = root / LOCK_FILE
    lock = {"version": 1, "assets": {}}
    if lock_path.is_file():
        try:
            lock = json.loads(lock_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            sys.exit(f"{lock_path} is damaged ({exc}); fix it before recording more assets.")
        lock.setdefault("assets", {})
    meta = nb_shared.read_sidecar(source)
    if meta:  # the lockfile is committed: no absolute paths from somebody's disk
        meta["inputs"] = [project_relative(p, root) for p in meta["inputs"]]
        meta["brand"] = project_relative(meta["brand"], root) if meta["brand"] else None
        meta["mask"] = project_relative(meta["mask"], root) if meta["mask"] else None
    warning = None if meta else (f"{Path(source).with_suffix('.txt')} is missing, so the prompt and model are "
                                 "unknown; only the finishing steps were recorded.")
    for output in outputs:
        try:
            key = Path(output).resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            sys.exit(f"{output} is outside the project ({root}); the lockfile records project files only.")
        entry = {"source": Path(source).name, "finish": finish_params, "sha256": sha256(output),
                 "created": (today or date.today()).isoformat()}
        if meta:
            entry.update({k: meta[k] for k in ("prompt", "model", "size", "aspect", "thinking", "search", "inputs",
                                               "task", "background", "mask", "video")})
            # the cost of generating the source image; several files finished from one source repeat it
            entry.update({"interaction_id": meta["id"], "follows": meta["follows"], "batch_job": meta["batch_job"],
                          "brand": meta["brand"], "source_cost_usd": meta["cost"]})
        lock["assets"][key] = {k: v for k, v in entry.items() if v not in (None, [], False)}
    nb_shared.atomic_write_json(lock_path, lock, sort_keys=True)
    return lock_path, warning


# ---------- command line ----------

def build_parser():
    ap = argparse.ArgumentParser(description="Finish images for the web: exact size, web format, transparency, "
                                             "icon sets, contact sheets, marked areas, asset lockfile.")
    ap.add_argument("inputs", nargs="+", metavar="input", help="image to finish (several only with --grid)")
    ap.add_argument("-o", "--out", help="output file, or folder for --preset icons (default: next to the input)")
    ap.add_argument("--size", help="WxH for an exact size (cover fit and crop), or 1200x / x630 to scale")
    ap.add_argument("--keep", choices=KEEP, default="center", help="which part to keep when cropping")
    ap.add_argument("--format", choices=sorted(FORMATS), help="output format (default: the input's)")
    ap.add_argument("--quality", type=int, default=82, help="quality for webp, jpeg and avif, 1-100 (default 82)")
    ap.add_argument("--transparent", nargs="?", const="auto", metavar="COLOR",
                    help="make a flat background transparent (color from the corners, or e.g. #f0f0f0)")
    ap.add_argument("--tolerance", type=int, default=24,
                    help="how far a pixel may differ from the background color, 0-255 per channel (default 24)")
    ap.add_argument("--preset", choices=["icons", "og"],
                    help="icons: favicon.ico, apple-touch-icon.png, icon-192.png, icon-512.png into a folder; "
                         "og: 1200x630 social image")
    ap.add_argument("--background", default="#ffffff",
                    help="fill for transparency where a format or icon cannot keep it (default #ffffff)")
    ap.add_argument("--grid", action="store_true", help="numbered contact sheet of 2 or more images")
    ap.add_argument("--mark", metavar="X,Y,W,H", help="draw a box around this area on a copy (for an edit)")
    ap.add_argument("--mark-color", default="#ff0000", help="color of the --mark box (default #ff0000)")
    ap.add_argument("--mask-area", action="append", metavar="X,Y,W,H",
                    help="write a binary PNG mask (white = edit) of the image's size for generate.py --mask; "
                         "repeat for several areas")
    ap.add_argument("--lock", action="store_true",
                    help=f"record the result in the project's {LOCK_FILE} (from the input's sidecar .txt)")
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    sources = [Path(p) for p in a.inputs]
    for source in sources:
        if not source.is_file():
            sys.exit(f"Input image not found: {source}")
    if not 1 <= a.quality <= 100:
        sys.exit("--quality must be between 1 and 100.")
    if not 0 <= a.tolerance <= 255:
        sys.exit("--tolerance must be between 0 and 255.")
    try:
        width, height = parse_size(a.size) if a.size else (None, None)
        key = parse_color(a.transparent) if a.transparent not in (None, "auto") else None
        background = parse_color(a.background)
        mark_color = parse_color(a.mark_color)
        box = parse_box(a.mark) if a.mark else None
        mask_boxes = [parse_box(b, "--mask-area") for b in a.mask_area or []]
    except ValueError as exc:
        sys.exit(str(exc))

    steps = {"--size": a.size, "--transparent": a.transparent, "--preset": a.preset, "--lock": a.lock}
    if a.grid:
        clash = [name for name, value in {**steps, "--mark": a.mark, "--mask-area": a.mask_area}.items() if value]
        if clash:
            sys.exit(f"--grid only lays images out; it cannot be combined with {', '.join(clash)}.")
        if len(sources) < 2:
            sys.exit("--grid needs at least 2 images.")
        return run_grid(a, sources)
    if len(sources) > 1:
        sys.exit("Several input images need --grid. Finish them one at a time otherwise.")
    if a.mark and a.mask_area:
        sys.exit("Use --mark (a box the model sees) or --mask-area (a mask for --mask), not both.")
    if a.mark:
        clash = [name for name, value in steps.items() if value]
        if clash:
            sys.exit(f"--mark only draws the box; it cannot be combined with {', '.join(clash)}.")
        return run_mark(a, sources[0], box, mark_color)
    if a.mask_area:
        clash = [name for name, value in {**steps, "--format": a.format}.items() if value]
        if clash:
            sys.exit(f"--mask-area only writes the mask (always PNG); it cannot be combined with {', '.join(clash)}.")
        return run_mask(a, sources[0], mask_boxes)
    if not any((a.size, a.format, a.transparent, a.preset, a.out)):
        sys.exit("Nothing to do: give --size, --format, --transparent, --preset, --grid, --mark, --mask-area or -o.")
    if a.preset == "icons":
        if a.size or a.format:
            sys.exit("--preset icons sets its own sizes and formats; drop --size and --format.")
        return run_icons(a, sources[0], key, background)
    if a.preset == "og":
        if a.size:
            sys.exit("--preset og is 1200x630 already; drop --size.")
        width, height, a.size = 1200, 630, "1200x630"
        out_suffix = Path(a.out).suffix.lower().lstrip(".") if a.out else ""
        a.format = a.format or (None if out_suffix in FORMATS else "webp")
    return run_single(a, sources[0], width, height, key, background)


def open_image(path):
    """The image as displayed: a camera JPEG with an EXIF rotation comes back upright."""
    image = Image.open(path)
    image.load()
    fmt = image.format
    image = ImageOps.exif_transpose(image)
    image.format = fmt  # exif_transpose returns a copy without it; run_single uses it as the default format
    return image


def run_single(a, source, width, height, key, background):
    image = open_image(source)
    out_suffix = Path(a.out).suffix.lower().lstrip(".") if a.out else ""
    if a.format and out_suffix in FORMATS and FORMATS[out_suffix] != FORMATS[a.format]:
        sys.exit(f"-o {a.out} does not match --format {a.format}.")
    if a.format:
        fmt = FORMATS[a.format]
    elif out_suffix in FORMATS:
        fmt = FORMATS[out_suffix]
    else:
        fmt = image.format or "PNG"
    if fmt not in EXTENSIONS:
        fmt = "PNG"
    if a.transparent and fmt not in ALPHA_FORMATS:
        if a.format or out_suffix in FORMATS:
            sys.exit("JPEG cannot store transparency; use png, webp or avif.")
        fmt = "PNG"
    if fmt == "AVIF" and not features.check("avif"):
        sys.exit("This Pillow build cannot write AVIF; use webp, or install Pillow 11.3 or newer.")

    if a.transparent:
        image = apply_transparency(image, key, a.tolerance)
    if width or height:
        image = resize(image, width, height, a.keep)
    if fmt == "JPEG":
        image = flatten(image, background)

    path = output_path(source, a.out, fmt, a.size and f"{image.width}x{image.height}", bool(a.transparent))
    refuse_unsafe(path, [source])
    path.parent.mkdir(parents=True, exist_ok=True)
    save(image, path, fmt, a.quality)
    print(f"Saved: {path} ({image.width}x{image.height}, {fmt}, {path.stat().st_size / 1024:.0f} KB)")
    if a.lock:
        params = {"size": a.size, "keep": a.keep if width and height else None, "format": fmt.lower(),
                  "quality": a.quality if fmt != "PNG" else None, "transparent": a.transparent, "preset": a.preset}
        lock(a, [path], source, params)


def apply_transparency(image, key, tolerance):
    image, used, removed = remove_background(image, key, tolerance)
    print(f"Background #{used[0]:02x}{used[1]:02x}{used[2]:02x} made transparent: {removed:.0%} of the pixels.")
    if removed < 0.05:
        print("Warning: hardly anything was removed. The background may not be one flat color; try "
              "--transparent with the exact color or a higher --tolerance.", file=sys.stderr)
    return image


def lock(a, outputs, source, params):
    lock_path, warning = record_lock(outputs, source, {k: v for k, v in params.items() if v is not None})
    if warning:
        print(f"Warning: {warning}", file=sys.stderr)
    print(f"Recorded in {lock_path}: " + ", ".join(Path(p).name for p in outputs))


def run_icons(a, source, key, background):
    image = open_image(source)
    if a.transparent:
        image = apply_transparency(image, key, a.tolerance)
    out_dir = Path(a.out) if a.out else source.with_name(f"{source.stem}-icons")
    refuse_unsafe(out_dir, [source])
    if image.width != image.height:
        print(f"Note: the image is {image.width}x{image.height}; the icons use its centered square.",
              file=sys.stderr)
    paths, side = make_icons(image, out_dir, background)
    if side < 512:
        print(f"Warning: the square is only {side} px, so icon-512.png is scaled up; generate the master at "
              "1K or more.", file=sys.stderr)
    for path in paths:
        print(f"Saved: {path}")
    print("\nPut the files in the site's root folder and add to <head>:\n" + ICON_HTML)
    print("\nIn manifest.webmanifest:\n" + json.dumps(ICON_MANIFEST, indent=2))
    if a.lock:
        lock(a, paths, source, {"preset": "icons", "transparent": a.transparent})


def run_grid(a, sources):
    images = [open_image(p) for p in sources]
    sheet = make_grid(images)
    fmt = FORMATS[a.format] if a.format else "JPEG"
    path = Path(a.out) if a.out else sources[0].with_name(f"{sources[0].stem}-grid{EXTENSIONS[fmt]}")
    refuse_unsafe(path, sources)
    path.parent.mkdir(parents=True, exist_ok=True)
    save(sheet, path, fmt, a.quality)
    print(f"Saved: {path} ({sheet.width}x{sheet.height}, {len(images)} images)")
    for i, source in enumerate(sources, 1):
        print(f"{i}: {source}")


def run_mark(a, source, box, color):
    image = open_image(source)
    try:
        marked = draw_mark(image, box, color)
    except ValueError as exc:
        sys.exit(str(exc))
    fmt = FORMATS[a.format] if a.format else "JPEG"
    path = Path(a.out) if a.out else source.with_name(f"{source.stem}-marked{EXTENSIONS[fmt]}")
    refuse_unsafe(path, [source])
    path.parent.mkdir(parents=True, exist_ok=True)
    save(marked, path, fmt, max(a.quality, 92))
    x, y, w, h = box
    print(f"Saved: {path} (box around {w}x{h} px at {x},{y})")
    print("Pass it with -i and refer to \"the area inside the red box\" (or the color you chose); ask the model to "
          "remove the box. Check the result: the model may do less than asked.")


def run_mask(a, source, boxes):
    image = open_image(source)
    try:
        mask = make_mask(image.size, boxes)
    except ValueError as exc:
        sys.exit(str(exc))
    path = Path(a.out) if a.out else source.with_name(f"{source.stem}-mask.png")
    if path.suffix.lower() != ".png":
        sys.exit("A mask must be a PNG (Google rejects lossy masks); give -o a .png path.")
    refuse_unsafe(path, [source])
    path.parent.mkdir(parents=True, exist_ok=True)
    mask.save(path, "PNG", optimize=True)
    share = mask.histogram()[255] / (mask.width * mask.height)
    print(f"Saved: {path} ({mask.width}x{mask.height}, white area {share:.1%} of the image)")
    over = image.width * image.height > 2048 * 2048 * 1.05 or min(image.size) < 512
    if over:
        print("Warning: masked edits take images from 512x512 up to 2K. Scale the image first (--size 2048x) and "
              "make the mask from that copy.", file=sys.stderr)
    print(f'Edit with: generate.py "what to do inside the area" -i "{source}" --mask "{path}" (model 3). Include '
          "everything that should change in the white area; the edge may be blended a little.")


if __name__ == "__main__":
    main()
