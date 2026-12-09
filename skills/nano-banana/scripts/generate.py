#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["google-genai>=3.8,<4"]
# ///
"""Generate and edit images with Google's Nano Banana models (Gemini API).

Run it with uv, which installs google-genai on the fly:
    uv run --script generate.py "your prompt" [options]

Regular generation uses the Interactions API (client.interactions.create, v1beta), which
Google recommends for the Nano Banana models. --batch uses the Batch API, which
still takes the generateContent format; a submitted job is recorded in the output
folder (batch-jobs.json) and collected with --batch-result, in the same run or later.

Model 3 (Nano Banana 3, the default) adds transparent PNGs (--background transparent), hard-mask edits
(--mask), direct upscaling to 2K/4K/8K (--upscale), layer decomposition (--layers), layered SVG (--svg),
8K output and exact pixel sizes (-s 1920x1080). Calls that return several images (layers, several
cutouts) save every image and split the call's cost between them.

The API key is read from GEMINI_API_KEY (or GOOGLE_API_KEY), otherwise from
~/.config/nano-banana/api-key.

Every billed call is written to a per-user spending ledger (see nb_shared.py), which feeds the
"today / this month" summary and the optional --daily-limit. A project's .nano-banana.json (brand
kit) supplies the default model, size and aspect ratio.
"""
import argparse
import base64
import json
import math
import mimetypes
import os
import re
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import nb_shared  # noqa: E402  (next to this script; standard library only)

CATALOG = json.loads((HERE / "models.json").read_text(encoding="utf-8"))
MODELS = CATALOG["models"]
DEFAULT_MODEL = "3"
DEFAULT_SIZE = "1K"
DEFAULT_UPSCALE_SIZE = "2K"  # Google's default for --upscale
UPSCALE_SIZES = ("2K", "4K", "8K")
BACKGROUNDS = ("auto", "transparent", "opaque")
LAYER_COUNTS = range(3, 7)  # Google: 3 to 6 full-canvas layers, the inpainted background first
MAX_LAYER_IMAGES = 6
TIMEOUT_SECONDS = 600  # Google asks for at least 300 s for layers, SVG, 4K/8K and upscaling
# Exact pixel sizes on model 3 (-s 1920x1080): about 0.26 to 4.2 megapixels, up to 1 MP billed as 1K, above as 2K.
CUSTOM_MIN_PIXELS = 512 * 512
CUSTOM_MAX_PIXELS = 2048 * 2048
CUSTOM_1K_PIXELS = 1024 * 1024
MASK_MIN_PIXELS = 512 * 512
MASK_MAX_PATCHES = 4096  # the 2K tier in 32 px patches (2048x2048, 2720x1530 ...)
UPSCALE_8K_MIN_PATCHES = 2048  # 8K upscaling needs a 2K-tier input
VIDEO_MIME = {".mp4": "video/mp4", ".mpeg": "video/mpeg", ".mpg": "video/mpg", ".mov": "video/mov",
              ".avi": "video/avi", ".webm": "video/webm", ".wmv": "video/wmv", ".3gp": "video/3gpp",
              ".flv": "video/x-flv"}
YOUTUBE = re.compile(r"https?://(www\.|m\.)?(youtube\.com/(watch|shorts/)|youtu\.be/)\S+")
LAYERS_PROMPT = ("Decompose this image into {count} separate full-canvas registered layers, keeping every element "
                 "at its exact original pixel coordinates and scale (do not re-center, enlarge, or crop any layer): "
                 "first the clean, fully inpainted background with all foreground subjects and text removed, then "
                 "each main foreground subject, object or text group isolated on a transparent background.")

ASPECT_RATIOS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9",
                 "1:4", "4:1", "1:8", "8:1"]
EXTREME_RATIOS = {"1:4", "4:1", "1:8", "8:1"}
KEY_FILE = Path.home() / ".config" / "nano-banana" / "api-key"
LAST_ID_FILE = "last-interaction.txt"
CNB_URL = ("https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/"
           "kurzy-devizoveho-trhu/denni_kurz.txt")
IMAGE_FORMATS = {"png": "image/png", "jpeg": "image/jpeg"}
DEFAULT_MAX_COST = 0.50  # USD; above this the script stops until the user raises --max-cost
DEFAULT_CURRENCY = "USD"
DEFAULT_OUT = ".cache/nano-banana"
# Google's own CLI caps inline input images at about 14 MB raw: a request body is limited to 20 MB
# and base64 makes the images a third bigger.
MAX_INPUT_BYTES = 14_000_000
BATCH_FILE = "batch-jobs.json"
DEFAULT_WAIT_MINUTES = 8  # stays under the 10-minute limit many agents put on one shell call
POLL_SECONDS = 20
FINAL_STATES = {"JOB_STATE_SUCCEEDED", "JOB_STATE_FAILED", "JOB_STATE_CANCELLED", "JOB_STATE_EXPIRED"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".txt"}
# Explicit, because mimetypes does not know .avif on Python 3.11 and Windows registries vary.
INPUT_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
              ".avif": "image/avif", ".heic": "image/heic", ".heif": "image/heif", ".gif": "image/gif"}
CONFIG_FILE = Path.home() / ".config" / "nano-banana" / "config.json"
CNB_CACHE_FILE = "cnb-rates.txt"
CNB_TTL_SECONDS = 12 * 3600  # by the file's age: the table's own date stays old over weekends and holidays


# ---------- money ----------

def cnb_rates(text):
    """{currency: CZK per unit} from the CNB daily table, plus the table's date; ({}, None) if unreadable."""
    lines = text.splitlines()
    czk = {"CZK": 1.0}
    for line in lines[2:]:
        parts = line.split("|")
        if len(parts) == 5:
            try:
                czk[parts[3]] = float(parts[4].replace(",", ".")) / int(parts[2])
            except ValueError:
                continue
    if "USD" not in czk or not lines:
        return {}, None
    return czk, lines[0].split(" #")[0]


def cnb_table(fetch=None, now=None):
    """The CNB table as (text, note). A cached copy younger than CNB_TTL_SECONDS is used without a download;
    when the download fails an older copy is used with a note. (None, None) when there is nothing at all."""
    path = nb_shared.cache_dir() / CNB_CACHE_FILE
    now = time.time() if now is None else now
    if path.is_file() and now - path.stat().st_mtime < CNB_TTL_SECONDS:
        return path.read_text(encoding="utf-8"), None
    try:
        text = (fetch or _download_cnb)()
        if cnb_rates(text)[0]:
            try:
                nb_shared.atomic_write_text(path, text)
            except OSError:
                pass  # no cache this time; the rate is still good
            return text, None
    except Exception:
        pass
    if path.is_file():
        return path.read_text(encoding="utf-8"), "cached copy, the CNB was unreachable"
    return None, None


def _download_cnb():
    with urllib.request.urlopen(CNB_URL, timeout=5) as r:
        return r.read().decode("utf-8")


def fx_rate(code, fetch=None):
    """Units of `code` per 1 USD, from the Czech National Bank daily table. None if unavailable."""
    code = code.upper()
    if code == "USD":
        return 1.0, "USD"
    text, note = cnb_table(fetch)
    czk, date = cnb_rates(text or "")
    if code not in czk:
        return None
    label = f"CNB rate of {date}" + (f", {note}" if note else "")
    return czk["USD"] / czk[code], label


def money(usd, fx, code):
    """Format a USD amount, with a converted amount when an exchange rate is available."""
    text = f"{usd:.4f} USD"
    if fx and code.upper() != "USD":
        text += f" (~ {usd * fx[0]:.2f} {code.upper()}, {fx[1]})"
    return text


# ---------- setup ----------

def api_key():
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not key:
        sys.exit(f"Missing API key. Set GEMINI_API_KEY or save the key to {KEY_FILE}. "
                 "Create one at https://aistudio.google.com/apikey (billing must be enabled: "
                 "image models have no free tier).")
    return key


