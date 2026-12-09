#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build a static HTML gallery of everything generated into an output folder.

    uv run --script gallery.py [FOLDER] [-o index.html] [--open]

FOLDER defaults to .cache/nano-banana in the current directory. The page is one file with inline CSS and
JavaScript and no outside requests; it shows the images newest first with their prompt, model, size,
cost and duration, filters by text, model and size, links follow-up edits to the image they continued,
lists batch jobs that are not collected yet, and copies the prompt or a command that repeats the run.
"""
import argparse
import html
import json
import shlex
import sys
import webbrowser
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import nb_shared  # noqa: E402  (next to this script; standard library only)

DEFAULT_DIR = ".cache/nano-banana"
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".svg")
GENERATE = HERE / "generate.py"


def repeat_command(meta):
    """A shell command that runs the same prompt and options again (a new image, not the same one)."""
    upscale = meta.get("task") == "upscale"
    parts = ["uv", "run", "--script", str(GENERATE)] + ([] if upscale else [meta["prompt"]])
    if meta.get("task"):
        parts.append({"upscale": "--upscale", "svg": "--svg", "layers": "--layers"}[meta["task"]])
    if meta.get("model"):
        parts += ["-m", meta["model"]]
    if meta.get("size"):
        parts += ["-s", meta["size"]]
    if meta.get("aspect"):
        parts += ["-a", meta["aspect"]]
    if meta.get("thinking"):
        parts += ["-t", meta["thinking"]]
    if meta.get("search"):
        parts.append("--search")
    if meta.get("background"):
        parts += ["--background", meta["background"]]
    for path in meta.get("inputs") or []:
        parts += ["-i", path]
    if meta.get("mask"):
        parts += ["--mask", meta["mask"]]
    if meta.get("video"):
        parts += ["--video", meta["video"]]
    if meta.get("follows"):
        parts += ["--follow-up", meta["follows"]]
    return " ".join(shlex.quote(p) for p in parts)


def collect(folder, page_dir):
    """The gallery items (newest first) and the batch jobs that still wait to be collected."""
    items = []
    for image in Path(folder).iterdir():
        if image.suffix.lower() not in IMAGE_SUFFIXES or not image.is_file():
            continue
        meta = nb_shared.read_sidecar(image)
        if meta is None:
            continue
        stat = image.stat()
        items.append({
            "src": Path(image.resolve()).relative_to(page_dir.resolve()).as_posix()
            if image.resolve().is_relative_to(page_dir.resolve()) else image.resolve().as_uri(),
            "name": image.name, "time": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
            "sort": stat.st_mtime, "kb": round(stat.st_size / 1024), "model": meta["model"], "size": meta["size"],
            "aspect": meta["aspect"], "thinking": meta["thinking"], "search": meta["search"],
            "inputs": meta["inputs"], "id": meta["id"], "follows": meta["follows"], "batch_job": meta["batch_job"],
            "seconds": meta["seconds"], "cost": meta["cost"], "prompt": meta["prompt"], "task": meta["task"],
            "background": meta["background"], "mask": meta["mask"], "part": meta["part"],
            "grounded": bool(meta["suggestions"]), "command": repeat_command(meta),
        })
    items.sort(key=lambda item: item["sort"], reverse=True)
    pending = []
    jobs_file = Path(folder) / "batch-jobs.json"
    if jobs_file.is_file():
        try:
            jobs = json.loads(jobs_file.read_text(encoding="utf-8"))
        except ValueError:
            jobs = []
        for job in jobs if isinstance(jobs, list) else []:
            if isinstance(job, dict) and not job.get("collected"):
                pending.append({"job": job.get("job"), "submitted": job.get("submitted"), "model": job.get("model"),
                                "count": job.get("count"), "prompt": job.get("prompt") or ""})
    return items, pending


def script_json(data):
    """JSON that is safe inside a <script> element."""
    return (json.dumps(data, ensure_ascii=False)
            .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))


def render(items, pending, folder):
    total = sum(item["cost"] or 0 for item in items)
    data = {"items": items, "pending": pending, "folder": str(Path(folder).resolve()), "total": round(total, 4)}
    return PAGE.replace("__TITLE__", html.escape(f"nano-banana: {Path(folder).resolve()}")).replace(
        "__DATA__", script_json(data))


def build(folder, out=None):
    folder = Path(folder)
    if not folder.is_dir():
        sys.exit(f"No output folder at {folder}. Pass the folder that holds the images (the -o of generate.py).")
    out = Path(out) if out else folder / "index.html"
    items, pending = collect(folder, out.parent)
    out.parent.mkdir(parents=True, exist_ok=True)
    nb_shared.atomic_write_text(out, render(items, pending, folder))
    return out, items, pending


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build a static HTML gallery of generated images.")
    ap.add_argument("folder", nargs="?", default=DEFAULT_DIR, help=f"output folder (default {DEFAULT_DIR})")
    ap.add_argument("-o", "--out", help="HTML file to write (default: index.html in the folder)")
    ap.add_argument("--open", action="store_true", help="open the page in the default browser")
    a = ap.parse_args(argv)
    out, items, pending = build(a.folder, a.out)
    print(f"Saved: {out} ({len(items)} images" + (f", {len(pending)} batch jobs not collected" if pending else "")
          + ")")
    if a.open:
        webbrowser.open(out.resolve().as_uri())


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root { color-scheme: light dark; --bg: #f6f5f1; --card: #fff; --text: #1d1d1b; --muted: #6b6a65; --line: #e2e0d8;
  --accent: #c99a00; --chip: #f0eee6; }
@media (prefers-color-scheme: dark) { :root { --bg: #161615; --card: #20201e; --text: #ecebe6; --muted: #9c9a92;
  --line: #34332f; --accent: #f2c230; --chip: #2b2a27; } }
* { box-sizing: border-box; }
body { margin: 0; font: 14px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); }
header { position: sticky; top: 0; z-index: 2; background: var(--bg); border-bottom: 1px solid var(--line);
  padding: 14px 20px; display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: center; }
h1 { font-size: 16px; margin: 0 12px 0 0; }
h1 span { color: var(--muted); font-weight: 400; }
input, select { font: inherit; color: inherit; background: var(--card); border: 1px solid var(--line);
  border-radius: 8px; padding: 6px 10px; }
input[type=search] { min-width: 260px; flex: 1; max-width: 420px; }
.stats { color: var(--muted); margin-left: auto; }
main { padding: 20px; }
.pending { background: var(--chip); border-radius: 10px; padding: 10px 14px; margin-bottom: 18px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 18px; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 12px; overflow: hidden;
  display: flex; flex-direction: column; scroll-margin-top: 90px; }
.card.flash { outline: 3px solid var(--accent); }
.thumb { display: block; background: repeating-conic-gradient(var(--chip) 0 25%, transparent 0 50%) 0 0/16px 16px; }
.thumb img { display: block; width: 100%; height: 240px; object-fit: contain; }
.body { padding: 10px 12px 12px; display: flex; flex-direction: column; gap: 8px; flex: 1; }
.chips { display: flex; flex-wrap: wrap; gap: 4px; }
.chip { background: var(--chip); border-radius: 999px; padding: 1px 8px; font-size: 12px; }
.chip.cost { background: var(--accent); color: #1d1d1b; }
.prompt { margin: 0; white-space: pre-wrap; overflow: hidden; display: -webkit-box; -webkit-line-clamp: 4;
  -webkit-box-orient: vertical; cursor: pointer; }
.prompt.open { display: block; }
.meta { color: var(--muted); font-size: 12px; }
.meta a { color: inherit; }
.actions { display: flex; gap: 6px; margin-top: auto; }
button { font: inherit; font-size: 12px; color: inherit; background: var(--chip); border: 1px solid var(--line);
  border-radius: 7px; padding: 4px 10px; cursor: pointer; }
button:hover { border-color: var(--accent); }
.empty { color: var(--muted); padding: 40px 0; text-align: center; }
</style>
</head>
<body>
<header>
  <h1>nano-banana <span id="folder"></span></h1>
  <input type="search" id="q" placeholder="Search prompts, file names, IDs">
  <select id="model"><option value="">All models</option></select>
  <select id="size"><option value="">All sizes</option></select>
  <span class="stats" id="stats"></span>
</header>
<main>
  <div id="pending"></div>
  <div class="grid" id="grid"></div>
  <p class="empty" id="empty" hidden>No image matches.</p>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const data = JSON.parse(document.getElementById("data").textContent);
const byId = new Map(data.items.filter(i => i.id).map(i => [i.id, i]));
const children = new Map();
for (const item of data.items) if (item.follows) {
  if (!children.has(item.follows)) children.set(item.follows, []);
  children.get(item.follows).push(item);
}
const el = (tag, props = {}, ...kids) => {
  const node = Object.assign(document.createElement(tag), props);
  for (const kid of kids) if (kid != null) node.append(kid);
  return node;
};
const anchor = item => "img-" + item.name.replace(/[^a-zA-Z0-9_-]/g, "_");
function jump(item) {
  const card = document.getElementById(anchor(item));
  if (!card) return;
  card.hidden = false;
  card.scrollIntoView({ behavior: "smooth", block: "start" });
  card.classList.add("flash");
  setTimeout(() => card.classList.remove("flash"), 1600);
}
function copy(text, button) {
  const done = () => { const old = button.textContent; button.textContent = "Copied"; setTimeout(() => button.textContent = old, 1200); };
  if (navigator.clipboard && window.isSecureContext !== false) {
    navigator.clipboard.writeText(text).then(done, () => fallback(text, done));
  } else fallback(text, done);
}
function fallback(text, done) {
  const area = el("textarea", { value: text });
  document.body.append(area); area.select(); document.execCommand("copy"); area.remove(); done();
}
function link(item, label) {
  const a = el("a", { href: "#" + anchor(item), textContent: label });
  a.addEventListener("click", e => { e.preventDefault(); jump(item); });
  return a;
}
function card(item) {
  const chips = el("div", { className: "chips" });
  const add = (text, cls) => text && chips.append(el("span", { className: "chip" + (cls ? " " + cls : ""), textContent: text }));
  add(item.cost != null ? item.cost.toFixed(4) + " USD" : "", "cost");
  add(item.model ? "model " + item.model : "");
  add(item.size); add(item.aspect); add(item.thinking ? "thinking " + item.thinking : "");
  add(item.search ? "search" : ""); add(item.batch_job ? "batch" : ""); add(item.task || "");
  add(item.background ? "background " + item.background : ""); add(item.mask ? "mask" : "");
  add(item.part ? item.part[0] + "/" + item.part[1] : "");
  add(item.seconds != null ? item.seconds.toFixed(1) + " s" : "");
  const dims = el("span", { className: "chip", textContent: "…" });
  chips.append(dims);
  const img = el("img", { src: item.src, alt: item.prompt.slice(0, 120), loading: "lazy" });
  img.addEventListener("load", () => dims.textContent = img.naturalWidth + "×" + img.naturalHeight);
  const prompt = el("p", { className: "prompt", textContent: item.prompt, title: "Click to expand" });
  prompt.addEventListener("click", () => prompt.classList.toggle("open"));
  const meta = el("div", { className: "meta" }, item.time + " · " + item.name + " · " + item.kb + " KB");
  if (item.inputs.length) meta.append(el("div", { textContent: "inputs: " + item.inputs.join(", ") }));
  if (item.follows) {
    const parent = byId.get(item.follows);
    meta.append(el("div", {}, "follows ", parent ? link(parent, parent.name) : item.follows + " (not in this folder)"));
  }
  const kids = item.id ? children.get(item.id) || [] : [];
  if (kids.length) {
    const line = el("div", {}, "followed by ");
    kids.forEach((kid, i) => { if (i) line.append(", "); line.append(link(kid, kid.name)); });
    meta.append(line);
  }
  if (item.grounded) meta.append(el("div", { textContent: "search suggestions in the .txt (show them when publishing)" }));
  const copyPrompt = el("button", { textContent: "Copy prompt" });
  copyPrompt.addEventListener("click", () => copy(item.prompt, copyPrompt));
  const copyCommand = el("button", { textContent: "Copy command", title: item.command });
  copyCommand.addEventListener("click", () => copy(item.command, copyCommand));
  const node = el("article", { className: "card", id: anchor(item) },
    el("a", { className: "thumb", href: item.src, target: "_blank" }, img),
    el("div", { className: "body" }, chips, prompt, meta, el("div", { className: "actions" }, copyPrompt, copyCommand)));
  node.dataset.search = [item.prompt, item.name, item.id || "", item.follows || ""].join(" ").toLowerCase();
  node.dataset.model = item.model || ""; node.dataset.size = item.size || "";
  return node;
}
const grid = document.getElementById("grid");
document.getElementById("folder").textContent = data.folder;
for (const [id, key] of [["model", "model"], ["size", "size"]]) {
  const select = document.getElementById(id);
  [...new Set(data.items.map(i => i[key]).filter(Boolean))].sort().forEach(v => select.append(el("option", { value: v, textContent: v })));
}
const cards = data.items.map(card);
grid.append(...cards);
if (data.pending.length) {
  const box = el("div", { className: "pending" }, el("strong", { textContent: "Batch jobs not collected yet" }));
  for (const job of data.pending) box.append(el("div", { className: "meta",
    textContent: `${job.job} · submitted ${job.submitted || "?"} · model ${job.model || "?"} · ${job.count || "?"} image(s) · ${job.prompt.slice(0, 100)}` }));
  box.append(el("div", { className: "meta", textContent: "Collect them with generate.py --batch-result." }));
  document.getElementById("pending").append(box);
}
function filter() {
  const q = document.getElementById("q").value.trim().toLowerCase();
  const model = document.getElementById("model").value, size = document.getElementById("size").value;
  let shown = 0, cost = 0;
  cards.forEach((node, i) => {
    const ok = (!q || node.dataset.search.includes(q)) && (!model || node.dataset.model === model) && (!size || node.dataset.size === size);
    node.hidden = !ok;
    if (ok) { shown++; cost += data.items[i].cost || 0; }
  });
  document.getElementById("stats").textContent = `${shown} of ${data.items.length} images · ${cost.toFixed(4)} USD`;
  document.getElementById("empty").hidden = shown > 0 || !data.items.length;
}
for (const id of ["q", "model", "size"]) document.getElementById(id).addEventListener("input", filter);
filter();
if (!data.items.length) grid.append(el("p", { className: "empty", textContent: "No generated images with a sidecar .txt in this folder yet." }));
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
