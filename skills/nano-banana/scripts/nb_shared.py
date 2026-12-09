"""Shared helpers for the nano-banana scripts. Standard library only, so generate.py and gallery.py run
without Pillow.

- per-user state and cache folders (spending ledger, exchange rates)
- atomic writes for JSON and text state files
- the sidecar .txt file saved next to every generated image
- the project's brand kit (.nano-banana.json) and project root
- the spending ledger (ledger.jsonl)
"""
import json
import os
import re
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

BRAND_FILE = ".nano-banana.json"
LEDGER_FILE = "ledger.jsonl"
SIZES = {"512", "1K", "2K", "4K", "8K"}
CUSTOM_SIZE = re.compile(r"(\d{2,5})x(\d{2,5})")  # model 3 also takes exact pixel sizes such as 1920x1080
TASKS = ("upscale", "svg", "layers")
# Fields a brand kit may hold. Spending limits and the currency are personal and stay out of project files:
# a cloned repository must not be able to raise somebody's limit.
BRAND_FIELDS = {"style": str, "palette": (list, str), "rules": (list, str), "references": list,
                "model": str, "size": str, "aspect": str, "assets_dir": str}
PERSONAL_FIELDS = {"max_cost", "daily_limit", "currency"}


# ---------- folders ----------

def _user_dir(override_var, xdg_var, xdg_default, windows_sub=None):
    override = os.environ.get(override_var)
    if override:
        return Path(override)
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "nano-banana"
        return base / windows_sub if windows_sub else base
    return Path(os.environ.get(xdg_var) or Path.home() / xdg_default) / "nano-banana"


def state_dir():
    """Per-user folder for the spending ledger: %LOCALAPPDATA%\\nano-banana on Windows,
    $XDG_STATE_HOME/nano-banana or ~/.local/state/nano-banana elsewhere; NANO_BANANA_STATE_DIR overrides."""
    return _user_dir("NANO_BANANA_STATE_DIR", "XDG_STATE_HOME", ".local/state")


def cache_dir():
    """Per-user cache folder (exchange rates); NANO_BANANA_CACHE_DIR overrides."""
    return _user_dir("NANO_BANANA_CACHE_DIR", "XDG_CACHE_HOME", ".cache", "cache")


# ---------- atomic writes ----------