def apply_settings(a, env=None, config_file=None, brand=None):
    """Fill in the settings the command line left open.

    --currency, --max-cost and --daily-limit: command line first, then the environment variables
    NANO_BANANA_CURRENCY / NANO_BANANA_MAX_COST / NANO_BANANA_DAILY_LIMIT, then
    ~/.config/nano-banana/config.json ({"currency": "EUR", "max_cost": 1.0, "daily_limit": 3}), then the
    built-in defaults (USD, 0.50, no daily limit).

    --model, --size and --aspect: command line first, then the project's brand kit, then the defaults.
    The brand kit's aspect ratio is used only for new images; an edit keeps its input's shape.
    """
    env = os.environ if env is None else env
    config_file = CONFIG_FILE if config_file is None else Path(config_file)
    config = {}
    if config_file.is_file():
        try:
            config = json.loads(config_file.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            sys.exit(f"Cannot read {config_file}: {exc}")
        if not isinstance(config, dict):
            sys.exit(f"{config_file} must hold a JSON object such as {{\"currency\": \"EUR\", \"max_cost\": 1.0}}.")

    def first(*values):
        return next((v for v in values if v not in (None, "")), None)

    a.currency = str(first(a.currency, env.get("NANO_BANANA_CURRENCY"), config.get("currency"),
                           DEFAULT_CURRENCY)).strip().upper()
    max_cost = first(a.max_cost, env.get("NANO_BANANA_MAX_COST"), config.get("max_cost"), DEFAULT_MAX_COST)
    try:
        a.max_cost = float(max_cost)
    except (TypeError, ValueError):
        sys.exit(f"The cost limit must be a number in USD, got {max_cost!r} "
                 "(from NANO_BANANA_MAX_COST or the config file).")
    daily = first(a.daily_limit, env.get("NANO_BANANA_DAILY_LIMIT"), config.get("daily_limit"))
    try:
        a.daily_limit = None if daily is None else float(daily)
    except (TypeError, ValueError):
        sys.exit(f"The daily limit must be a number in USD, got {daily!r} "
                 "(from NANO_BANANA_DAILY_LIMIT or the config file).")

    brand = brand or {}
    a.brand_path = str(brand["path"]) if brand.get("path") else None
    a.model = first(a.model, brand.get("model"), DEFAULT_MODEL)
    upscale = getattr(a, "upscale", False)
    # Upscaling has its own default target (2K); the brand kit's size is meant for new images.
    a.size = nb_shared.normalize_size(first(a.size, None if upscale else brand.get("size"),
                                            DEFAULT_UPSCALE_SIZE if upscale else DEFAULT_SIZE))
    is_edit = bool(a.image or a.follow_up)
    a.aspect = first(a.aspect, None if is_edit else brand.get("aspect"))
    if getattr(a, "layers", None) is not None and not a.thinking:
        a.thinking = "high"  # Google's advice for clean layer boundaries; -t overrides it
    return a


def models_with(test):
    return ", ".join(key for key, m in MODELS.items() if test(m))


def has_feature(model, name):
    return name in model.get("features", ())


def custom_size(size):
    """(width, height) for an exact pixel size such as "1920x1080", else None."""
    match = nb_shared.CUSTOM_SIZE.fullmatch(size or "")
    return (int(match.group(1)), int(match.group(2))) if match else None


def price_tier(a):
    """The size whose price applies: the size itself, or 1K / 2K for an exact pixel size."""
    custom = custom_size(a.size)
    if custom:
        return "1K" if custom[0] * custom[1] <= CUSTOM_1K_PIXELS * 1.05 else "2K"
    return a.size


def task_of(a):
    """The special task of this run (upscale, svg, layers) or None for normal generation and edits."""
    if getattr(a, "upscale", False):
        return "upscale"
    if getattr(a, "svg", False):
        return "svg"
    return "layers" if getattr(a, "layers", None) is not None else None


def check(a, model):
    """Return a list of problems with the requested option combination."""
    errors = []
    task = task_of(a)
    if sum(bool(x) for x in (a.upscale, a.svg, a.layers is not None, a.mask)) > 1:
        errors.append("--upscale, --svg, --layers and --mask are separate tasks; use one per run.")
    for flag, feature in (("--upscale", "upscale"), ("--svg", "svg"), ("--layers", "layers"),
                          ("--mask", "mask"), ("--background", "background"), ("--video", "video")):
        used = getattr(a, flag.lstrip("-"))
        if used is not None and used is not False and not has_feature(model, feature):  # --layers alone is 0
            errors.append(f"{flag} needs a model that supports it: {models_with(lambda m: has_feature(m, feature))}.")
    if a.upscale:
        if a.prompt:
            errors.append("--upscale takes images only, no prompt (Google rejects text with it). The model enriches "
                          "the detail by itself.")
    elif not a.prompt:
        errors.append("Give a prompt, or --prompt-file.")
    custom = custom_size(a.size)
    if custom:
        width, height = custom
        if not has_feature(model, "custom_size"):
            errors.append(f"Exact pixel sizes such as {a.size} need model "
                          f"{models_with(lambda m: has_feature(m, 'custom_size'))}.")
        elif not (CUSTOM_MIN_PIXELS * 0.95 <= width * height <= CUSTOM_MAX_PIXELS * 1.05
                  and max(width, height) <= 8 * min(width, height)):
            errors.append(f"An exact size must have about 0.26 to 4.2 megapixels (512x512 to 2048x2048) and an aspect "
                          f"ratio within 1:8 to 8:1; {a.size} is outside. Use 1K/2K/4K/8K and finish.py --size.")
        if a.aspect:
            errors.append(f"An exact size ({a.size}) sets the shape already; drop -a.")
        if a.upscale or a.batch:
            errors.append(f"An exact size ({a.size}) cannot be combined with --upscale or --batch.")
    elif a.size not in model["sizes"]:
        errors.append(f"Model {a.model} does not support size {a.size}. Options: {', '.join(model['sizes'])}"
                      + (", or an exact size such as 1920x1080." if has_feature(model, "custom_size") else "."))
    if a.aspect in EXTREME_RATIOS and not model["extreme_aspect_ratios"]:
        errors.append(f"Aspect ratio {a.aspect} is only supported by models "
                      f"{models_with(lambda m: m['extreme_aspect_ratios'])}.")
    if a.background == "transparent" and a.format == "jpeg":
        errors.append("JPEG has no alpha channel: --background transparent needs png (the default for it).")
    errors += task_problems(a, task)
    if a.mask:
        errors += mask_problems(a)
    if a.video:
        errors += video_problems(a)
    if a.thinking and a.thinking not in model["thinking"]:
        options = ", ".join(model["thinking"]) or "none (this model always thinks)"
        errors.append(f"Model {a.model} does not support thinking level {a.thinking}. Options: {options}.")
    if a.format and a.format not in model.get("output_formats", IMAGE_FORMATS):
        errors.append(f"Model {a.model} only returns {', '.join(model['output_formats'])} (the API rejects "
                      f"--format {a.format}). Convert afterwards instead, e.g. scripts/finish.py IMAGE --format png.")
    if a.search and not model["search"]:
        errors.append(f"Model {a.model} does not support Google Search grounding.")
    if len(a.image) > model["max_input_images"]:
        errors.append(f"At most {model['max_input_images']} input images are allowed.")
    for path in a.image:
        if not Path(path).is_file():
            errors.append(f"Input image not found: {path}")
    local_video = [a.video] if a.video and not YOUTUBE.match(a.video) else []
    sent = [p for p in [*a.image, *([a.mask] if a.mask else []), *local_video] if Path(p).is_file()]
    total = sum(Path(p).stat().st_size for p in sent)
    if total > MAX_INPUT_BYTES:
        errors.append(f"The input files add up to {total / 1e6:.1f} MB, above the limit of about "
                      f"{MAX_INPUT_BYTES / 1e6:.0f} MB for files sent with a request (20 MB per request after "
                      "encoding). Make them smaller first, e.g. scripts/finish.py IMAGE --size 2048x --format jpeg.")
    if a.name is not None and not re.search(r"[A-Za-z0-9]", a.name):
        errors.append("--name needs at least one letter or digit.")
    if a.count < 1:
        errors.append("--count must be at least 1.")
    if a.max_cost < 0:
        errors.append("--max-cost cannot be negative.")
    if a.daily_limit is not None and a.daily_limit < 0:
        errors.append("--daily-limit cannot be negative.")
    if a.aspect and a.aspect not in ASPECT_RATIOS:
        errors.append(f"Aspect ratio {a.aspect} (from the brand kit) is not one of {', '.join(ASPECT_RATIOS)}.")
    if a.wait < 0:
        errors.append("--wait cannot be negative.")
    if a.batch:
        if a.follow_up:
            errors.append("--follow-up cannot be combined with --batch.")
        if a.format:
            errors.append("--format cannot be combined with --batch.")
        extras = [flag for flag, used in (("--background", a.background), ("--mask", a.mask), ("--upscale", a.upscale),
                                          ("--svg", a.svg), ("--layers", a.layers is not None), ("--video", a.video))
                  if used]
        if extras:
            errors.append(f"{', '.join(extras)} cannot be combined with --batch (not checked in batch jobs yet); "
                          "run without --batch.")
        if model["sizes"].get(a.size, {}).get("batch") is None and not custom:
            errors.append(f"No batch price is published or verified for model {a.model} at {a.size}, "
                          "so --batch is disabled for it.")
    if a.no_store and a.follow_up:
        errors.append("--no-store cannot be combined with --follow-up (follow-ups need the stored interaction).")
    return errors


def task_problems(a, task):
    """Rules of --upscale, --svg and --layers (Google's documented limits, checked before a paid call)."""
    errors = []
    if task == "upscale":
        if a.size not in UPSCALE_SIZES:
            errors.append(f"--upscale goes to 2K, 4K or 8K (-s), not {a.size}.")
        if a.image and a.follow_up:
            errors.append("--upscale takes either -i images or --follow-up (the images of that result), not both.")
        if not a.image and not a.follow_up:
            errors.append("--upscale needs the images to upscale: -i (1 to 14) or --follow-up.")
        if a.aspect:
            errors.append("--upscale keeps each image's aspect ratio; drop -a.")
        if a.search or a.thinking:
            errors.append("--upscale supports neither --search nor -t (Google ignores thinking for it).")
        for path in a.image:
            info = nb_shared.image_info(path) if Path(path).is_file() else None
            if not info:
                continue
            width, height = nb_shared.displayed_size(info)
            if a.size == "8K" and nb_shared.patches(width, height) <= UPSCALE_8K_MIN_PATCHES \
                    and max(width, height) < 4096:
                errors.append(f"{path} is {width}x{height}; 8K upscaling needs a 2K input. Upscale it to 2K "
                              "first (--upscale -s 2K), then that result to 8K.")
            if width * height > 8192 * 8192 or min(width, height) < 16:
                errors.append(f"{path} is {width}x{height}; upscaling takes 16 px to 8192x8192 px inputs.")
    elif task == "svg":
        if a.follow_up:
            errors.append("--svg works in a single turn only; pass an earlier image with -i instead of --follow-up.")
        if a.search:
            errors.append("--svg cannot use --search (Google allows no tools with it).")
        if a.background:
            errors.append("--svg chooses its own layers; drop --background.")
    elif task == "layers":
        if a.layers and a.layers not in LAYER_COUNTS:
            errors.append(f"--layers takes 3 to 6 layers (the background counts), not {a.layers}.")
        if len(a.image) + bool(a.follow_up) != 1:
            errors.append("--layers decomposes one image: give exactly one -i, or --follow-up.")
        if a.format == "jpeg":
            errors.append("--layers returns PNG layers with transparency; drop --format jpeg.")
        if a.background == "transparent":
            errors.append("--layers needs the background layer opaque; drop --background transparent "
                          "(Google's advice, otherwise every layer comes back transparent).")
        if a.search:
            errors.append("--layers cannot be combined with --search.")
    return errors


def mask_problems(a):
    """A hard mask needs a base image (the first -i): a lossless PNG mask of exactly its size."""
    errors = []
    if a.follow_up:
        errors.append("--mask edits the first -i image; it cannot continue a --follow-up.")
    if not a.image:
        return errors + ["--mask needs the image to edit as the first -i (more -i images are references)."]
    if not Path(a.mask).is_file():
        return errors + [f"Mask not found: {a.mask}"]
    mask, base = nb_shared.image_info(a.mask), nb_shared.image_info(a.image[0])
    if not mask or mask["format"] != "png":
        errors.append(f"The mask {a.mask} must be a PNG (Google rejects lossy masks); make one with "
                      "scripts/finish.py IMAGE --mask-area X,Y,W,H.")
        return errors
    if not base:
        return errors  # an unusual format: the API checks it
    width, height = nb_shared.displayed_size(base)
    if (mask["width"], mask["height"]) != (width, height):
        errors.append(f"The mask is {mask['width']}x{mask['height']} but {a.image[0]} is {width}x{height}; they must "
                      "match exactly (make the mask with finish.py --mask-area from this image).")
    if base["alpha"]:
        errors.append(f"{a.image[0]} has transparency; a masked edit needs an opaque image (flatten it with "
                      "finish.py --format jpeg).")
    if width * height < MASK_MIN_PIXELS:
        errors.append(f"{a.image[0]} is {width}x{height}; a masked edit needs at least 512x512.")
    if nb_shared.patches(width, height) > MASK_MAX_PATCHES:
        errors.append(f"{a.image[0]} is {width}x{height}, larger than 2K; Google takes masked edits up to 2K. Scale it "
                      "down (finish.py IMAGE --size 2048x), make the mask from that copy, and upscale the result "
                      "afterwards with --upscale.")
    return errors


def video_problems(a):
    if YOUTUBE.match(a.video):
        return []
    path = Path(a.video)
    if not path.is_file():
        return [f"Video not found: {a.video} (give a local file or a public YouTube link)."]
    if path.suffix.lower() not in VIDEO_MIME:
        return [f"Unknown video type {path.suffix}; use one of {', '.join(VIDEO_MIME)}."]
    return []


def images_per_call(a):
    """The most images one call can return and bill: every layer, every upscaled input, else one."""
    if a.layers is not None:
        return a.layers or MAX_LAYER_IMAGES
    if a.upscale:
        return max(len(a.image), 1)  # with --follow-up: the previous result, usually one image
    if a.svg:
        return 2  # billed as two images, the SVG and its PNG preview (live check, 9 Dec 2026)
    return 1


def estimate_usd(a, model):
    price = model["sizes"][price_tier(a)]
    return (price["batch"] if a.batch else price["price"]) * a.count * images_per_call(a)


def needed_limit(usd):
    """The smallest --max-cost, in whole cents, that lets an estimate of `usd` through."""
    return math.ceil(round(usd * 100, 6)) / 100


def cost_guard(usd, limit):
    """None when the estimate is within the limit, otherwise the message to stop with."""
    if usd <= limit + 1e-9:
        return None
    return (f"Stopped before calling the API: the estimated cost {usd:.4f} USD is above the limit of "
            f"{limit:.2f} USD (--max-cost). Tell the user the price and ask for their go-ahead. "
            f"Only if they agree, rerun with --max-cost {needed_limit(usd):.2f}.")


def daily_guard(usd, spent_today, limit):
    """None when today's spending plus this estimate stays within --daily-limit, otherwise the message."""
    if limit is None or spent_today + usd <= limit + 1e-9:
        return None
    return (f"Stopped before calling the API: {spent_today:.4f} USD spent today plus this estimate of "
            f"{usd:.4f} USD is above the daily limit of {limit:.2f} USD (--daily-limit). Tell the user and ask "
            f"for their go-ahead. Only if they agree, rerun with --daily-limit {needed_limit(spent_today + usd):.2f}.")


def spending_line(fx, currency, now=None):
    """One line with today's and this month's spending from the ledger, or None when it is empty."""
    try:
        totals = nb_shared.spending(nb_shared.read_ledger(), now)
    except OSError:
        return None
    if not totals["month"] and not totals["today"] and not totals["pending"]:
        return None
    line = (f"Spent with nano-banana: today {money(totals['today'], fx, currency)}, "
            f"this month {money(totals['month'], fx, currency)}")
    if totals["search_month"]:
        line += f", {totals['search_month']} search-grounded calls this month (5,000 free per month)"
    if totals["uncertain_today"]:
        line += f"; {totals['uncertain_today']:.4f} USD of today's total is estimated for failed calls that may have been billed"
    if totals["pending"]:
        line += f"; {totals['pending']} batch job(s) counted at their estimate until collected"
    return line + f" (ledger: {nb_shared.ledger_path()})"


def log_spending(model_key, a, usd, **fields):
    """Append to the spending ledger; a ledger problem must not break a run that has already been paid."""
    try:
        nb_shared.append_ledger(nb_shared.ledger_record(model_key, a.size, usd, search=bool(a.search), **fields))
    except OSError as exc:
        print(f"Note: could not write the spending ledger: {exc}", file=sys.stderr)


# ---------- files ----------

def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower())[:40].strip("-") or "image"


