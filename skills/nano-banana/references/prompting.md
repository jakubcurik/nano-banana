# Prompting guide for Nano Banana

Based on Google's [image generation guide](https://aistudio.google.com/docs/image-generation) (checked 9 Dec 2026). Sections 5 and 6 come from community sources and from my own experiments on 26 Oct 2026; section 7 from Google's Nano Banana 3 documentation, early hands-on reports and live checks on 9 Dec 2026. Keep the templates in English: the models work best in English.

## Contents

1. Principles
2. Templates for new images
3. Templates for edits
4. Common mistakes
5. JSON prompts
6. Photorealism
7. Model 3: precise edits, transparency, masks, layers, SVG, upscaling, perception maps

## 1. Principles

- **Describe the scene in sentences, not keywords.** Gemini 3 image models "think" before they draw and understand a coherent description better than a list like `4k, trending, masterpiece`.
- **Be specific.** Not "fantasy armor" but "ornate elven plate armor, etched with silver leaf patterns, with a high collar and pauldrons shaped like falcon wings". More detail gives more control.
- **State the purpose.** "Create a logo for a high-end, minimalist skincare brand" beats "Create a logo". The model picks style, composition and level of detail from the purpose.
- **Cover the basics:** subject, composition, action, setting, style, light. For edits also what must stay the same.
- **Talk like a photographer.** Shot type and lens (`wide-angle shot`, `macro shot`, `85mm portrait lens`), angle (`low-angle perspective`, `top-down`), light (`golden hour`, `three-point softbox`, `overcast diffuse light`), depth of field (`shallow depth of field`).
- **Describe what is there instead of what is not.** Not "no cars" but "an empty, deserted street with no signs of traffic". Exception: for text, "No other text." works.
- **Give a complex scene in steps.** "First, create a background of... Then, in the foreground, add... Finally, place..."
- **Put text that must appear in the image in quotes** and describe the lettering in words (bold sans-serif, elegant serif, hand-lettered). Write longer text first, then paste it into the prompt.
- **Set aspect ratio and resolution with `-a` and `-s`,** not in the prompt.
- **Edits that must stay faithful** (only the light or the time of day changes): pass the original with `-i` and list what must not change, instead of using `--follow-up`. `--follow-up` redraws the scene and shifts pose and gaze.
- **Refine in steps** with `--follow-up`: "That's great, but make the lighting a bit warmer. Keep everything else the same."

## 2. Templates for new images

**Photorealistic scene**
```
A photorealistic [type of shot] of [subject] in [setting]. [Description of the light].
Shot from a [camera angle] with a [lens type]. [Mood].
```
Example: *A photorealistic wide-angle shot of a vibrant coral reef teeming with tropical fish. Crystal-clear turquoise water with sunbeams filtering down from the surface, illuminating a sea turtle gliding over the coral. Shot from a low perspective with a wide-angle lens.*

**Photorealistic portrait** (more in section 6)
```
A photorealistic [kind of photo, e.g. casual smartphone selfie / editorial headshot] of
[person: age, look, expression, pose] in [setting], [purpose, e.g. posted to an Instagram story].
[One concrete light source and its direction]. [Skin and hair texture, small imperfections].
Shot on [camera / lens], [framing], [focus and depth of field]. [Colors and amount of editing].
```
Example (shortened): *A casual, photorealistic smartphone selfie of a young woman in her early twenties, the kind of lightly edited photo someone would post to their Instagram story, taken at arm's length in her living room. Strong warm sunlight streams through a window to the left of the camera... Her skin looks real: visible pores, faint peach fuzz catching the sun, a natural pink flush on her cheeks... Shot on a modern phone's main camera at about 26mm equivalent, sharp focus on her face, the background softly out of focus but still recognizable, sunlit highlights just starting to clip.*

**Illustrations and stickers**
```
A [style] of [subject, with details] doing [activity]. The design features
[visual qualities, e.g. bold outlines, cel-shading, flat colors] and [color/background].
```

