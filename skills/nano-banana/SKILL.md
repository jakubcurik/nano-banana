---
name: nano-banana
description: >
  Generate and edit images with Google's Nano Banana models through the Gemini API, with a price
  estimate before every call, the real cost after it, and an optional daily limit. Use whenever the
  user wants an AI-made or AI-edited image, even without saying "Nano Banana": illustrations, hero
  images, banners, icons, mockups, infographics, images with text, photo retouching, removing or
  adding things, style changes, combining photos, transparent PNGs and cutouts, masked edits,
  splitting an image into layers, layered SVG, upscaling to 4K or 8K, a thumbnail from a video.
  Also use when the user hands over a finished prompt, even as JSON, to finish images for a website
  or app (exact pixel size, WebP, favicon and app icons, Open Graph image), and for image work across
  a project (brand kit, asset lockfile, placeholders in code, gallery). For a specific animal species
  or real-world object where accuracy matters, generate only with 2-3 reference photos. Do not use
  for charts built from data (use code for those).
license: MIT
compatibility: Needs uv (https://docs.astral.sh/uv/) or Python 3.11+ with google-genai 3.8+ (and Pillow 10.1+ for finish.py), network access, and a Gemini API key with billing enabled (image models have no free tier).
metadata:
  author: jakubcurik
  version: "2.1.0"
---

# Gemini image generation (Nano Banana)

The scripts live in `scripts/` in this skill's folder (`<skill-dir>` below is the folder that holds this `SKILL.md`). Run them with `uv`, which installs what they need by itself:

| Script | Does | Needs |
|---|---|---|
| `generate.py` | generates and edits images: price estimate, limits, batch jobs, spending ledger | google-genai |
| `finish.py` | crops, converts, cuts out, icon sets, contact sheets, marked areas, masks, asset lockfile | Pillow |
| `gallery.py` | static HTML gallery of an output folder | nothing |

```bash
uv run --script <skill-dir>/scripts/generate.py "English prompt" [options]
```

Prices and model data live in `scripts/models.json`; `scripts/nb_shared.py` holds code the scripts share.

## Options of generate.py

| Option | Meaning |
|---|---|
| `-m 3 / 2.1 / 2 / pro / lite` | model, default `3` (or the brand kit's) |
| `-s 1K / 2K / 4K / 8K` | resolution, default `1K` or the brand kit's. 8K only on model `3`, 512 only on model `2`. Model `3` also takes an exact size such as `-s 1920x1080` (about 0.26-4.2 megapixels, ratio up to 8:1, without `-a`; billed as 1K up to 1 megapixel, above that as 2K) |
| `-a 16:9` | aspect ratio: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9; also 1:4, 4:1, 1:8, 8:1 on models 3, 2.1 and 2. Without it, edits keep the input's shape and the model picks one for new images (16:9 in tests), so always pass it for new images |
| `-i photo.jpg` | input image for editing or as a reference, repeatable (max 14, together at most about 14 MB). With `--mask` the first `-i` is the image to edit |
| `-t minimal / medium / high` | thinking level (3 and 2.1: all three, default medium; 2 and lite: minimal/high; Pro: not configurable) |
| `--background transparent / opaque / auto` | model 3: `transparent` returns a PNG with a real alpha channel; `opaque` forces a background; `auto` lets the model decide from the prompt and the input |
| `--mask mask.png` | model 3: change only the white area of a binary PNG mask in the first `-i` image (same pixel size, 512x512 to 2K). Make the mask with `finish.py photo.jpg --mask-area X,Y,W,H` |
| `--upscale` | model 3: upscale the `-i` images (1-14, one result each) or the `--follow-up` result to `-s 2K` (default), `4K` or `8K`, keeping the image. No prompt, no `-a`. 8K needs a 2K input |
| `--layers [N]` | model 3: split one image (`-i` or `--follow-up`) into 3-6 full-size PNG layers, the inpainted background first; `N` fixes the count. Without a prompt Google's recommended wording is used; thinking defaults to high |
| `--svg` | model 3: a layered SVG with editable text and named groups, plus a flattened PNG preview. Single turn only (no `--follow-up`, no `--search`) |
| `--video FILE or URL` | a video file or a public YouTube link as input, for a thumbnail, poster or infographic of the video (models 3, 2.1, 2, lite). Billed as input tokens, about 70 per second of video |
| `--search` | Google Search grounding incl. image search (3, 2.1, 2, Pro; not lite) |
| `--follow-up IMAGE` | edit an earlier result with a new prompt; the model remembers the image. Give the image path (its `.txt` holds the ID) or an interaction ID |
| `-n 4` | number of calls, each one is billed |
| `-o folder` | output folder, default `.cache/nano-banana` in the current directory (with a `.gitignore` that ignores it) |
| `--name hero` | file-name stem instead of the start of the prompt |
| `--format png / jpeg` | output file format. Model 3 returns JPEG by default and PNG on request (and for transparency and layers); models 2.1, 2 and lite return only JPEG, so the script refuses `png` for them |
| `--prompt-file file` | read the prompt from a file instead of the command line |
| `--no-store` | ask Google not to keep the interaction (then `--follow-up` is impossible) |
| `--delete IMAGE or ID` | delete a stored interaction at Google (sensitive photos); generates nothing |
| `--batch` | half price, the result can take up to 24 h (models 3, 2.1 and lite; plain generation and edits only); only when the user asks for it |
| `--wait 8` | with `--batch`: minutes to wait before exiting (default 8, `0` = submit and exit) |
| `--batch-result [JOB]` | collect a batch job: saves its images if it is done, otherwise reports its state. Default: the last job recorded in the output folder |
| `--estimate` | only print the estimated price, generate nothing |
| `--max-cost 0.50` | stop before the API call when the estimate is above this many USD (default 0.50) |
| `--daily-limit 2` | stop before the API call when today's spending plus the estimate is above this many USD (default off) |
| `--no-brand` | ignore the project's brand kit for this run |
| `--currency CZK` | also show prices in another currency (rate from the Czech National Bank, cached for 12 hours) |

The script checks that the model supports the requested combination before it calls the API, including Google's documented limits for masks, upscaling, layers and SVG (mask format and size, 8K input size, single turn). For every call it prints how long the API took, the path of each image as soon as it is saved, and the real cost from the reported tokens: image output, thinking and input. Next to every image it saves a `.txt` file with the prompt, the options, the interaction ID, the duration and the cost. If a call of an `-n` run fails, the images saved before it stay, the run stops, and a summary lists what was saved and what failed (exit code 1).

**Calls that return several images.** A layer split returns every layer, an upscale one image per input, `--svg` the SVG and its preview, and a prompt that asks for several cutouts several images. Each image is billed. The script saves all of them, names what each one is, and records in each sidecar its share of the call's cost (`image 2 of 5`), so the shares add up to what was billed. The estimate counts the most a call can return (6 layers, one image per upscaled input, 2 for SVG).

Every billed call also goes into a per-user spending ledger outside the project, and each run ends with `Spent with nano-banana: today ..., this month ...` (plus search-grounded calls this month, 5,000 of which are free). Details in [references/project-workflow.md](references/project-workflow.md), section 6.

Defaults for `--currency`, `--max-cost` and `--daily-limit` can come from the environment (`NANO_BANANA_CURRENCY`, `NANO_BANANA_MAX_COST`, `NANO_BANANA_DAILY_LIMIT`) or from `~/.config/nano-banana/config.json` (`{"currency": "CZK", "max_cost": 0.5, "daily_limit": 2}`). The command line wins over the environment, the environment over the file.

Put a long prompt in a file (`--prompt-file .cache/nano-banana/prompt.txt`) rather than into the command line. That avoids shell quoting problems.

## Choosing a model

| Model | Use it when | Price 1K / 2K / 4K (USD) |
|---|---|---|
| **3** | almost always: Google's current model, same price as 2.1, precise local edits, transparency, masks, layers, SVG, upscaling to 8K (0.340); up to 10 object and 4 character references | 0.034 / 0.050 / 0.113 |
| **2.1** | the previous default; try it when a style change or stylized look matters (Google's own evaluation rates it above 3 there); up to 10 object and 4 character references | 0.034 / 0.050 / 0.113 |
| **2** | only when you need 512 px or the others fail. Deprecated by Google, no shutdown date yet; up to 10 object and 4 character references | 0.067 / 0.101 / 0.151 (512 px: 0.045) |
| **pro** | the hardest prompts and dense text inside photographed scenes; up to 6 object and 5 character references plus 3 style references | 0.134 / 0.134 / 0.24 |
| **lite** | lots of simple images, 1K only, no search, weak at multi-image input and follow-ups | 0.034 |

All models take at most 14 input images in total. Prices are a snapshot from 9 Dec 2026 (USD per image, image output only). `--estimate` prints the number for the current options, and `scripts/models.json` is the one place to update when Google changes the price list (<https://aistudio.google.com/docs/pricing>); a test checks that this table and the READMEs agree with it. Batch is half price where `models.json` has a batch price.

## Time limits of your shell

Google publishes no latency figures. Measured by the script with model 3 on 9 Dec 2026 (one run each): 10.9-14.1 s for a 1K image, an edit, a masked edit, an exact size or a 2K upscale; 20.6 s with a YouTube video as input; 33 s for an 8K upscale; 47 s for `--svg`; 70 s for `--layers` (5 layers); a batch job 2.8 minutes. Earlier on model 2.1: 11.1-20.5 s per 1K call over 13 calls. Google warns that layer splits and 4K/8K output at high thinking can take several minutes; the script waits up to 10 minutes for a call.

A shell call killed by its timeout loses the image, and the image may still be billed. So:

- Set the timeout of the shell call generously: at least 2 minutes per image, and the tool's maximum (often 10 minutes) for `-n` runs, 4K, 8K, `--upscale`, `--layers` and `--svg`. A default 2-minute timeout is too short for `-n 4`.
- Run anything longer in the background and read its output when it ends.
- Batch jobs: the script waits `--wait` minutes (default 8, under a 10-minute tool limit) and exits with the command to collect the result later.

## Workflow

1. **Work out the purpose.** Infer from the request and the project first: where the image goes (a hero in a 16:9 slot, an Open Graph image, a print flyer), the aspect ratio, whether text appears in it, whether it needs a transparent background, the style the project already uses. If the project has a `.nano-banana.json` (brand kit; `generate.py` prints `Brand kit:` when it finds one), read it and keep its style, palette, rules and references in every prompt without asking again. Ask only for what is missing and changes the result. The purpose sets the resolution: web usually 2K, print 4K or an upscale to 8K, previews 1K. When the user makes a series for a whole site or app and there is no kit, offer to save the approved style into one ([references/project-workflow.md](references/project-workflow.md), section 1).
2. **When anatomy or appearance matters** (a specific animal or plant species, a real object, building or product), never generate from text alone. Get 2-3 reference photos first (from the user, from the project, or found on the web), show them to the user to confirm they really show that species or thing, and pass them with `-i`. In the prompt, call them the binding reference for shape, proportions and coloring. From text alone the model confidently invents details that look plausible and are wrong.
   **Private photos of real people** (the user, family, clients): ask whether to send them with `--no-store` before the first call; Google otherwise keeps them for 55 days.
3. **Write the prompt.** Read [references/prompting.md](references/prompting.md) before you write the first prompt in a session, then follow it; section 7 covers the tools of model 3. Write in English, in full sentences, not keyword lists. Show the user a short summary of what will be generated, in their language. For photos of people and real-life scenes, read section 6 (photorealism) of the guide.
   **A finished prompt from the user** (even JSON) is sent as it is if they want that. Check it first against section 5 of the guide: contradictions between fields (aspect ratio vs orientation), convert ratio and resolution to `-a` and `-s`, and warn that a `negative_prompt` field is read as plain text. If the user has no format preference, offer to convert JSON into flowing text.
4. **Watch the cost.** Every call costs money. The script refuses to run when the estimate is above `--max-cost` (default 0.50 USD) or when it would take today's spending above `--daily-limit`, and prints the price. Then tell the user the price and wait for their go-ahead; raise a limit only after they agree, never on your own. Ask first for more than 4 images too, even when they fit under the limit (a layer split counts as up to 6). After a run, report the real cost it printed, and today's total when it is getting high.
   **After an error,** read the `Retry:` line the script prints. A rejected request (4xx: invalid options, key, billing, quota or rate limit) was not billed, so fix the cause and run it again. A server error (5xx), a timeout or a dropped connection may have been generated and billed: do not retry on your own, tell the user and let them decide. The `Saved:` lines before the error are real images; use them.
5. **Look at the result.** Open the image with your image-viewing tool, compare it with the request (and with the reference photos), and give the user the file path and a short assessment. Check composition separately (cropping, headroom, position of the subject) and the direction of light; the model often ignores both. After `-n` variants or a layer split, run the `finish.py --grid` command the script prints and look at that one numbered sheet instead of each file (transparent images sit on a checkerboard there); show it to the user so they can pick by number.
6. **Refine.** Small changes go through `--follow-up`, and the prompt lists what must not change. It is cheaper and more consistent than generating again. Always pass the image you continue from: `--follow-up path/to/that-image.jpg` (or its interaction ID). Without a value the script takes the last image generated in the output folder, which may be another variant or another agent's image.
   **Faithful edits** (everything must stay the same except one thing, such as the light or the time of day): pass the original image with `-i` and say in the prompt exactly what must not change (face, expression, direction of the gaze, pose, hands, objects, clothing, framing). In a test this kept far more of the original than `--follow-up`, which redraws the whole scene and tends to shift the pose and the gaze. Compare the result with the original and rerun a few times: the gaze and the head angle drift most.
   **An edit that must stay in one place** (one of several similar things, a product swap): on model 3 use a hard mask. Make it with `finish.py photo.jpg --mask-area X,Y,W,H` (repeatable, white = edit), then `generate.py "what to do inside the area" -i photo.jpg --mask photo-mask.png`. Include in the white area everything that should change, shadows too. In a test (9 Dec 2026) a croissant became a muffin and only 1.45% of the pixels outside the mask changed noticeably. The image must be 512x512 to 2K and opaque; for a larger one, scale it down first, edit, and upscale the result. On other models draw a box with `finish.py photo.jpg --mark X,Y,W,H` and use the template "Changing a marked area" in the prompting guide; the model finds the place well but may do less than asked.
   **Same image in a higher resolution:** use `--upscale` on model 3 (`-i image.jpg -s 4K`, or `--follow-up image.jpg -s 8K`): it keeps the image and only adds detail. Sending the same prompt again with `-s 4K` gives a completely different image. 8K needs a 2K input: upscale to 2K first, then to 8K. At 100% zoom an 8K upscale is softer than a native image; check it before print.
   **Same image in another aspect ratio:** use `--follow-up` with the new `-a` and a prompt like "Recreate this exact photo as a horizontal image... Keep everything else the same." In testing, a vertical portrait converted to horizontal this way kept the person, clothing, setting and light, and the model only painted in the surroundings. The model redraws the image, so compare the result with the original. If it is unclear whether the user wants the same image or a new variant, ask.
7. **A series with the same character or style** (several scenes with one mascot, a set of icons): pass the best image so far with `-i` in every later prompt and name it as the reference for the character or style ("the banana character from the provided image"). Google advises including previously generated images in later prompts to keep them consistent. Mind the reference limits in the model table. The brand kit's `references` serve the same purpose across sessions.
8. **Comparing variants** (two prompts, JSON vs. text, two models): do not conclude anything from a single image, differences are often chance. For a real comparison generate at least 3-4 images per variant (`-n`), state the price first, and compare them on `--grid` sheets.
9. **Finish and clean up.** Images in the default `.cache/nano-banana` are ignored by git through the folder's own `.gitignore`. Move an image that will be used into the project with `finish.py ... -o <project path> --lock`, finished for its purpose (next section); `--lock` records its prompt and options in the project's `nano-banana.lock.json`. When the user lost track of many images, offer `gallery.py`.

**Images for a whole page or app** (placeholders in code, many assets at once, icons): follow [references/project-workflow.md](references/project-workflow.md).

## Model 3: layers, SVG, cutouts and video

- **Layers** (`--layers -i poster.png`): layer 0 is the background with the subjects removed and filled in; layers 1-N are the subjects on transparent, full-size PNGs at their original position. Stack them to rebuild the scene, animate parallax, or swap one element. The background layer is redrawn as a whole, so pixels outside the removed objects can shift a little. Name the elements to separate in the prompt for cleaner boundaries. In a test a photo with a mug and a croissant gave 5 layers (background, light, mug, croissant, crumbs) in 70 s for 0.22 USD.
- **Layered SVG** (`--svg`): a self-contained SVG with live `<text>`, named `<g>` groups and embedded raster layers (base64), plus a PNG preview; billed as two images plus the SVG code as text (a 1K poster cost 0.11 USD). The SVG in the test loaded its fonts from Google Fonts with `@import`, so a web page that uses it sends requests to Google; self-host the fonts or replace the import before publishing.
- **Cutouts** (object segmentation): `-i scene.jpg --background transparent` and a prompt that names the object and says whether it stays at its original position or is centered as a standalone cutout. Several objects in one prompt come back as several images, each billed.
- **Depth, normal and segmentation maps** (promptable perception): ask in the prompt for a depth map, surface normals or an instance segmentation of the input, with `--format png` (JPEG compression damages the values). See section 7 of the prompting guide.
- **Video input** (`--video clip.mp4` or a YouTube link): the model watches the video and draws from it, for example a thumbnail. Local files count toward the 14 MB input limit; a 90-second YouTube video took 6,330 input tokens (under 1 US cent).

## Batch jobs

Use `--batch` only when the user asks for it (cheaper, but they wait up to 24 hours); never pick it on your own to save money. It is half price (a test run on model 3 took 2.8 minutes, on 2.1 about 2 minutes). Batch jobs cover plain generation and edits; transparency, masks, upscaling, layers, SVG, video and exact sizes are refused with `--batch` (not checked in batch jobs yet). The script records the job in `batch-jobs.json` in the output folder, waits up to `--wait` minutes, and saves the images right away if the job is done by then. Otherwise it exits normally and prints the command to collect the result. Collect later with `--batch-result` (the last recorded job) or `--batch-result batches/...`, using the same `-o`. A job that is still running is only reported; a finished job is saved once, and collecting it again lists the files instead of duplicating them. Ctrl+C while waiting stops only the waiting; the job keeps running and is billed.

## Finishing for the web

The model returns fixed aspect ratios and sizes (model 3 also exact sizes). For exact pixel dimensions on other models, or a web format, generate the nearest aspect ratio, then crop with `finish.py` (Pillow, installed by `uv`):

```bash
uv run --script <skill-dir>/scripts/finish.py hero.jpg --size 1200x630 --format webp
```

| Target | Pixels | Generate with | Finish with |
|---|---|---|---|
| Open Graph / social share image | 1200 x 630 | `-a 16:9 -s 2K` (or `-s 1200x630` on model 3) | `--preset og` |
| Full-width hero | 1920 x 1080 | `-a 16:9 -s 2K` (or `-s 1920x1080` on model 3) | `--size 1920x1080 --format webp` |
| Square product or avatar | 1080 x 1080 | `-a 1:1 -s 2K` (1K is 1024 px, too small) | `--size 1080x1080` |
| Instagram portrait | 1080 x 1350 | `-a 4:5 -s 2K` | `--size 1080x1350` |
| Favicon and app icons | 16-512 | `-a 1:1 -s 1K --background transparent` | `--preset icons -o public/` |

- `--size WxH` scales and crops to exactly that size (cover fit); `--keep top / left / bottom-right ...` chooses the part that stays (default center). `--size 1200x` only scales.
- `--format webp` (or `avif`, `jpeg`, `png`) with `--quality 82` by default. WebP is the usual choice for photos and illustrations; PNG for flat graphics that need sharp edges. WebP, PNG and AVIF keep transparency.
- `--preset icons` writes favicon.ico, apple-touch-icon.png, icon-192.png and icon-512.png into a folder and prints the `<link>` tags and manifest entry; `--preset og` is 1200 x 630 WebP.
- `--grid` lays 2 or more images out in one numbered sheet; `--mark X,Y,W,H` draws a box around an area to edit; `--mask-area X,Y,W,H` writes a mask for `--mask`; `--lock` records the result in the project's lockfile. Images are read upright (EXIF rotation applied).
- **Transparency on model 3:** `--background transparent` returns a PNG with a real alpha channel, also for soft edges, glass and smoke. In a test a banana icon came back as an RGBA PNG with 88% fully transparent pixels and clean edges. Describe only the subject: do not mention a checkerboard or a white, black or solid background (Google: it leaves fringes); for glass or smoke say "semi-transparent in the alpha channel". When cropping, treat alpha below 16 as empty. Editing an RGBA input keeps its alpha with `--background transparent`; `--background opaque` puts the asset onto a new background.
- **Transparency on other models:** they return only JPEG and cannot be asked for transparency (2.1 painted a grey-and-white checkerboard into the pixels). Ask for a single flat background color that does not appear in the subject ("on a plain, solid light grey background, no shadow"), then run `finish.py logo.jpg --transparent` (color from the corners) or `--transparent "#d8d8d6"`. It removes only background connected to the image border; it is a color key, not a matting model, so soft shadows, gradients and hair stay or leave a fringe. Open the result on a dark background and check the edges.
- `finish.py` writes next to the input (`hero-1200x630.webp`) or to `-o`, never over the input or into this skill's folder. Without any step it stops with an error instead of copying.

## API key

The script looks for the key in `GEMINI_API_KEY` (or `GOOGLE_API_KEY`), otherwise in `~/.config/nano-banana/api-key`. If it is missing, ask the user to create one in [Google AI Studio](https://aistudio.google.com/apikey) with billing enabled and to save it themselves. Never print the key or store it in a project: it could be abused on the user's account. An error 402 or a message about depleted prepayment credits means the account needs credit; that request was not billed.

## Limits and good to know

- The model invents details. A specific species, real object or building needs 2-3 reference photos through `-i` (step 2); neither text nor `--search` is enough. Even with photos, check the result against them. Model 3 also adds things nobody asked for (real brand logos, extra people, extra captions): invent a brand name for mockups and say "No other text."
- All images carry an invisible SynthID watermark and C2PA Content Credentials, also edited real photos. In the EU, a realistic image of real-looking people, places or events that is published needs a visible note that it is AI-generated (AI Act, Article 50); the watermark alone is not enough.
- Refusals for content reasons (`PROHIBITED_CONTENT`, `IMAGE_RECITATION`): rephrase more neutrally, do not resend the same prompt.
- Gemini has no negative prompt. Describe what should be in the image ("an empty street" instead of "no cars"). One exception: for text, "No other text." works.
- An aspect-ratio instruction inside the prompt may be ignored; only `-a` (or an exact `-s`) is reliable. Counting (17 candles) and left/right are still weak spots on model 3.
- Interactions are stored by Google so that follow-ups work: 55 days on paid projects (1 day on the free tier), unless you pass `--no-store`. Do not send sensitive photos without `--no-store`; if they were sent already, remove them with `--delete IMAGE` (and the earlier interaction it names, if any).
- `--search` is billed separately from the image: 5,000 grounded prompts per month are free, then 14 USD per 1,000 search queries. Google requires the returned search suggestions to be displayed when you publish grounded output; the script saves them next to the image (batch jobs included). Search with real photos of people is not supported.
- Generate only through `generate.py`, so the price checks, limits and the ledger apply.
- Models and prices change. When they do, update `scripts/models.json` and the model table above from the [price list](https://aistudio.google.com/docs/pricing) and the [documentation](https://aistudio.google.com/docs/image-generation).