def save_image(data, mime, label, out_dir, index):
    """Write one image as <timestamp>-<slug of label>-<n>.<ext>, never over an existing file."""
    ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp",
           "image/svg+xml": ".svg"}.get(mime or "", ".png")
    stem = f"{datetime.now():%Y%m%d-%H%M%S}-{slugify(label)}-{index + 1}"
    path = out_dir / f"{stem}{ext}"
    extra = 1
    while path.exists():
        extra += 1
        path = out_dir / f"{stem}-{extra}{ext}"
    path.write_bytes(data if isinstance(data, bytes) else base64.b64decode(data))
    return path


def prepare_out_dir(out_dir, is_default):
    """Create the output folder. The default folder gets a .gitignore with `*`, so it ignores itself, also
    when the folder existed already (an agent may have saved a prompt file there first). A folder chosen
    with -o may be a real project folder and is left alone."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if is_default and not (out_dir / ".gitignore").exists():
        (out_dir / ".gitignore").write_text("*\n", encoding="utf-8")


def save_sidecar(path, a, interaction_id=None, previous_id=None, suggestions=None, seconds=None, cost=None,
                 batch_job=None, part=None):
    """Save the prompt and options next to the image so variants can be compared and repeated.

    `part` is (n, total) when one call returned several images (layers, upscaled inputs, an SVG with its
    preview); `cost` is then this image's share of the call, so the shares add up to what was billed."""
    meta = {"model": a.model, "size": a.size, "aspect": a.aspect, "thinking": a.thinking, "search": a.search,
            "task": task_of(a), "background": getattr(a, "background", None), "mask": getattr(a, "mask", None),
            "video": getattr(a, "video", None), "inputs": list(a.image), "follows": previous_id,
            "id": interaction_id, "batch_job": batch_job, "brand": getattr(a, "brand_path", None),
            "seconds": seconds, "cost": cost, "part": part}
    path.with_suffix(".txt").write_text(nb_shared.format_sidecar(meta, a.prompt or "(upscale: no prompt)", suggestions),
                                        encoding="utf-8")