def atomic_write_text(path, text):
    """Write through a temporary file in the same folder, so an interrupted run never leaves half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    for attempt in range(10):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:  # Windows: another process has the target open for a moment
            if attempt == 9:
                tmp.unlink(missing_ok=True)
                raise
            time.sleep(0.05)


def atomic_write_json(path, data, sort_keys=False):
    atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False, sort_keys=sort_keys) + "\n")


# ---------- sidecar ----------

SEARCH_MARKER = "# Google Search suggestions"


def format_sidecar(meta, prompt, suggestions=None):
    """The sidecar text: one header line of options, a blank line, the prompt, then any search suggestions."""
    options = [f"model {meta.get('model')}", str(meta.get("size")), f"aspect {meta.get('aspect') or 'auto'}"]
    if meta.get("thinking"):
        options.append(f"thinking {meta['thinking']}")
    if meta.get("search"):
        options.append("with search")
    if meta.get("task"):
        options.append(str(meta["task"]))
    if meta.get("background"):
        options.append(f"background {meta['background']}")
    for key, label in (("mask", "mask"), ("video", "video")):
        if meta.get(key):
            options.append(f"{label} {meta[key]}")
    if meta.get("inputs"):
        options.append("inputs " + ", ".join(str(p) for p in meta["inputs"]))
    for key, label in (("follows", "follows"), ("id", "id"), ("batch_job", "batch job"), ("brand", "brand")):
        if meta.get(key):
            options.append(f"{label} {meta[key]}")
    if meta.get("seconds") is not None:
        options.append(f"took {meta['seconds']:.1f} s")
    if meta.get("cost") is not None:
        options.append(f"cost {meta['cost']:.4f} USD")
    if meta.get("part"):  # e.g. layer 2 of a decomposition: "image 2 of 5"; the cost above is its share
        options.append(f"image {meta['part'][0]} of {meta['part'][1]}")
    text = "# " + " | ".join(options) + "\n\n" + prompt + "\n"
    if suggestions:
        text += (f"\n{SEARCH_MARKER} (HTML; Google requires showing them when you publish grounded output)\n"
                 + "\n".join(suggestions) + "\n")
    return text


def parse_sidecar(text):
    """The fields of a sidecar written by any version of the script (1.x headers included)."""
    header, _, body = text.partition("\n")
    meta = {"model": None, "size": None, "aspect": None, "thinking": None, "search": False, "inputs": [],
            "follows": None, "id": None, "batch_job": None, "brand": None, "seconds": None, "cost": None,
            "task": None, "background": None, "mask": None, "video": None, "part": None}
    for part in header.lstrip("# ").split(" | "):
        part = part.strip()
        if part.startswith("model "):
            meta["model"] = part[6:]
        elif part in SIZES or CUSTOM_SIZE.fullmatch(part) or part == "size unknown":
            meta["size"] = None if part == "size unknown" else part
        elif part in TASKS:
            meta["task"] = part
        elif part.startswith("background "):
            meta["background"] = part[11:]
        elif part.startswith("mask "):
            meta["mask"] = part[5:]
        elif part.startswith("video "):
            meta["video"] = part[6:]
        elif re.fullmatch(r"image \d+ of \d+", part):
            meta["part"] = tuple(int(n) for n in re.findall(r"\d+", part))
        elif part.startswith("aspect "):
            meta["aspect"] = None if part[7:] == "auto" else part[7:]
        elif part.startswith("thinking "):
            meta["thinking"] = part[9:]
        elif part == "with search":
            meta["search"] = True
        elif part.startswith("inputs "):
            meta["inputs"] = [p.strip() for p in part[7:].split(", ") if p.strip()]
        elif part.startswith("follows "):
            meta["follows"] = part[8:]
        elif part.startswith("id "):
            meta["id"] = part[3:].strip() or None
        elif part.startswith("batch job "):
            meta["batch_job"] = part[10:]
        elif part.startswith("brand "):
            meta["brand"] = part[6:]
        elif re.fullmatch(r"took [\d.]+ s", part):
            meta["seconds"] = float(part[5:-2])
        elif re.fullmatch(r"cost [\d.]+ USD", part):
            meta["cost"] = float(part[5:-4])
    prompt, _, rest = body.lstrip("\n").partition("\n" + SEARCH_MARKER)
    meta["prompt"] = prompt.strip()
    meta["suggestions"] = [line for line in rest.splitlines()[1:] if line.strip()] if rest else []
    return meta


def normalize_size(text):
    """'0.5k' -> '512', '2k' -> '2K', '1920X1080' or '1920×1080' -> '1920x1080'."""
    text = str(text).strip()
    if text.lower() in ("512", "0.5k"):
        return "512"
    custom = re.fullmatch(r"(\d+)\s*[xX×]\s*(\d+)", text)
    return f"{custom.group(1)}x{custom.group(2)}" if custom else text.upper()


def read_sidecar(image_path):
    """Parsed sidecar of an image, or None when there is none."""
    sidecar = Path(image_path).with_suffix(".txt")
    if not sidecar.is_file():
        return None
    return parse_sidecar(sidecar.read_text(encoding="utf-8"))


# ---------- image headers ----------

def image_info(path):
    """{"format", "width", "height", "alpha", "orientation"} read from the file header of a PNG, JPEG or WebP,
    or None for anything else or a damaged file. Standard library only, so generate.py can check inputs
    before a paid call without Pillow. Width and height are as stored; a JPEG with EXIF orientation 5-8 is
    displayed with the two swapped (see displayed_size)."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return _png_info(data)
        if data[:2] == b"\xff\xd8":
            return _jpeg_info(data)
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return _webp_info(data)
    except (IndexError, ValueError):
        return None
    return None


def displayed_size(info):
    """(width, height) after EXIF orientation, the size the API and an image viewer use."""
    if info["orientation"] in (5, 6, 7, 8):
        return info["height"], info["width"]
    return info["width"], info["height"]


def _png_info(data):
    width, height = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    color_type = data[25]
    alpha = color_type in (4, 6)
    pos = 8
    while not alpha and pos + 8 <= len(data):  # a palette or grey image can carry transparency in tRNS
        length, kind = int.from_bytes(data[pos:pos + 4], "big"), data[pos + 4:pos + 8]
        if kind == b"tRNS":
            alpha = True
        if kind in (b"IDAT", b"IEND"):
            break
        pos += 12 + length
    return {"format": "png", "width": width, "height": height, "alpha": alpha, "orientation": 1}


def _exif_orientation(exif):
    """The orientation tag (1-8) from the TIFF structure inside an APP1 Exif segment, 1 when absent."""
    order = "little" if exif[:2] == b"II" else "big"
    ifd = int.from_bytes(exif[4:8], order)
    for i in range(int.from_bytes(exif[ifd:ifd + 2], order)):
        entry = exif[ifd + 2 + 12 * i: ifd + 14 + 12 * i]
        if int.from_bytes(entry[0:2], order) == 0x0112:
            value = int.from_bytes(entry[8:10], order)
            return value if 1 <= value <= 8 else 1
    return 1


def _jpeg_info(data):
    pos, orientation = 2, 1
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("not a JPEG marker")
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:  # markers without a length
            pos += 2
            continue
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        segment = data[pos + 4:pos + 2 + length]
        if marker == 0xE1 and segment[:6] == b"Exif\x00\x00":
            orientation = _exif_orientation(segment[6:])
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height, width = int.from_bytes(segment[1:3], "big"), int.from_bytes(segment[3:5], "big")
            return {"format": "jpeg", "width": width, "height": height, "alpha": False, "orientation": orientation}
        pos += 2 + length
    raise ValueError("no frame header")