**Image with text** (poster, logo, infographic, menu)
```
Create a [image type] for [brand/concept] with the text "[text]" in a [font style].
The design should be [style], with a [color scheme]. No other text.
```
For a lot of text inside a photographed scene use Pro; for posters and infographics model 3 is usually enough (section 7).

**Product photo**
```
A high-resolution, studio-lit product photograph of [product] on [surface/background].
The lighting is a [setup, e.g. three-point softbox] to [purpose]. The camera angle is
[angle] to showcase [feature]. Ultra-realistic, with sharp focus on [key detail].
```

**Minimalist background for text** (website hero images, slides)
```
A minimalist composition featuring a single [subject] positioned in the
[bottom-right / top-left / ...] of the frame. The background is a vast, empty [color]
canvas, creating significant negative space for text. Soft, subtle lighting.
```

**Comic and storyboard** (best with 3, 2.1, 2 or Pro)
```
Make a [N] panel comic in a [style]. Put the character in a [type of scene].
```
Supply the character as an input image (`-i`) to keep it the same across panels.

**Series with the same character or style** (mascot scenes, an icon set, a 360° view)
```
Using the provided image of [character / the established style] as the reference,
create [new scene / next item]. Keep [face, proportions, colors, outline, rendering]
exactly the same. [What is new in this image].
```
Pass the best earlier image with `-i` every time. Google's guide advises including previously generated images in later prompts to keep a character consistent, and a reference image of the pose for complex poses. Limits: 3, 2.1 and 2 keep up to 4 characters and 10 objects faithful, Pro 5 characters, 6 objects and 3 style references; 14 images in total.

**Icon, logo or sticker with a transparent background** (model 3, `--background transparent`)
```
A [style] icon of [subject] with crisp silhouette edges, centered with generous margin,
isolated on a transparent background. [Zero outline / zero glow / zero drop shadow, if wanted.]
```
Describe only the subject. Do not mention a checkerboard (the model may paint one) or a white, black or solid background (it leaves fringes). For glass, smoke or a soft shadow, name the material and its alpha: "a crystal goblet, semi-transparent in the alpha channel".

**Icon or logo to cut out on other models** (for `finish.py --transparent`)
```
A [style] icon of [subject], centered with generous margin, on a plain, solid
[light grey / white] background with no shadow, no gradient and no texture.
```
Pick a background color the subject does not contain, and ask for no shadow: the cut-out removes one flat color and keeps shadows.

**With search** (`--search`) for current or factual information
```
Use search to find [information]. Create a [image type] showing [what] in [style].
```

## 3. Templates for edits

Pass the input image with `-i`. Without `-a` the aspect ratio stays that of the input.

**Adding or removing an element**
```
Using the provided image of [subject], please [add/remove/modify] [element]
to/from the scene. Ensure the change is [how it should integrate, e.g. matching
the original lighting and perspective].
```

**Changing only part of the image** (no mask, by description)
```
Using the provided image, change only the [specific element] to [new element].
Keep everything else in the image exactly the same, preserving the original style,
lighting, and composition.
```

**Changing a marked area** (one of several similar things, or an edit that must stay in one place)

Draw a box on a copy with `finish.py photo.jpg --mark X,Y,W,H` (left, top, width, height in pixels, with some margin) and pass the copy with `-i`:
```
Using the provided image, edit only the area inside the red box: [the edit]. Do not change
anything outside the red box. Remove the red box, so that no marks remain visible in the
final image.
```
Google does not document this for the API, but its Gemini app has the same idea as "Mark up", and the VPEBench benchmark (edits drawn on the image) scores Nano Banana 2 well on finding the marked place (3.08 of 4) and weaker on carrying out the edit (2.18 of 4). In a test on 2.1 (28 Nov 2026, three edits, one run each, box against a text-only description): the box never stayed in the result, and the edit stayed inside the box where the text-only edit spilled onto the next shelf; but once the model did only part of the edit, and once it did nothing except remove the box. Text alone failed the same edit too. Keep the box tight, check the result against the original, and rerun or describe the edit more concretely when nothing changed.