def sidecar_interaction_id(image_path):
    """The interaction ID recorded in the .txt file next to an image, or None."""
    meta = nb_shared.read_sidecar(image_path)
    return meta["id"] if meta else None


def resolve_interaction(value, out_dir):
    """Turn "last", an image path (read from its sidecar .txt) or an ID into an interaction ID."""
    if value == "last":
        last_id_file = Path(out_dir) / LAST_ID_FILE
        if not last_id_file.is_file():
            sys.exit(f"No last interaction: {last_id_file} is missing. Pass an image path or an interaction ID.")
        return last_id_file.read_text(encoding="utf-8").strip()
    path = Path(value)
    if path.is_file() or path.suffix.lower() in IMAGE_SUFFIXES:
        if not path.with_suffix(".txt").is_file():
            sys.exit(f"{path.with_suffix('.txt')} is missing, so the interaction behind {value} is unknown. "
                     "Pass the interaction ID instead.")
        found = sidecar_interaction_id(path)
        if not found:
            sys.exit(f"{path.with_suffix('.txt')} records no interaction ID (made with --batch or --no-store?).")
        return found
    return value


def input_mime(path):
    """The MIME type of an input image by its extension."""
    return INPUT_MIME.get(Path(path).suffix.lower()) or mimetypes.guess_type(str(path))[0] or "image/png"


def load_images(paths):
    """Input images as (base64, mime)."""
    return [(base64.b64encode(Path(p).read_bytes()).decode(), input_mime(p)) for p in paths]


def image_block(data, mime, reference_type=None):
    block = {"type": "image", "data": data, "mime_type": mime}
    if reference_type:  # hard-mask edits: the edited image is "base_image", the binary PNG "mask"
        block["annotations"] = [{"type": "image_metadata", "reference_type": reference_type}]
    return block


def video_block(video):
    """A video input: a public YouTube link by reference, a local file inline."""
    if YOUTUBE.match(video):
        return {"type": "video", "uri": video, "mime_type": "video/mp4"}
    path = Path(video)
    return {"type": "video", "data": base64.b64encode(path.read_bytes()).decode(),
            "mime_type": VIDEO_MIME[path.suffix.lower()]}


def matching_aspect(path):
    """The supported aspect ratio of an image within 1 %, or None (used to keep layers registered)."""
    info = nb_shared.image_info(path)
    if not info:
        return None
    width, height = nb_shared.displayed_size(info)
    for ratio in ASPECT_RATIOS:
        w, h = (int(x) for x in ratio.split(":"))
        if abs(width / height - w / h) <= 0.01 * w / h:
            return ratio
    return None


def find_key(obj, key):
    """All values stored under `key` anywhere in a nested dict/list structure."""
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key and v:
                found.append(v)
            found += find_key(v, key)
    elif isinstance(obj, list):
        for v in obj:
            found += find_key(v, key)
    return found


# ---------- Interactions API (regular generation) ----------

def request_params(a, model, images, previous_id):
    """The keyword arguments of client.interactions.create for this run."""
    content = [{"type": "text", "text": a.prompt}] if a.prompt and not a.upscale else []
    for i, (data, mime) in enumerate(images):
        content.append(image_block(data, mime, "base_image" if a.mask and i == 0 else None))
    if a.mask:
        content.append(image_block(base64.b64encode(Path(a.mask).read_bytes()).decode(), "image/png", "mask"))
    if a.video:
        content.append(video_block(a.video))
    response_format = {"type": "image"}
    image_config = {}
    if custom_size(a.size):
        image_config["image_size"] = a.size  # exact pixels go into image_config, without an aspect ratio
    else:
        response_format["image_size"] = a.size
    if a.aspect:  # without it, edits keep the input photo's shape and the model picks the shape of new images
        response_format["aspect_ratio"] = a.aspect
    if a.format:
        response_format["mime_type"] = IMAGE_FORMATS[a.format]
    elif a.layers is not None:
        response_format["mime_type"] = "image/png"  # otherwise the background layer comes back as JPEG
    if a.background:
        response_format["background"] = a.background
    if a.upscale:
        image_config["task"] = "upscale"
    elif a.svg:
        image_config["task"] = "svg_layering"
    params = {"model": model["id"], "response_format": response_format}
    if content:
        params["input"] = content
    generation_config = {}
    if a.thinking:
        generation_config["thinking_level"] = a.thinking
    if image_config:
        generation_config["image_config"] = image_config
    if generation_config:
        params["generation_config"] = generation_config
    if a.svg:
        params["response_modalities"] = ["text", "image"]  # the SVG and its PNG preview, as Google's example asks
    if a.search:
        params["tools"] = [{"type": "google_search", "search_types": ["web_search", "image_search"]}]
    if previous_id:
        params["previous_interaction_id"] = previous_id
    if a.no_store:
        params["store"] = False
    return params


def interact(client, a, model, images, previous_id):
    return client.interactions.create(**request_params(a, model, images, previous_id), timeout=TIMEOUT_SECONDS)


def images_from_interaction(response):
    """Finished images only; thought steps are skipped."""
    images = []
    for step in response.steps or []:
        if getattr(step, "type", None) != "model_output":
            continue
        for block in getattr(step, "content", None) or []:
            if getattr(block, "type", None) == "image" and getattr(block, "data", None):
                images.append((block.data, getattr(block, "mime_type", None)))
    if not images and response.output_image is not None and response.output_image.data:
        images.append((response.output_image.data, response.output_image.mime_type))
    return images


def suggestions_from_interaction(response):
    found = []
    for step in response.steps or []:
        if getattr(step, "type", None) == "google_search_result":
            data = step.model_dump() if hasattr(step, "model_dump") else {}
            found += [s for s in find_key(data, "search_suggestions") if isinstance(s, str)]
    return list(dict.fromkeys(found))  # the API repeats the same snippet


# ---------- real cost from the reported usage ----------

def modality_tokens(entries, image):
    """Sum the tokens of image (image=True) or non-image (image=False) entries of a per-modality list."""
    total = 0
    for entry in entries or []:
        tokens = getattr(entry, "tokens", None)
        if tokens is None:
            tokens = getattr(entry, "token_count", None)
        if str(getattr(entry, "modality", "")).lower().endswith("image") == image:
            total += tokens or 0
    return total