def _webp_info(data):
    kind = data[12:16]
    if kind == b"VP8X":
        alpha = bool(data[20] & 0x10)
        width = int.from_bytes(data[24:27], "little") + 1
        height = int.from_bytes(data[27:30], "little") + 1
    elif kind == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        width, height = (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        alpha = bool(bits >> 28 & 1)
    elif kind == b"VP8 ":
        width = int.from_bytes(data[26:28], "little") & 0x3FFF
        height = int.from_bytes(data[28:30], "little") & 0x3FFF
        alpha = False
    else:
        raise ValueError("unknown WebP chunk")
    return {"format": "webp", "width": width, "height": height, "alpha": alpha, "orientation": 1}


def patches(width, height, side=32):
    """How many side x side patches an image of this size takes (Google sizes its tiers in 32 px patches)."""
    return -(-width // side) * -(-height // side)


# ---------- project ----------

def find_upwards(start, name):
    """The first `name` in `start` or a parent folder, stopping at the root of a git repository."""
    start = Path(start).resolve()
    for folder in (start, *start.parents):
        if (folder / name).exists():
            return folder / name
        if (folder / ".git").exists():
            return None
    return None


def project_root(start):
    """The folder of the brand kit, else the root of the git repository, else `start` itself."""
    kit = find_upwards(start, BRAND_FILE)
    if kit:
        return kit.parent
    start = Path(start).resolve()
    return next((f for f in (start, *start.parents) if (f / ".git").exists()), start)


def load_brand_kit(path):
    """Read and check a brand kit. Returns the dict with "path" added; raises ValueError with the reason."""
    path = Path(path)
    try:
        kit = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"Cannot read {path}: {exc}") from exc
    if not isinstance(kit, dict):
        raise ValueError(f"{path} must hold a JSON object.")
    personal = sorted(PERSONAL_FIELDS & kit.keys())
    if personal:
        raise ValueError(f"{path} sets {', '.join(personal)}. Spending limits and the currency are personal: put "
                         "them in ~/.config/nano-banana/config.json or the environment, not in a project file.")
    for key, value in kit.items():
        expected = BRAND_FIELDS.get(key)
        if expected is None:
            continue  # unknown fields are left for the agent (notes, $schema)
        if not isinstance(value, expected):
            raise ValueError(f"{path}: \"{key}\" has the wrong type.")
    if "size" in kit:
        kit["size"] = normalize_size(kit["size"])
    kit["path"] = path.resolve()
    kit["references"] = [str((path.parent / ref).resolve()) for ref in kit.get("references", [])]
    return kit


# ---------- spending ledger ----------

def ledger_path():
    return state_dir() / LEDGER_FILE


@contextmanager
def _locked(fd):
    """Hold an exclusive lock on the first byte of an open file while appending to it."""
    if os.name == "nt":
        import msvcrt

        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_LOCK, 1)  # retries for about 10 seconds
        try:
            yield
        finally:
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)


def ledger_record(model, size, usd, images=1, calls=1, batch=False, search=False, uncertain=False, job=None,
                  pending=False, now=None):
    return {"ts": (now or datetime.now().astimezone()).isoformat(timespec="seconds"), "model": model, "size": size,
            "images": images, "calls": calls, "batch": batch, "search": search, "usd": round(usd, 6),
            "uncertain": uncertain, "pending": pending, "job": job, "project": str(Path.cwd())}


def append_ledger(record, path=None):
    """Append one record as a single write under a lock, so parallel runs never interleave lines."""
    path = Path(path or ledger_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    line = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        with _locked(fd):
            os.write(fd, line)
    finally:
        os.close(fd)


def read_ledger(path=None):
    """All readable records; a damaged line is skipped rather than stopping a paid run."""
    path = Path(path or ledger_path())
    if not path.is_file():
        return []
    records = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def spending(records, now=None):
    """Totals for today and this month (local time). A batch job counts once: its last record wins, so the
    estimate written at submission is replaced by the real cost when the job is collected."""
    now = now or datetime.now().astimezone()
    today, month = now.strftime("%Y-%m-%d"), now.strftime("%Y-%m")
    jobs, single = {}, []
    for record in records:
        if record.get("job"):
            jobs[record["job"]] = record
        else:
            single.append(record)
    totals = {"today": 0.0, "month": 0.0, "search_month": 0, "uncertain_today": 0.0, "pending": 0}
    for record in single + list(jobs.values()):
        ts = str(record.get("ts", ""))
        usd = float(record.get("usd") or 0)
        if record.get("pending"):
            totals["pending"] += 1
        if ts[:7] == month:
            totals["month"] += usd
            if record.get("search"):
                totals["search_month"] += int(record.get("calls") or 1)
        if ts[:10] == today:
            totals["today"] += usd
            if record.get("uncertain"):
                totals["uncertain_today"] += usd
    return totals
