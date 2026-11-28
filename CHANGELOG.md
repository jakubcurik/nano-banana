# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [2.0.0] - 2026-11-28

From single API calls to a small asset pipeline for projects: spending across runs, a project brand kit, finished assets with a record of how they were made, and icons, contact sheets and a gallery.

### Added

- Spending ledger: every billed call goes into a per-user `ledger.jsonl` outside all projects (`%LOCALAPPDATA%\nano-banana` on Windows, `~/.local/state/nano-banana` elsewhere, `NANO_BANANA_STATE_DIR` overrides). Each run, and `--estimate`, ends with today's and this month's spending and the number of search-grounded calls this month. Parallel runs append safely; a batch job counts at its estimate until it is collected and never twice; a failed call that may have been billed counts at its estimate, marked uncertain.
- `--daily-limit` (also `NANO_BANANA_DAILY_LIMIT` and `daily_limit` in `config.json`) stops a run before the API call when today's spending plus the estimate would go above it.
- Brand kit: an optional `.nano-banana.json` in the project with style, palette, rules, reference images and default model, size and aspect ratio. The script takes the defaults and records the kit in each sidecar; the agent writes the style into the prompt. A kit cannot set spending limits or the currency. `--no-brand` ignores it for one run.
- `finish.py --lock` records a finished asset in the project's `nano-banana.lock.json`: prompt, model, options, finishing steps, source cost and checksum, with project-relative paths only.
- `finish.py --grid`: a numbered contact sheet of 2 or more images (long side at most 1568 px). `generate.py` prints the command after an `-n` run.
- `finish.py --preset icons` (favicon.ico 16/32/48, apple-touch-icon.png, icon-192.png, icon-512.png, plus the `<link>` tags and manifest entry) and `--preset og` (1200 x 630 WebP).
- `finish.py --mark X,Y,W,H` draws a box on a copy, to point the model at the part to edit. The prompting guide has the template and the results of a test on 2.1.
- `gallery.py`: a static HTML gallery of an output folder with search, model and size filters, follow-up lineage, pending batch jobs, and copy buttons for the prompt and a repeat command. Standard library only, no outside requests.
- Exchange rates from the Czech National Bank are cached for 12 hours by file age; when the bank is unreachable an older copy is used with a note.
- Batch jobs with `--search` save their search suggestions next to the image, like normal runs.
- `references/project-workflow.md`: brand kit, lockfile, placeholders in code, icons, gallery and the ledger.

### Changed

- `finish.py` without any step stops with an error instead of saving a recompressed copy. Several inputs are accepted only with `--grid`.
- Sidecars record input images as the paths given (not only their names) and the brand kit used. Sidecars from 1.x still read.
- `SKILL.md`: the agent always passes the image to `--follow-up`, uses `--batch` only when the user asks, reads the prompting guide before the first prompt, asks about `--no-store` for private photos of people, and generates only through `generate.py` (the tip on Google's own CLI is gone). Examples use `.jpg`, which the default model returns.
- Pillow 10.1 or newer for `finish.py`.

### Fixed

- A missing `--prompt-file` gives a clear message instead of a traceback.
- The default output folder gets its `.gitignore` also when it existed before the first image (for example with a prompt file in it).
- `.avif` inputs are sent with the right MIME type, and an `.avif` path works with `--follow-up` and `--delete`.
- `batch-jobs.json`, `last-interaction.txt`, the lockfile and the rate cache are written atomically, so a run killed by a timeout cannot leave a damaged file.
- Background removal on large images uses one flood fill instead of one per border pixel.

## [1.1.1] - 2026-11-28

### Fixed

- The real cost counts all output tokens. Real responses list only the image tokens per modality while the total output is a few hundred tokens higher (the model's short text answer among them); those are now billed at the text rate.
- `--format png` is refused before the call on models 2.1, 2 and lite, whose API accepts only JPEG. `models.json` records the accepted formats per model.
- A follow-up on a deleted or expired interaction explains what happened and suggests `-i` instead.
- The help no longer claims that new images default to 1:1; without `-a` the model picks the shape (16:9 in tests).

### Changed

- Documentation from live checks: measured call durations, what happens when you ask for transparency (the model paints a checkerboard into a JPEG), the output format, and a new terminal screenshot from a 1.1 run.

## [1.1.0] - 2026-11-28

### Added

- Batch jobs are recorded in `batch-jobs.json` in the output folder. `--wait MINUTES` (default 8, `0` = submit and exit) limits the wait, and `--batch-result [JOB]` collects the images in a later run. A job is collected only once.
- `--max-cost USD`: the script stops before the API call when the estimate is above the limit.
- After an API error the script says whether a retry is safe: a rejected request (4xx) was not billed, a server error or timeout may have been.
- The duration of every call is printed and stored in the `.txt` next to the image, together with the call's cost.
- `--follow-up path/to/image.png` continues from a picked image, reading the interaction ID from its `.txt`.
- `--delete IMAGE or ID` deletes a stored interaction at Google.
- `--name` sets the file-name stem.
- Defaults for the currency and the cost limit from `NANO_BANANA_CURRENCY` / `NANO_BANANA_MAX_COST` or `~/.config/nano-banana/config.json`.
- `scripts/finish.py`: crop to exact pixel sizes, convert to WebP, AVIF, JPEG or PNG, and make a flat background transparent.
- Skill instructions for shell time limits, finishing images for the web, series with a consistent character, and continuing from a picked variant.
- Tests for response parsing, costs, batch handling, `finish.py`, and a check that the documented prices match `models.json`.

### Changed

- **The default cost limit is 0.50 USD.** Runs whose estimate is higher (for example `-n 20 -s 4K`) now stop until you pass a higher `--max-cost`. Until 1.0.0 this was only an instruction to the agent.
- The real cost after a call now counts thinking and input tokens at their own rates, so it is slightly higher than the image-only estimate. `models.json` holds the text and input rates for every model.
- With `-n`, each image path is printed as soon as the file exists. The first API error stops the run with a summary and a non-zero exit code instead of a traceback.
- The default output folder `.cache/nano-banana` is created with a `.gitignore` that ignores it.
- Input images larger than about 14 MB in total are refused before the call.
- The agent infers purpose, aspect ratio and text from the request and the project, and asks only about what is missing.

### Fixed

- Normal output and errors no longer appear out of order when an agent reads them through a pipe.

## [1.0.0] - 2026-11-26

First release.

- Generate and edit images with the Nano Banana models (2.1, 2, Pro, Lite) through the Gemini API.
- Price estimate before every call, real cost after, in USD or another currency.
- Options are checked against the chosen model before the API is called.
- Follow-up edits, batch (half price), Google Search grounding, `--no-store`, JPEG or PNG output.
- A workflow for the agent and a prompting guide with templates.

[1.1.1]: https://github.com/jakubcurik/nano-banana/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/jakubcurik/nano-banana/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/jakubcurik/nano-banana/releases/tag/v1.0.0