def token_counts(usage):
    """Billed tokens as {"input", "image", "text", "thinking"}, or None when the response has no usage.

    Accepts both shapes the SDK returns: the Interactions API `usage` (total_input_tokens,
    output_tokens_by_modality, total_thought_tokens) and the generateContent `usage_metadata`
    used by batch jobs (prompt_token_count, candidates_tokens_details, thoughts_token_count).
    """
    if usage is None:
        return None
    if getattr(usage, "total_input_tokens", None) is not None or getattr(usage, "output_tokens_by_modality", None):
        by_modality = getattr(usage, "output_tokens_by_modality", None)
        total_output = getattr(usage, "total_output_tokens", None) or 0
        input_tokens = getattr(usage, "total_input_tokens", None) or 0
        thinking = getattr(usage, "total_thought_tokens", None) or 0
    else:
        by_modality = getattr(usage, "candidates_tokens_details", None)
        total_output = getattr(usage, "candidates_token_count", None) or 0
        input_tokens = getattr(usage, "prompt_token_count", None) or 0
        thinking = getattr(usage, "thoughts_token_count", None) or 0
    image = modality_tokens(by_modality, True)
    # Real responses list only the image tokens per modality, while the total output is a few hundred
    # tokens higher (the model's text answer among them). Those are billed as output too, so everything
    # beyond the image tokens counts at the text rate.
    text = max(total_output - image, modality_tokens(by_modality, False))
    return {"input": input_tokens, "image": image, "text": text, "thinking": thinking}


def cost_usd(counts, model, batch=False):
    """USD per part: image output, text and thinking output, input. Batch jobs get the batch discount."""
    factor = CATALOG["batch_factor"] if batch else 1.0
    return {
        "image": counts["image"] / 1e6 * model["per_million_image_tokens"] * factor,
        "text": (counts["text"] + counts["thinking"]) / 1e6 * model["per_million_text_tokens"] * factor,
        "input": counts["input"] / 1e6 * model["per_million_input_tokens"] * factor,
    }


def cost_line(counts, costs, fx, currency):
    total = sum(costs.values())
    thinking = f"thinking {counts['thinking']}" + (f" + text {counts['text']}" if counts["text"] else "")
    return (f"Real cost: {money(total, fx, currency)} = image {counts['image']} tokens {costs['image']:.4f}"
            f" + {thinking} tokens {costs['text']:.4f} + input {counts['input']} tokens {costs['input']:.4f}")


def response_cost(response, model, batch=False):
    """(token counts, USD per part) of one response, or (None, None) when the API reported no usage."""
    counts = token_counts(getattr(response, "usage", None) or getattr(response, "usage_metadata", None))
    return (counts, cost_usd(counts, model, batch)) if counts else (None, None)


def print_usage(response, model, fx, currency, batch=False):
    """Print the real cost of one response and return it in USD (None when the API reported no usage)."""
    counts, costs = response_cost(response, model, batch)
    if counts is None:
        print("Real cost: unknown, the API reported no usage for this call.")
        return None
    print(cost_line(counts, costs, fx, currency))
    return sum(costs.values())


# ---------- Batch API (generateContent format) ----------

def batch_request(a, images):
    parts = [{"text": a.prompt}] + [{"inline_data": {"mime_type": mime, "data": data}} for data, mime in images]
    image_config = {"image_size": a.size}
    if a.aspect:
        image_config["aspect_ratio"] = a.aspect
    config = {"response_modalities": ["IMAGE"], "image_config": image_config}
    if a.thinking:
        config["thinking_config"] = {"thinking_level": a.thinking}
    if a.search:
        config["tools"] = [{"google_search": {}}]
    return {"contents": [{"role": "user", "parts": parts}], "config": config}


def images_from_generate_content(response):
    images = []
    for candidate in response.candidates or []:
        for part in (candidate.content.parts if candidate.content else None) or []:
            if getattr(part, "thought", False):
                continue  # thinking step, not a result
            if getattr(part, "inline_data", None) and part.inline_data.data:
                images.append((part.inline_data.data, part.inline_data.mime_type))
    return images


def suggestions_from_generate_content(response):
    """Search suggestions (HTML) from the grounding metadata of a generateContent response."""
    found = []
    for candidate in getattr(response, "candidates", None) or []:
        entry = getattr(getattr(candidate, "grounding_metadata", None), "search_entry_point", None)
        html = getattr(entry, "rendered_content", None)
        if isinstance(html, str) and html:
            found.append(html)
    return list(dict.fromkeys(found))


def job_state(job):
    state = getattr(job, "state", None)
    return getattr(state, "name", None) or (str(state) if state else "JOB_STATE_UNSPECIFIED")


def load_batch_records(out_dir):
    """The batch jobs submitted into this output folder, oldest first."""
    path = Path(out_dir) / BATCH_FILE
    if not path.is_file():
        return []
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        sys.exit(f"{path} is damaged: {exc}")
    return records if isinstance(records, list) else []


def save_batch_records(out_dir, records):
    nb_shared.atomic_write_json(Path(out_dir) / BATCH_FILE, records)


def record_batch(out_dir, job_name, a, estimate):
    """Remember a submitted job, so a later run can collect it with --batch-result."""
    records = load_batch_records(out_dir)
    records.append({
        "job": job_name, "submitted": datetime.now().isoformat(timespec="seconds"),
        "model": a.model, "size": a.size, "aspect": a.aspect, "thinking": a.thinking, "search": a.search,
        "count": a.count, "inputs": list(a.image), "name": a.name, "prompt": a.prompt,
        "brand": getattr(a, "brand_path", None),
        "estimate_usd": round(estimate, 4), "state": "submitted", "collected": None, "saved": [],
    })
    save_batch_records(out_dir, records)


def find_batch_record(records, ref):
    """The record for "last" or a job name (with or without the "batches/" prefix), or None."""
    if ref == "last":
        return records[-1] if records else None
    short = ref.split("/")[-1]
    return next((r for r in reversed(records) if r.get("job", "").split("/")[-1] == short), None)


def collect_command(name, out_dir):
    script = Path(__file__).resolve()
    return f'uv run --script "{script}" --batch-result {name} -o "{out_dir}"'


def wait_for_batch(client, name, minutes, sleep=None, clock=None):
    """Poll the job until it ends or `minutes` pass; return its last state."""
    sleep, clock = sleep or time.sleep, clock or time.monotonic
    deadline = clock() + minutes * 60
    while True:
        state = job_state(client.batches.get(name=name))
        remaining = deadline - clock()
        if state in FINAL_STATES or remaining <= 0:
            return state
        sleep(min(POLL_SECONDS, remaining))


def run_batch(client, a, model, images, out_dir, estimate, fx):
    """Submit a batch job, record it, wait at most --wait minutes, and collect it if it is done."""
    requests = [batch_request(a, images) for _ in range(a.count)]
    try:
        job = client.batches.create(model=model["id"], src=requests,
                                    config={"display_name": f"nano-banana {slugify(a.name or a.prompt)}"})
    except Exception as exc:
        print(f"Submitting the batch job failed: {describe(exc)}", file=sys.stderr)
        print(f"Retry: {classify_error(exc)[1]}", file=sys.stderr)
        return 1
    record_batch(out_dir, job.name, a, estimate)
    # Counted at its estimate until it is collected, so a pending job still counts toward --daily-limit.
    log_spending(a.model, a, estimate, images=a.count, calls=a.count, batch=True, job=job.name, pending=True)
    print(f"Batch job submitted: {job.name} (recorded in {Path(out_dir) / BATCH_FILE})")
    later = f"Collect the images later with:\n  {collect_command(job.name, out_dir)}"
    if a.wait <= 0:
        print(f"Not waiting (--wait 0). A batch job can take up to 24 hours. {later}")
        return 0
    print(f"Waiting up to {a.wait:g} min for it (checking every {POLL_SECONDS} s; Ctrl+C stops waiting, "
          "the job keeps running)...")
    try:
        state = wait_for_batch(client, job.name, a.wait)
    except KeyboardInterrupt:
        print(f"Stopped waiting. The job keeps running at Google and is billed when it finishes. {later}",
              file=sys.stderr)
        return 130
    if state not in FINAL_STATES:
        print(f"The job is still {state} after {a.wait:g} min, which is normal: a batch job can take up to "
              f"24 hours. {later}")
        return 0
    return collect_batch(client, out_dir, job.name, fx, a.currency)