**Converting to another style**
```
Transform the provided photograph of [subject] into the artistic style of [style].
Preserve the original composition but render it with [stylistic elements].
```

**Combining several images** (`-i` several times)
```
Create a new image by combining the elements from the provided images. Take the
[element from image 1] and place it with/on the [element from image 2]. The final
image should be a [description of the final scene].
```

**Preserving details** (a face, a logo)
```
Using the provided images, place [element from image 2] onto [element from image 1].
Ensure that the features of [element from image 1] remain completely unchanged.
The added element should [how it integrates].
```
Describe the detail that must not change as precisely as you can.

## 4. Common mistakes

| Mistake | Better |
|---|---|
| `mug, kitchen, 4k, realistic` | A full sentence: what, where, which light, which shot. |
| "no people, no text" | Describe the empty scene; for text use "No other text." |
| Aspect ratio in the prompt ("make it 16:9") | The option `-a 16:9`. |
| Generating again for a small change | `--follow-up` and "keep everything else the same". |
| Long text straight into the image | Write the text first, then put it in quotes. |
| Prompt in a language other than English | English; give the user a short summary in their language. |
| `negative_prompt` or an `avoid` list in JSON | Gemini has no negative prompt, it is just text. Describe what is in the image (section 5). |
| "flawless skin", "perfect", "beautiful" | Pores, fine hair, freckles, uneven skin tone (section 6). |
| "cinematic / studio lighting" for a real-life photo | One concrete light source with a direction. |
| Concluding "format A is better" from one image | At least 3-4 images per variant (`-n`), otherwise you compare chance. |
| Same prompt again in 4K or portrait, expecting the same image | A new generation gives a different image. Follow up on the finished one (`--follow-up` with `-s` / `-a`). |
| "1200x630 pixels" or "transparent background" in the prompt | On model 3: `-s 1200x630` and `--background transparent`. On other models: the nearest aspect ratio on a flat background, then `finish.py --size 1200x630` / `--transparent`; asked for transparency, they paint a fake checkerboard into a JPEG. |
| Chaining many edits on a 4K image | Edit at 2K, put several changes in one prompt, upscale at the end with `--upscale`. Every edit redraws and re-upscales the whole frame, and grain builds up after 3-4 edits. |
| "Upscale this to 4K" as a prompt, or the same prompt again with `-s 4K` | `--upscale -s 4K`: it keeps the image. A new generation gives a new image. |
| A series where every image is prompted from text alone | Pass the best earlier image with `-i` as the reference for character or style. |

## 5. JSON prompts

"JSON prompting" means splitting the image description into fields (`subject`, `lighting`, `camera`, `negative_prompt`...). For Nano Banana it has no proven advantage:

- **The model does not parse JSON.** Gemini has no structured-prompt mode. It reads braces, quotes and field names as plain text. Google's guides never mention JSON and recommend a flowing description.
- **Tests showed nothing.** [Chase Jarvis](https://chasejarvis.com/blog/does-json-prompting-actually-work-tested-with-nano-banana/) sent the same brief as JSON and as text to Nano Banana Pro and got practically the same images. The opposite result from [Fanch AI](https://fanchai.app/posts/json-vs-natural-language-prompts-nano-banana-2) rests on one image, and its JSON contained style words the text lacked. There is no proper study.
- **Other models:** FLUX.2 [officially supports](https://docs.eu.bfl.ai/guides/usecases_t2i_json_prompting) JSON, but even its documentation says it understands both formats equally well.
- **`negative_prompt` switches nothing off.** Gemini has no negative prompt field. In JSON it is just more text that the model reads as part of the description.
- **Contradictions between fields are easy to miss,** for example `"aspect_ratio": "16:9 horizontal"` and a few lines below `"orientation": "vertical"`. In flowing text they would jump out.

**Where JSON helps:** in working with prompts, not for the model ([analysis](https://www.human-ai-human.org/posts/json-prompting-images-video/)). It is handy as a template for a series where you change one field and keep the rest, for automation, and for comparing versions.

**How to handle a finished JSON prompt:**

1. If the user wants it sent "as is", send it unchanged. Before that, check for contradictions between fields and pass aspect ratio and resolution as `-a` and `-s`. Warn that `negative_prompt` and `avoid` lists are read only as text.
2. Otherwise convert it into flowing text in the order purpose, person and pose, appearance, clothing, light, setting, shot and camera. Rewrite prohibitions as a description of what is in the image (`no jewelry` becomes `her ears and neck are bare`). Resolve contradictions, and when you cannot tell which one applies, ask.
3. Keep the JSON as the source for further variants and send the converted text to the model.

## 6. Photorealism

Community practice ([artsmart](https://artsmart.ai/blog/ai-image-prompts-photorealistic/), [aivideobootcamp](https://aivideobootcamp.com/blog/photorealistic-ai-prompts-guide-2026/), [wearview](https://www.wearview.co/blog/fix-ai-skin-texture)), not measured results. Google itself advises only in general terms: describe light and shot like a photographer.

- **Say what kind of photo it is:** "casual smartphone selfie posted to an Instagram story", "editorial headshot on an 85mm lens". The kind of photo sets perspective, sharpness and level of editing.
- **Lens by type:** 85 mm for portraits and headshots, 24-35 mm or "smartphone" for spontaneous lifestyle photos. A phone perspective looks more believable.
- **One concrete light source with a direction:** "warm sunlight through a window to the left of the camera", "overcast daylight from a north-facing window". Generic "cinematic lighting" or "studio lighting" leads to the smooth look typical of AI.
- **Skin texture:** pores, faint peach fuzz, a few freckles, uneven skin tone, slight facial asymmetry. Leave out "flawless", "perfect" and "beautiful": one such word overrides all the texture descriptions.
- **Deliberate imperfections:** blown highlights in the sun, noise in the shadows, an imperfect crop, creased fabric, a lived-in setting with everyday objects. These separate a photo from a render.
- **Colors and editing:** "natural, slightly muted colors, light editing". Leave out "vibrant", "dramatic color grading", "hyperrealistic" and "8k, masterpiece".
- **Resolution:** for facial detail use 2K or 4K; at 1K the pores have nowhere to render.
- **A specific person or thing** only with a reference photo through `-i` (step 2 in SKILL.md).

**My own experiments** (26 Oct 2026, Nano Banana 2.1, one image per variant, so only indicative):

- The composition instruction ("top of head just below the upper edge") was ignored by the model in JSON and in text alike, and a fifth of the ceiling stayed above the head. Fix it with a follow-up or by cropping.
- The direction of light can flip (asked for from the left, came from the right). Check it and correct it with a follow-up.
- Text written as a description of a real-life photo gave the most spontaneous result. JSON kept small details more precisely (straight hair, expression).
- The same prompt sent again in 4K or portrait gave a different person every time. A follow-up (`--follow-up -a 16:9`) kept face, hair, clothes, room and light and only painted in the surroundings.

## 7. Model 3: precise edits, transparency, masks, layers, SVG, upscaling, perception maps

From Google's [image generation guide](https://aistudio.google.com/docs/image-generation) and [developer's guide](https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3), early hands-on reports (8-9 Dec 2026, mostly one image per test), and live checks with this skill on 9 Dec 2026.

**Edit grammar.** Model 3 changes far fewer pixels outside the target than earlier models (independent tests measured 0.1-2.7% against 11-35%). It works best when the prompt starts with a verb, names the exact target and closes the rest:
```
[Verb: replace / remove / recolor / move] the [exact target, with its position if there are several]
[to / with the change]. Keep everything else exactly the same.
```
Put several changes into one prompt rather than chaining edits: every edit redraws the frame, and testers saw grain after 3-4 chained edits at 4K. Edit at 2K and upscale at the end.

**Text and color.** Quote the exact text and add "No other text anywhere." Give colors as hex codes and fonts by name per element ("the headline in Futura Bold, #1E6B4F"). Hex codes land well in flat graphics; in a lit photo scene the model keeps the shading, so the color comes out darker than the code. Use 2K for dense text; small text blurs at 1K. Latin headlines are reliable; text inside a photographed scene (signs, labels) is still better on Pro. Czech diacritics were not tested.

**References.** Say what each input is for: "Image 1 is the person, image 2 is the jacket, image 3 is the background." Up to 10 object and 4 character references.

**Thinking level.** `minimal` for fast, simple images and edits; the default `medium` for most; `high` for dense layouts, crowded segmentation and layer splits (the script sets `high` for `--layers` unless `-t` says otherwise).

**Hard mask** (`--mask`, made with `finish.py --mask-area`):
```
[What to put or change inside the masked area], matching the [light, perspective and
shadow direction] of the scene.
```
White is edited, black kept. The model may blend a few pixels along the edge for light and shadow, so include in the white area everything that should change, the shadow too. One mask and one base image per call; more `-i` images are references.

**Soft marks** (no mask): draw arrows, circles or notes on a copy of the image (or a box with `finish.py --mark`) and refer to them in the prompt: "Remove the object circled in red, and remove the red marks." Edits blend more naturally than with a hard mask but may spill over.

**Cutout** (`-i scene.jpg --background transparent`):
```
Segment and extract only the [object] onto a transparent background. [Keep the object at its
original canvas position and scale / Center it as a standalone cutout]. Keep its lighting and
edge detail; remove [the table, the shadow] and everything else.
```
In a live check (9 Dec 2026) a mug came out as a clean centered RGBA cutout in 11 s. Cutouts are redrawn, not copied pixel by pixel: testers saw slightly different details and a smaller size than the input. For a product shop, compare with the original.

**Layers** (`--layers`): the default prompt asks for a background plus foreground layers. For a designed layout, name the groups yourself, which gives cleaner boundaries:
```
Decompose this image into 4 separate full-canvas registered layers, keeping every element at
its exact original pixel coordinates and scale (do not re-center, enlarge, or crop any layer):
(1) the clean, fully inpainted background with all foreground subjects and text removed,
(2) [subject] isolated on a transparent background, (3) [object] ..., (4) the title lettering ...
```
The layers are raster PNGs, not vectors; for editable text ask for the text to be left out of the layers and set it in HTML, or use `--svg`.

**Layered SVG** (`--svg`): describe a poster, cover or banner with its exact text and palette, as for any image with text. The result has live `<text>`, named groups and embedded raster layers. Check where its fonts come from before putting it on a website.

**Upscale** (`--upscale`): no prompt; the model writes its own detail prompt (or reuses the one from the follow-up). 8K needs a 2K input. Upscaling a small input bills at the tier it actually reaches (a 512 px image asked for 4K becomes 2048 px and bills as 2K).

**Perception maps** (`--format png`, one `-i` image):
```
Generate a monocular metric depth map of this image as a [grayscale / turbo colormap] image,
[near = bright], pixel-aligned with the input.
```
Similar prompts give camera-space surface normals or an instance segmentation in flat colors. Use `high` thinking for crowded scenes. Keep the output PNG: JPEG compression changes the values.

**Video input** (`--video`): say what to take from the video ("the key visual", "every search query shown") and what to make of it ("a bold YouTube thumbnail with the title 'NEW IMAGE MODEL'"). In a check the model also added small captions it saw in the video; "No other text." was not enough.

**What testers still see go wrong:** real brand logos and extra people the prompt did not ask for (invent a brand name for mockups), counting (18 candles instead of 17), left and right swapped, over-smooth "waxy" skin in some portraits (disputed; describe one concrete light source and skin texture as in section 6), weaker style transfer than 2.1, and a soft 8K upscale at 100% zoom.