def model_key_for(model_id):
    return next((key for key, m in MODELS.items() if str(model_id or "").endswith(m["id"])), None)


def batch_minutes(job):
    """Minutes from submission to the end of the job by Google's own timestamps, or None."""
    start, end = getattr(job, "create_time", None), getattr(job, "end_time", None)
    try:
        return (end - start).total_seconds() / 60
    except TypeError:
        return None


def collect_batch(client, out_dir, ref, fx, currency):
    """Save the images of a finished batch job, or report its state. Returns the exit code.

    A job is collected only once: a second call lists the files saved the first time instead of
    writing them again (unless those files are gone).
    """
    out_dir = Path(out_dir)
    records = load_batch_records(out_dir)
    record = find_batch_record(records, ref)
    if record is None and ref == "last":
        sys.exit(f"No batch job is recorded in {out_dir / BATCH_FILE}. Pass the job name, or the -o folder "
                 "that was used when the job was submitted.")
    name = record["job"] if record else (ref if ref.startswith("batches/") else f"batches/{ref}")
    if record and record.get("collected"):
        existing = [p for p in record.get("saved", []) if Path(p).is_file()]
        if existing or not record.get("saved"):
            print(f"Batch job {name} was already collected on {record['collected']}; nothing was saved again.")
            for path in existing:
                print(f"Saved earlier: {path}")
            return 0
        print(f"Batch job {name} was collected before, but its files are gone; saving them again.")
    try:
        job = client.batches.get(name=name)
    except Exception as exc:
        print(f"Could not look up batch job {name}: {describe(exc)}", file=sys.stderr)
        return 1
    state = job_state(job)
    if record is None:
        record = {"job": name, "submitted": None, "model": model_key_for(getattr(job, "model", None)),
                  "collected": None, "saved": []}
        records.append(record)
    record["state"] = state
    if state not in FINAL_STATES:
        save_batch_records(out_dir, records)
        submitted = f", submitted {record['submitted']}" if record.get("submitted") else ""
        print(f"Batch job {name} is not finished yet ({state}{submitted}). Nothing to collect yet; try again "
              "later, a batch job can take up to 24 hours.")
        return 0
    model = MODELS.get(record.get("model"))
    a = argparse.Namespace(
        model=record.get("model") or "unknown", size=record.get("size") or "size unknown",
        aspect=record.get("aspect"), thinking=record.get("thinking"), search=record.get("search"),
        image=record.get("inputs") or [], name=record.get("name"), brand_path=record.get("brand"),
        prompt=record.get("prompt") or "(prompt not recorded: the job was submitted into another folder)")
    if state != "JOB_STATE_SUCCEEDED":
        save_batch_records(out_dir, records)
        if record.get("submitted"):  # replaces the estimate logged at submission: nothing was generated
            log_spending(a.model, a, 0.0, images=0, calls=0, batch=True, job=name)
        print(f"Batch job {name} ended with {state}: {getattr(job, 'error', None)}. There is nothing to collect.",
              file=sys.stderr)
        return 1

    minutes = batch_minutes(job)
    print(f"Batch job {name} has finished" + (f"; Google took {minutes:.1f} min from submission to the end."
                                                if minutes is not None else "."))
    responses = getattr(getattr(job, "dest", None), "inlined_responses", None) or []
    saved, problems, total_usd = [], [], 0.0
    for i, item in enumerate(responses):
        label = f"Request {i + 1} of {len(responses)}" if len(responses) > 1 else "Request"
        if getattr(item, "error", None):
            problems.append(f"{label} failed: {item.error}")
            print(f"{label} failed: {item.error}", file=sys.stderr)
            continue
        response = getattr(item, "response", None)
        results = images_from_generate_content(response) if response is not None else []
        suggestions = suggestions_from_generate_content(response) if response is not None else []
        counts, costs = response_cost(response, model, batch=True) if model and response is not None else (None, None)
        call_usd = sum(costs.values()) if costs else None
        total_usd += call_usd or 0.0
        for data, mime in results:
            path = save_image(data, mime, a.name or a.prompt, out_dir, len(saved))
            save_sidecar(path, a, batch_job=name, cost=call_usd, suggestions=suggestions)
            saved.append(path)
            print(f"Saved: {path}")
        if counts:
            print(cost_line(counts, costs, fx, currency))
        if suggestions:
            print("Search suggestions were saved next to the image (Google requires showing them "
                  "if you publish grounded output).")
        if not results:
            problems.append(f"{label}: the response holds no image.")
    if len(responses) > 1:
        print(f"Total for this batch: {money(total_usd, fx, currency)}")
    record["collected"] = datetime.now().isoformat(timespec="seconds")
    record["saved"] = [str(p.resolve()) for p in saved]
    save_batch_records(out_dir, records)
    log_spending(a.model, a, total_usd, images=len(saved), calls=len(responses), batch=True, job=name)
    return summarize(saved, problems, record.get("count") or len(responses), 0)


# ---------- main ----------

def build_parser():
    ap = argparse.ArgumentParser(description="Generate and edit images with Nano Banana (Gemini API).")
    ap.add_argument("prompt", nargs="?", help="image description or requested edit (English works best)")
    ap.add_argument("--prompt-file", help="read the prompt from a file (avoids shell quoting problems)")
    ap.add_argument("-m", "--model", choices=MODELS, help="3 (default), 2.1, 2, pro, lite")
    ap.add_argument("-s", "--size", help="512, 1K, 2K, 4K, 8K (depends on the model), default 1K; on model 3 also "
                                         "an exact size such as 1920x1080 (0.26-4.2 megapixels, billed as 1K or 2K)")
    ap.add_argument("-a", "--aspect", choices=ASPECT_RATIOS,
                    help="aspect ratio; without it edits keep the input shape and the model picks one for new "
                         "images (16:9 in tests)")
    ap.add_argument("--no-brand", action="store_true",
                    help=f"ignore the project's {nb_shared.BRAND_FILE} (brand kit) for this run")
    ap.add_argument("-i", "--image", action="append", default=[], help="input image (repeatable, max 14)")
    ap.add_argument("-t", "--thinking", choices=["minimal", "medium", "high"],
                    help="thinking level (3 and 2.1: minimal/medium/high, default medium; 2 and lite: minimal/high)")
    ap.add_argument("--background", choices=BACKGROUNDS,
                    help="model 3: transparent = PNG with a real alpha channel, opaque, or auto (the model decides "
                         "from the prompt and the input)")
    ap.add_argument("--mask", metavar="MASK.png",
                    help="model 3: edit only the white area of this binary PNG mask in the first -i image (same "
                         "pixel size, at most 2K); make one with finish.py --mask-area")
    ap.add_argument("--upscale", action="store_true",
                    help="model 3: upscale the -i images (1-14) or the --follow-up result to -s 2K (default), 4K or "
                         "8K; no prompt. 8K needs a 2K input")
    ap.add_argument("--layers", nargs="?", type=int, const=0, metavar="N",
                    help="model 3: decompose one image (-i or --follow-up) into 3-6 PNG layers, the inpainted "
                         "background first; N fixes the count. Without a prompt a standard one is used")
    ap.add_argument("--svg", action="store_true",
                    help="model 3: a layered SVG with editable text, plus a flattened PNG preview (single turn)")
    ap.add_argument("--video", metavar="FILE|URL",
                    help="a video file or public YouTube link as input (models 3, 2.1, 2, lite), e.g. for a "
                         "thumbnail or a poster of the video")
    ap.add_argument("--search", action="store_true", help="Google Search grounding incl. image search (not lite)")
    ap.add_argument("--follow-up", nargs="?", const="last", metavar="IMAGE|ID",
                    help="edit a previous result with this prompt; the model remembers the image. Without a "
                         "value the last result; or the path of a generated image (its .txt holds the ID); "
                         "or an interaction ID")
    ap.add_argument("-n", "--count", type=int, default=1, help="number of images (each one is billed)")
    ap.add_argument("-o", "--out", default=DEFAULT_OUT,
                    help=f"output folder (default {DEFAULT_OUT}, which gets a .gitignore that ignores it)")
    ap.add_argument("--name", help="file-name stem for the images (default: the start of the prompt)")
    ap.add_argument("--format", choices=IMAGE_FORMATS,
                    help="output file format; model 3 returns jpeg or png (jpeg by default, png with transparency); "
                         "models 2.1, 2 and lite return only jpeg, so png is refused there")
    ap.add_argument("--no-store", action="store_true",
                    help="ask Google not to store the interaction (disables --follow-up on this result)")
    ap.add_argument("--delete", metavar="IMAGE|ID",
                    help="delete a stored interaction at Google (an image path, an interaction ID, or 'last'); "
                         "generates nothing")
    ap.add_argument("--batch", action="store_true",
                    help="half price, the result can take up to 24 h; the job is recorded in the output folder")
    ap.add_argument("--wait", type=float, default=DEFAULT_WAIT_MINUTES, metavar="MINUTES",
                    help=f"with --batch: wait at most this long for the result (default {DEFAULT_WAIT_MINUTES}, "
                         "0 = submit and exit), then collect it later with --batch-result")
    ap.add_argument("--batch-result", nargs="?", const="last", metavar="JOB",
                    help="collect a batch job submitted earlier (default: the last one recorded in the output "
                         "folder): saves its images if it is done, otherwise reports its state")
    ap.add_argument("--estimate", action="store_true", help="only print the price estimate, generate nothing")
    ap.add_argument("--max-cost", type=float, metavar="USD",
                    help="stop before calling the API when the estimate is above this (default "
                         f"{DEFAULT_MAX_COST:.2f}, or NANO_BANANA_MAX_COST, or max_cost in the config file)")
    ap.add_argument("--daily-limit", type=float, metavar="USD",
                    help="stop before calling the API when today's spending plus the estimate is above this "
                         "(default off, or NANO_BANANA_DAILY_LIMIT, or daily_limit in the config file)")
    ap.add_argument("--currency",
                    help="also show prices in this currency (ISO code, rate from the Czech National Bank; "
                         "default USD, or NANO_BANANA_CURRENCY, or currency in the config file)")
    return ap


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            # Line buffering keeps stdout and stderr in order when an agent captures both through a pipe.
            stream.reconfigure(encoding="utf-8", line_buffering=True)
    a = build_parser().parse_args(argv)
    brand = None if a.no_brand else find_brand()
    a = apply_settings(a, brand=brand)
    if a.delete and a.batch_result:
        sys.exit("Use --delete and --batch-result in separate runs.")
    if a.delete:
        interaction_id = resolve_interaction(a.delete, Path(a.out))
        sys.exit(delete_interaction(make_client(), interaction_id, a.delete, Path(a.out)))
    if a.batch_result:
        fx = fx_rate(a.currency)
        client = make_client()
        prepare_out_dir(Path(a.out), a.out == DEFAULT_OUT)
        code = collect_batch(client, Path(a.out), a.batch_result, fx, a.currency)
        finish_run(code, fx, a.currency)
    if a.prompt_file:
        try:
            a.prompt = Path(a.prompt_file).read_text(encoding="utf-8").strip()
        except OSError as exc:
            sys.exit(f"Cannot read the prompt file {a.prompt_file}: {exc.strerror or exc}")
    if a.model not in MODELS:
        sys.exit(f"Unknown model {a.model!r} (from the brand kit). Options: {', '.join(MODELS)}.")
    model = MODELS[a.model]
    prepare_layers(a)
    errors = check(a, model)
    if errors:
        sys.exit("\n".join(errors))

    fx = fx_rate(a.currency)
    if fx is None:
        print(f"Note: no exchange rate for {a.currency.upper()}, showing USD only.", file=sys.stderr)
    if brand:
        print_brand(brand)
    usd = estimate_usd(a, model)
    print(f"Model: {model['name']} ({model['id']}), {a.size}, aspect {a.aspect or 'auto'}, "
          f"{a.count}x {'batch' if a.batch else 'standard'}"
          + (f", thinking {a.thinking}" if a.thinking else "") + (", with search" if a.search else "")
          + (f", {task_of(a)}" if task_of(a) else "") + (f", background {a.background}" if a.background else "")
          + (f", mask {a.mask}" if a.mask else "") + (f", video {a.video}" if a.video else ""))
    print(f"Estimated cost: {money(usd, fx, a.currency)}, {estimate_basis(a)}; "
          "thinking and input tokens come on top (see the real cost after the call)")
    if a.search:
        print(f"Search grounding is billed separately: {CATALOG['search_pricing']}")
    if a.video:
        print("The video is billed as input tokens (a 90-second video took 6,330 tokens, under 1 US cent, on "
              "model 3); the real cost after the call includes it.")
    over_limit = cost_guard(usd, a.max_cost)
    spent_today = nb_shared.spending(nb_shared.read_ledger())["today"] if a.daily_limit is not None else 0.0
    over_daily = daily_guard(usd, spent_today, a.daily_limit)
    if a.estimate:
        if over_limit:
            print(f"Note: this is above the --max-cost limit of {a.max_cost:.2f} USD; a real run needs "
                  f"--max-cost {needed_limit(usd):.2f} after the user agrees.")
        if over_daily:
            print(f"Note: with {spent_today:.4f} USD spent today this is above the daily limit of "
                  f"{a.daily_limit:.2f} USD; a real run needs --daily-limit {needed_limit(spent_today + usd):.2f} "
                  "after the user agrees.")
        finish_run(0, fx, a.currency)
    if over_limit:
        sys.exit(over_limit)
    if over_daily:
        sys.exit(over_daily)

    out_dir = Path(a.out)
    previous_id = resolve_interaction(a.follow_up, out_dir) if a.follow_up else None
    client = make_client()
    prepare_out_dir(out_dir, a.out == DEFAULT_OUT)
    images = load_images(a.image)

    if a.batch:
        finish_run(run_batch(client, a, model, images, out_dir, usd, fx), fx, a.currency)
    finish_run(run_interactions(client, a, model, images, previous_id, out_dir, fx, usd), fx, a.currency)


def prepare_layers(a):
    """--layers without a prompt gets Google's recommended wording, and the input's own aspect ratio when it is
    one of the supported ones, so the layers stay registered to the original."""
    if a.layers is None:
        return
    if not a.prompt:
        a.prompt = LAYERS_PROMPT.format(count=a.layers or "3 to 6")
    if not a.aspect and len(a.image) == 1:
        a.aspect = matching_aspect(a.image[0])


def estimate_basis(a):
    """What the estimate counts, in words."""
    tier = price_tier(a)
    basis = "image output only" if tier == a.size else f"image output only, billed at the {tier} price"
    if a.layers is not None:
        return f"{basis}, for up to {images_per_call(a)} layers per call (each layer is billed as an image)"
    if a.upscale:
        return f"{basis}, one upscaled image per input (a small input may bill at a lower tier)"
    if a.svg:
        return f"{basis}, for the SVG and its preview (billed as two images; the SVG code adds text tokens)"
    return basis


def find_brand(start=None):
    """The project's brand kit as a dict, or None. A broken kit stops the run with the reason."""
    path = nb_shared.find_upwards(start or Path.cwd(), nb_shared.BRAND_FILE)
    if not path:
        return None
    try:
        return nb_shared.load_brand_kit(path)
    except ValueError as exc:
        sys.exit(f"{exc} Fix the brand kit, or pass --no-brand to ignore it.")


def print_brand(brand):
    """Tell the agent that a brand kit applies, and what the script itself takes from it."""
    used = [f"{key} {brand[key]}" for key in ("model", "size", "aspect") if brand.get(key)]
    print(f"Brand kit: {brand['path']}" + (f" (defaults: {', '.join(used)})" if used else "")
          + ". Its style, palette, rules and references belong in the prompt and -i; --no-brand ignores it.")
    missing = [ref for ref in brand.get("references", []) if not Path(ref).is_file()]
    for ref in missing:
        print(f"Note: brand reference not found: {ref}", file=sys.stderr)


def finish_run(code, fx, currency):
    """Print the spending summary and exit."""
    line = spending_line(fx, currency)
    if line:
        print(line)
    sys.exit(code)


def make_client():
    from google import genai  # imported here so --estimate and the tests work without google-genai

    # v1beta carries model 3's new fields (background, masks, upscale, SVG); the long timeout covers layers, SVG,
    # 4K/8K and upscaling, which Google says can take several minutes.
    return genai.Client(api_key=api_key(),
                        http_options={"api_version": "v1beta", "timeout": TIMEOUT_SECONDS * 1000})


def delete_interaction(client, interaction_id, ref, out_dir):
    """Delete a stored interaction at Google (for sensitive inputs) and return the exit code."""
    try:
        client.interactions.delete(id=interaction_id)
    except Exception as exc:
        print(f"Could not delete interaction {interaction_id}: {describe(exc)}", file=sys.stderr)
        return 1
    print(f"Deleted interaction {interaction_id}. Google no longer stores it, so --follow-up on it is no "
          "longer possible. The image files on disk are untouched.")
    last_id_file = Path(out_dir) / LAST_ID_FILE
    if last_id_file.is_file() and last_id_file.read_text(encoding="utf-8").strip() == interaction_id:
        last_id_file.unlink()
    path = Path(ref)
    if path.with_suffix(".txt").is_file():
        header = path.with_suffix(".txt").read_text(encoding="utf-8").partition("\n")[0]
        earlier = re.search(r"\| follows (\S+)", header)
        if earlier:
            print(f"This image continued interaction {earlier.group(1)}, which Google still stores. Delete it "
                  f"too (--delete {earlier.group(1)}) if the sensitive input was sent there.")
    return 0


def describe(exc):
    """One line about an exception, without the traceback."""
    text = " ".join(str(exc).split())
    return f"{type(exc).__name__}: {text[:500]}" if text else type(exc).__name__


def error_status(exc):
    """The HTTP status of an API exception, or None (timeouts, dropped connections, unknown errors).

    google-genai raises errors with `status_code` (Interactions API) or `code` (other APIs).
    """
    for holder in (exc, getattr(exc, "response", None), getattr(exc, "raw_response", None)):
        for attr in ("status_code", "code"):
            value = getattr(holder, attr, None)
            if isinstance(value, int) and 100 <= value <= 599:
                return value
    return None


def classify_error(exc):
    """(retry_is_safe, verdict) for an exception raised by an API call.

    A 4xx answer means Google rejected the request before generating anything, so nothing was
    billed and a corrected retry is safe. A 5xx answer, a timeout or a dropped connection leaves
    the outcome open: the image may have been generated and billed.
    """
    status = error_status(exc)
    if status == 429:
        return True, ("Rate limit or quota exceeded (429). The request was rejected and not billed. "
                      "Retrying is safe after a pause or once the quota allows it.")
    if status is not None and 400 <= status < 500 and status not in (408, 499):
        return True, (f"The API rejected the request ({status}), so nothing was generated or billed. "
                      "Fix the cause (options, prompt, key, billing); retrying after that is safe.")
    if status is not None and status >= 500:
        what = f"Server error ({status})"
    elif status is not None:
        what = f"HTTP {status}"
    elif any(word in type(exc).__name__.lower() for word in ("timeout", "connect", "network", "noresponse")):
        what = "Timeout or dropped connection"
    else:
        what = "Unexpected error"
    return False, (f"{what}: the outcome is uncertain, the image may have been generated and billed. "
                   "Do not retry blindly; tell the user and let them decide.")


def run_interactions(client, a, model, images, previous_id, out_dir, fx, estimate):
    """Make a.count calls and return the exit code.

    Every image is saved and printed as soon as it arrives, so a failure in call 3 of 4 does not
    hide images 1 and 2. The first API error stops the run: the remaining calls would most likely
    fail the same way, and each uncertain failure may have been billed.
    """
    last_id_file = out_dir / LAST_ID_FILE
    saved, problems = [], []
    total_usd = 0.0
    attempted = 0
    interrupted = False
    per_image = estimate / max(a.count, 1)
    for i in range(a.count):
        label = f"Image {i + 1} of {a.count}" if a.count > 1 else "Image"
        attempted += 1
        start = time.monotonic()
        try:
            response = interact(client, a, model, images, previous_id)
        except KeyboardInterrupt:
            problems.append(f"{label}: interrupted after {time.monotonic() - start:.1f} s while waiting for "
                            "the API. The request may still be generated and billed.")
            log_spending(a.model, a, per_image, images=0, uncertain=True)
            interrupted = True
            break
        except Exception as exc:
            safe, verdict = classify_error(exc)
            if not safe:  # may have been generated and billed: count it, so the daily limit errs on the safe side
                log_spending(a.model, a, per_image, images=0, uncertain=True)
            print(f"{label} failed after {time.monotonic() - start:.1f} s: {describe(exc)}", file=sys.stderr)
            print(f"Retry: {verdict}", file=sys.stderr)
            problems.append(f"{label} failed. {verdict}")
            if previous_id and error_status(exc) == 404:
                hint = (f"The interaction {previous_id} no longer exists at Google (deleted with --delete, or "
                        "past its storage time). Pass the image itself with -i instead of --follow-up.")
                print(hint, file=sys.stderr)
                problems.append(hint)
            break
        seconds = time.monotonic() - start
        print(f"{label}: the API answered in {seconds:.1f} s")
        results = images_from_interaction(response)
        suggestions = suggestions_from_interaction(response) if a.search else None
        _, costs = response_cost(response, model)
        call_usd = sum(costs.values()) if costs else None
        share = call_usd / len(results) if call_usd is not None and results else call_usd
        for n, (data, mime) in enumerate(results, 1):
            path = save_image(data, mime, a.name or a.prompt or "upscaled", out_dir, len(saved))
            part = (n, len(results)) if len(results) > 1 else None
            save_sidecar(path, a, response.id, previous_id, suggestions, seconds, share, part=part)
            saved.append(path)
            print(f"Saved: {path}" + (f" ({describe_part(a, n, len(results), mime)})" if part else ""))
        if len(results) > 1:
            print(f"{label}: one call returned {len(results)} images; each one is billed, and each sidecar records "
                  "its share of the call's cost.")
        if not results:
            reason = response.errors or response.output_text or response.status
            print(f"{label}: the model returned no image ({reason}).", file=sys.stderr)
            problems.append(f"{label}: the model returned no image ({reason}).")
        if response.output_text:
            print(f"Model said: {response.output_text.strip()}")
        if suggestions:
            print("Search suggestions were saved next to the image (Google requires showing them "
                  "if you publish grounded output).")
        if response.id and not a.no_store:
            nb_shared.atomic_write_text(last_id_file, response.id)
            print(f"Interaction ID: {response.id} (continue with --follow-up)")
        call_usd = print_usage(response, model, fx, a.currency)
        total_usd += call_usd or 0.0
        log_spending(a.model, a, per_image if call_usd is None else call_usd, images=len(results))
    if a.count > 1:
        print(f"Total for this run: {money(total_usd, fx, a.currency)} (estimate was {estimate:.4f} USD "
              "for the images alone)")
    raster = [p for p in saved if p.suffix.lower() != ".svg"]
    if len(raster) > 1:
        finish = HERE / "finish.py"
        paths = " ".join(f'"{p}"' for p in raster)
        what = "the layers" if a.layers is not None else "the variants"
        print(f"Compare {what} in one numbered contact sheet:\n  uv run --script \"{finish}\" --grid {paths}")
    return summarize(saved, problems, a.count, a.count - attempted, interrupted)


def describe_part(a, n, total, mime):
    """What one of several images of a call is: a layer, an upscaled input, the SVG or its preview."""
    if a.layers is not None:
        return "background layer" if n == 1 else f"layer {n - 1} of {total - 1} in front of the background"
    if a.svg:
        return "layered SVG" if mime == "image/svg+xml" else "flattened preview"
    if a.upscale and a.image and total == len(a.image):
        return f"upscaled {a.image[n - 1]}"
    return f"image {n} of {total}"


def summarize(saved, problems, wanted, skipped, interrupted=False):
    """Print the closing summary and return the exit code (0 only when every image arrived)."""
    if not problems and len(saved) >= wanted:
        if wanted > 1:
            print(f"Done: {len(saved)} of {wanted} images saved.")
        return 0
    print(f"Finished with problems: {len(saved)} of {wanted} images saved.", file=sys.stderr)
    for problem in problems:
        print(f"- {problem}", file=sys.stderr)
    if skipped:
        print(f"- {skipped} more image(s) were not attempted; nothing was sent or billed for them.",
              file=sys.stderr)
    for path in saved:
        print(f"Saved: {path}")
    return 130 if interrupted else 1


if __name__ == "__main__":
    main()
