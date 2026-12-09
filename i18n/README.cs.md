<p align="center">
  <img src="../assets/logo.png" width="132" alt="Logo nano-banana: lesklá žlutá banánová postavička, která mává, na tmavě grafitovém čtverci">
</p>

<h1 align="center">nano-banana</h1>

<p align="center">
  <em>Obrázky od tvého programovacího agenta, s útratou pod kontrolou.</em>
</p>

<p align="center">
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml"><img alt="Validate" src="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/releases"><img alt="Release" src="../assets/badges/release.svg"></a>
  <a href="../LICENSE"><img alt="Licence MIT" src="../assets/badges/license-mit.svg"></a>
  <a href="https://github.com/jakubcurik/nano-banana/stargazers"><img alt="Hvězdičky" src="../assets/badges/stars.svg"></a>
</p>

<p align="center">
  <img alt="Plugin pro Claude Code" src="../assets/badges/claude-code-plugin.svg">
  <a href="https://agentskills.io"><img alt="Formát Agent Skills" src="../assets/badges/agent-skills.svg"></a>
  <img alt="Python 3.11 nebo novější" src="../assets/badges/python.svg">
  <img alt="Gemini API" src="../assets/badges/gemini-api.svg">
</p>

<p align="center">
  <a href="#instalace">Instalace</a> &middot;
  <a href="#rychlý-start">Rychlý start</a> &middot;
  <a href="#galerie">Galerie</a> &middot;
  <a href="#jak-to-funguje">Jak to funguje</a> &middot;
  <a href="#pro-celý-projekt">Pro celý projekt</a> &middot;
  <a href="#modely-a-ceny">Modely a ceny</a> &middot;
  <a href="#časté-otázky">Časté otázky</a>
</p>

<p align="center">
  <sub><a href="../README.md">English</a> &middot;
  <a href="README.zh-CN.md">简体中文</a> &middot;
  <a href="README.es.md">Español</a> &middot;
  <a href="README.ja.md">日本語</a> &middot;
  <a href="README.pt-BR.md">Português (Brasil)</a> &middot;
  <a href="README.de.md">Deutsch</a> &middot;
  <a href="README.fr.md">Français</a> &middot;
  <a href="README.ko.md">한국어</a> &middot;
  Čeština</sub>
</p>

<p align="center">
  <img src="../assets/hero.jpg" width="880" alt="Lesklá 3D banánová postavička maluje slunečnou krajinu na malém stojanu, vedle dlouhý papírový účet a pár zlatých mincí. Nadpis zní nano-banana.">
</p>

nano-banana je skill pro agenty, díky kterému Claude Code a další programovací agenti vytvářejí a upravují obrázky pomocí modelů Google Nano Banana. Zároveň hlídá, kolik to stojí.

Když agenta požádáš o úvodní obrázek, dostaneš ho. Když ale řekneš "zkus ještě pár variant", obyčejné volání API může spustit tucet generování ve 4K, zatímco ty se pořád díváš na první výsledek. Každý obrázek se platí a v chatu se nikde nedozvíš, kolik.

Tenhle skill před každým voláním vypíše odhad ceny a po něm skutečnou cenu, včetně tokenů za přemýšlení a vstup, a průběžně sčítá útratu za den a za měsíc. Běh, jehož odhad přesáhne tvůj limit (0,50 USD, pokud nenastavíš jiný), se zastaví dřív, než se cokoli odešle. Stejně tak běh, se kterým by denní útrata přesáhla tvůj denní limit, pokud si ho nastavíš. Zkontroluje, jestli zvolený model tvé volby umí, takže špatná velikost nebo nepodporovaná úroveň přemýšlení selže na tvém počítači a ne až na API. Agentovi navíc dává krátký postup: zjistit, k čemu obrázek je, sehnat referenční fotky, když má předmět vypadat jako něco skutečného, napsat prompt anglicky a výsledek si prohlédnout, než ho označí za hotový.

Verze 2 přidává, co potřebuje projekt s víc než jedním obrázkem: brand kit, který drží všechny obrázky v jednom stylu, hotové assety, které si pamatují prompt, ze kterého vznikly, favicony a ikony aplikace jedním příkazem, očíslované kontaktní archy pro porovnání variant a HTML galerii všeho, co vzniklo.

Verze 2.1 dělá z Nano Banana 3 výchozí model a podporuje všechno, co přinesl: průhledné PNG, úpravy omezené maskou, zvětšení na 2K, 4K nebo 8K, rozložení obrázku do vrstev, vrstvené SVG s upravitelným textem, přesné rozměry v pixelech jako 1920x1080 a video jako vstup. Všechno z toho bylo před vydáním ověřeno naživo a skript u volání, která vracejí víc obrázků (rozložení do vrstev, zvětšení více vstupů), počítá cenu za každý vrácený obrázek.

<sub>Neoficiální projekt. Nijak nesouvisí s Googlem a Google ho nepodporuje. "Nano Banana" a "Gemini" jsou názvy Googlu pro jeho obrazové modely a API.</sub>

## Ukázka

<p align="center">
  <img src="../assets/terminal.png" width="880" alt="Výstup terminálu při jednom generování: model, odhad ceny 0,0336 USD, odpověď API za 17,9 sekundy, cesta k uloženému souboru, krátká odpověď modelu, ID interakce a skutečná cena 0,0426 USD rozepsaná na tokeny obrázku, přemýšlení, textu a vstupu.">
</p>

Je to skutečný běh. Samotný obrázek 1K na výchozím modelu má odhad 0,0336 USD. Skutečná cena po volání k tomu přičte přemýšlení, krátkou textovou odpověď modelu a prompt, tady celkem 0,0426 USD, a výstup ukazuje, že volání trvalo 18 sekund.

## Galerie

Kromě textů a snímku terminálu vzniklo pomocí tohoto skillu všechno, co v README vidíš. Všichni lidé, místa a věci na obrázcích jsou vygenerované AI. Prompty najdeš v [`assets/prompts`](../assets/prompts).

<p align="center">
  <img src="../assets/gallery/photo-gallery-wall.jpg" width="266" alt="Fotka z telefonu: jeden banán přilepený stříbrnou lepicí páskou na bílé zdi galerie vedle prázdné bílé cedulky, v rozmazaném pozadí ho vážně studují dva návštěvníci.">
  <img src="../assets/gallery/photo-shopping-cart.jpg" width="266" alt="Fotka z telefonu: banán připoutaný červeným bezpečnostním pásem v dětské sedačce nákupního vozíku v supermarketu.">
  <img src="../assets/gallery/photo-car-seat.jpg" width="266" alt="Fotka z telefonu ze sedadla řidiče: banán sedí vzpřímeně na sedadle spolujezdce a přes něj je připnutý bezpečnostní pás.">
  <br>
  <sub><b>Fotky jako ze snímku z telefonu.</b> Banán přilepený na zdi galerie, připoutaný v nákupním vozíku a připásaný v autě. Model 2.1, 2K, 3:4, asi 5 centů za obrázek.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/edit-before-night-flash.jpg" width="372" alt="Žena jde v noci kolem výlohy, osvětlená ostrým bleskem foťáku, drží napůl oloupaný banán a dívá se doleva.">
  <img src="../assets/gallery/edit-after-sunny-day.jpg" width="372" alt="Stejná fotka v jasném odpoledním slunci pod modrou oblohou: stejná žena, póza, banán i výloha.">
  <br>
  <sub><b>Úprava přes <code>--image</code>.</b> Z fotky s bleskem v noci je slunečné odpoledne. Kromě světla zůstalo všechno stejné. Model 2.1, 1K, asi 3 centy.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/graphic-infographic.jpg" width="760" alt="Infografika s nadpisem Anatomy of a banana: lesklý banán na tmavém pozadí se čtyřmi popisky, které ukazují na Stem, Peel, Fruit a Tip.">
  <br>
  <img src="../assets/gallery/graphic-poster.jpg" width="300" alt="Retro cestovní plakát s nápisy BANANA ISLAND a Visit the sunny side, s ostrovem ve tvaru banánu, palmami a plachetnicí při západu slunce.">
  <img src="../assets/gallery/graphic-vector.jpg" width="375" alt="Plochá vektorová ilustrace banánu složeného z geometrických tvarů ve žluté a jantarové barvě na jemně tyrkysovém pozadí.">
  <br>
  <sub><b>Grafika.</b> Infografika a textový plakát na modelu Pro (2K, asi 13 centů za kus) a plochá vektorová ilustrace na modelu 2.1 (2K, asi 5 centů).</sub>
</p>

<p align="center">
  <img src="../assets/gallery/mascot-hammock.jpg" width="372" alt="Lesklý 3D banánový maskot ve slunečních brýlích odpočívá v houpací síti mezi dvěma palmami na tropické pláži.">
  <img src="../assets/gallery/mascot-surf.jpg" width="372" alt="Lesklý 3D banánový maskot jede na malém surfu po tyrkysové vlně s rozpaženýma rukama pro rovnováhu.">
  <br>
  <sub><b>Stejný maskot v nových scénách</b> přes <code>--follow-up</code>. Model 2.1, 1K, asi 3 centy za obrázek.</sub>
</p>

## Instalace

Claude Code, z marketplace pluginů:

```
/plugin marketplace add jakubcurik/nano-banana
/plugin install nano-banana@nano-banana
```

Jakýkoli agent, který čte skilly ze `SKILL.md`, přes [`npx skills`](https://github.com/vercel-labs/skills):

```bash
npx skills add jakubcurik/nano-banana
```

Nebo zkopíruj složku `skills/nano-banana/` ručně do složky se skilly svého agenta, například `~/.claude/skills/` pro Claude Code nebo `~/.agents/skills/` pro Codex, Gemini CLI a Cursor.

Dál potřebuješ:

- [`uv`](https://docs.astral.sh/uv/), který si sám stáhne `google-genai` i Python 3.11+. Bez něj nainstaluj Python 3.11+ a `pip install "google-genai>=3.8,<4"`.
- API klíč z [Google AI Studia](https://aistudio.google.com/apikey) se zapnutým placením. Obrazové modely nemají bezplatný tarif.

Klíč předej skriptu přes proměnnou prostředí, nebo ho jednou ulož mimo jakýkoli repozitář:

```bash
export GEMINI_API_KEY="your-key"
# nebo
mkdir -p ~/.config/nano-banana && printf '%s' "your-key" > ~/.config/nano-banana/api-key
```

## Rychlý start

Řekni agentovi: "udělej úvodní obrázek pro web mé kavárny, 16:9", "odstraň z téhle fotky auto", "spoj tyhle dvě fotky". Skill se spustí sám. Zeptá se, k čemu obrázek je, napíše prompt, řekne ti cenu, když není zanedbatelná, spustí skript a zkontroluje výsledek.

Skript můžeš volat i sám:

```bash
S=skills/nano-banana/scripts/generate.py

uv run --script $S "A flat illustration of a red apple on a white table" --estimate
uv run --script $S "A flat illustration of a red apple on a white table" -a 16:9 -s 2K --format jpeg
uv run --script $S "Make the apple green. Keep everything else the same." --follow-up
uv run --script $S "Put this product on a marble table" -i product.jpg -m pro -s 2K
uv run --script $S "A banner with the text \"Open daily\"" --batch -n 4 --currency CZK
uv run --script $S --batch-result
uv run --script $S "Same scene at dusk. Keep everything else the same." --follow-up .cache/nano-banana/20261128-101500-a-flat-illustration-2.jpg
uv run --script $S "A logo for a bakery" -a 1:1 -n 4 --daily-limit 2
uv run --script $S "A flat banana icon, isolated on a transparent background" -a 1:1 --background transparent
uv run --script $S "A hero background with space for a headline on the left" -s 1920x1080
uv run --script $S "Replace the croissant with a blueberry muffin" -i photo.jpg --mask photo-mask.png
uv run --script $S --upscale -i photo.jpg -s 4K
uv run --script $S --layers -i poster.png
uv run --script $S "A poster for a coffee roastery called BEAN THERE" -a 3:4 --svg
uv run --script $S "A thumbnail for this video" --video https://www.youtube.com/watch?v=... -a 16:9

F=skills/nano-banana/scripts/finish.py
uv run --script $F .cache/nano-banana/*-a-logo-for-a-bakery-*.jpg --grid
uv run --script $F .cache/nano-banana/hero.jpg --size 1920x1080 --format webp -o public/hero.webp --lock
uv run --script $F .cache/nano-banana/hero.jpg --preset og
uv run --script $F .cache/nano-banana/logo.jpg --transparent --preset icons -o public/
uv run --script $F photo.jpg --mark 820,310,240,180
uv run --script $F photo.jpg --mask-area 420,530,560,350

uv run --script skills/nano-banana/scripts/gallery.py --open
```

Obrázky se ukládají do `.cache/nano-banana/`, každý vedle souboru `.txt` s promptem, volbami, ID interakce, délkou volání a cenou. Složka dostane vlastní `.gitignore`, takže nic z ní neskončí v gitu. Každý běh na konci vypíše, kolik jsi utratil dnes a tento měsíc.

Dávková úloha čeká nejvýš 8 minut (`--wait`), pak skript skončí a napíše, jak výsledek vyzvednout. `--batch-result` uloží obrázky, jakmile je úloha hotová; když ho spustíš znovu, soubory se nezdvojí.

<details>
<summary>Všechny volby</summary>

| Volba | Význam |
|---|---|
| `-m 3 / 2.1 / 2 / pro / lite` | model, výchozí `3` nebo ten z brand kitu |
| `-s 1K / 2K / 4K / 8K` | rozlišení, výchozí `1K` nebo to z brand kitu (8K jen u modelu `3`, 512 jen u modelu `2`); u modelu `3` i přesný rozměr jako `1920x1080` |
| `-a 16:9` | poměr stran: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9; u 3, 2.1 a 2 i 1:4, 4:1, 1:8, 8:1 |
| `-i foto.jpg` | vstupní obrázek k úpravě nebo jako vzor, lze opakovat, nejvýš 14 |
| `-t minimal / medium / high` | úroveň přemýšlení, podle modelu |
| `--background transparent / opaque / auto` | model 3: PNG se skutečným alfa kanálem, nebo vynucené pozadí |
| `--mask maska.png` | model 3: změní jen bílou oblast binární PNG masky v prvním obrázku z `-i` |
| `--upscale` | model 3: zvětší obrázky z `-i` nebo výsledek `--follow-up` na 2K, 4K nebo 8K a obrázek zachová |
| `--layers [N]` | model 3: rozloží jeden obrázek do 3-6 PNG vrstev, jako první doplněné pozadí |
| `--svg` | model 3: vrstvené SVG s upravitelným textem a k tomu náhled v PNG |
| `--video FILE or URL` | videosoubor nebo odkaz na YouTube jako vstup (modely 3, 2.1, 2, lite) |
| `--search` | vyhledávání přes Google včetně obrázků (ne u `lite`) |
| `--follow-up [IMAGE or ID]` | navázat na poslední výsledek, na vybraný obrázek (ID je v jeho `.txt`), nebo na zadanou interakci |
| `-n 4` | počet volání, každé se platí zvlášť |
| `-o složka` | výstupní složka |
| `--name hero` | začátek názvu souboru místo začátku promptu |
| `--format png / jpeg` | formát souboru; model 3 vrací oba, 2.1, 2 a lite jen JPEG, takže `png` u nich skript odmítne |
| `--prompt-file soubor` | načte prompt ze souboru |
| `--no-store` | požádá Google, aby interakci neukládal (na ni pak nejde navázat) |
| `--delete IMAGE or ID` | smaže uloženou interakci u Googlu |
| `--batch` | za poloviční cenu, výsledek může trvat až 24 h (modely 3, 2.1 a lite; běžné generování a úpravy) |
| `--wait 8` | kolik minut čekat na dávkovou úlohu, než skript skončí; `0` ji jen odešle |
| `--batch-result [JOB]` | vyzvedne dávkovou úlohu, výchozí je poslední odeslaná do výstupní složky |
| `--estimate` | vypíše odhad ceny a skončí |
| `--max-cost 0.50` | zastaví se před voláním, když odhad přesáhne tolik USD |
| `--daily-limit 2` | zastaví se před voláním, když dnešní útrata plus odhad přesáhne tolik USD (výchozí je vypnutý) |
| `--no-brand` | v tomto běhu ignoruje `.nano-banana.json` projektu |
| `--currency CZK` | ukáže ceny i v jiné měně (kurz z ČNB, uložený na 12 hodin) |

`--currency`, `--max-cost` a `--daily-limit` můžou přijít i z `NANO_BANANA_CURRENCY`, `NANO_BANANA_MAX_COST` a `NANO_BANANA_DAILY_LIMIT`, nebo ze souboru `~/.config/nano-banana/config.json` (`{"currency": "CZK", "max_cost": 1, "daily_limit": 3}`). Přednost má příkazová řádka, pak proměnné prostředí, pak soubor.

`--currency` bere kódy z denního kurzovního lístku ČNB: AUD, BRL, CAD, CHF, CNY, CZK, DKK, EUR, GBP, HKD, HUF, IDR, ILS, INR, ISK, JPY, KRW, MXN, MYR, NOK, NZD, PHP, PLN, RON, SEK, SGD, THB, TRY, USD, XDR, ZAR. Bez sítě skript použije naposledy uložený lístek, nebo ukáže jen USD.

`finish.py` umí `--size WxH` (vyplnění a ořez, `--keep` určí, která část zůstane), `--format webp / avif / jpeg / png`, `--quality`, `--transparent [COLOR]`, `--preset icons / og`, `--background` (výplň pro Apple touch icon a JPEG), `--grid` (víc vstupů; průhledné obrázky na šachovnici), `--mark X,Y,W,H`, `--mask-area X,Y,W,H` (maska pro `--mask`) a `--lock`.

`gallery.py [FOLDER] [-o page.html] [--open]` vytvoří HTML galerii, výchozí je `index.html` v `.cache/nano-banana`.

</details>

## Jak to funguje

Skill nutí agenta pracovat v pevném pořadí. Nejdřív ze zadání a z projektu zjistí, k čemu obrázek je, a zeptá se jen na to, co chybí. Když má ukazovat skutečný druh, produkt nebo místo, sežene dvě nebo tři referenční fotky a nechá si je od tebe potvrdit. Potom napíše prompt anglicky a odhadne cenu. Nad 0,50 USD nebo nad tvým denním limitem skript sám odmítne běžet a agent limit zvýší, až když souhlasíš; před víc než čtyřmi obrázky se také zeptá. Po vygenerování výsledek prohlédne (víc variant na jednom očíslovaném archu), drobnosti opraví navázáním, místo aby generoval znovu od začátku, a umí obrázek oříznout a převést pro stránku, na kterou patří.

Celý postup je v [`SKILL.md`](../skills/nano-banana/SKILL.md). Šablony promptů, šablony úprav a seznam častých chyb najdeš v [`references/prompting.md`](../skills/nano-banana/references/prompting.md).

## Pro celý projekt

Když web nebo aplikace potřebuje víc obrázků, skill je drží pohromadě. Podrobnosti najdeš v [`references/project-workflow.md`](../skills/nano-banana/references/project-workflow.md).

- **Brand kit.** Soubor `.nano-banana.json` v projektu obsahuje styl, paletu, pravidla konzistence, schválené referenční obrázky a výchozí model, velikost a poměr stran. Agent styl zapíše do každého promptu, skript převezme výchozí hodnoty. Kit nemůže měnit tvoje limity útraty, takže je nezvýší ani naklonovaný repozitář.
- **Lockfile assetů.** `finish.py --lock` zapíše každý hotový asset do `nano-banana.lock.json`: prompt, model a volby, kroky úprav, cenu zdrojového obrázku a kontrolní součet, a to jen s cestami relativními k projektu. Kdokoli v týmu tak vidí, jak obrázek vznikl, a po rebrandingu ho může vygenerovat znovu.
- **Zástupné obrázky.** Označ obrázky v kódu (`data-nano-banana="..."` nebo komentářem `@nano-banana: ...`) a agent je vypíše i s celkovou cenou, počká na jeden souhlas, vygeneruje je a upraví a doplní `src`, `width`, `height` a `alt`.
- **Ikony a obrázky pro sociální sítě.** `--preset icons` udělá z jednoho čtvercového obrázku favicon.ico, Apple touch icon a ikony pro PWA a vypíše řádky do HTML a manifestu; `--preset og` udělá obrázek pro sdílení 1200 x 630.
- **Galerie.** `gallery.py` udělá z výstupní složky jednu HTML stránku s hledáním, filtry, historií navazujících úprav a tlačítky pro kopírování. Nic nenačítá z internetu.
- **Útrata.** Každé placené volání se zapíše do evidence na tvém počítači, mimo všechny projekty. Z ní se počítají denní a měsíční součty i `--daily-limit`, započítávají se volání s vyhledáváním do bezplatných 5 000 měsíčně a dávková úloha se nikdy nezapočítá dvakrát.

## Modely a ceny

Stav k 9. prosinci 2026, USD za obrázek. Tokeny za přemýšlení a vstup se platí navíc, obvykle méně než cent za obrázek (víc u rozložení do vrstev a SVG, kde model přemýšlí déle).

| Model | Nejvhodnější na | 1K | 2K | 4K | 8K |
|---|---|---|---|---|---|
| `3` (`gemini-nano-banana-3`) | skoro všechno: přesné úpravy, průhlednost, masky, vrstvy, SVG, zvětšování | 0,034 | 0,050 | 0,113 | 0,340 |
| `2.1` (`gemini-nano-banana-2.1`) | předchozí výchozí model; změny stylu | 0,034 | 0,050 | 0,113 | n/a |
| `2` (`gemini-3.1-flash-image`) | 512 px; Google ho označil za zastaralý, konec zatím neoznámil | 0,067 | 0,101 | 0,151 | n/a |
| `pro` (`gemini-3-pro-image`) | nejtěžší zadání, text uvnitř fotografovaných scén | 0,134 | 0,134 | 0,240 | n/a |
| `lite` (`gemini-3.1-flash-lite-image`) | spousta jednoduchých obrázků, jen 1K, bez vyhledávání | 0,034 | n/a | n/a | n/a |

Při rozložení do vrstev se každá vrstva účtuje jako obrázek (5 vrstev v 1K vyšlo i s přemýšlením na 0,22 USD), `--svg` se účtuje jako dva obrázky (SVG a jeho náhled) a `--upscale` jako jeden obrázek na každý vstup, v rozlišení, na které ho zvětší.

Ceny a údaje o modelech jsou v [`models.json`](../skills/nano-banana/scripts/models.json). Z toho jediného souboru skript ceny čte, když Google změní [ceník](https://aistudio.google.com/docs/pricing); test selže, když tabulky tady a v `SKILL.md` přestanou souhlasit. `--search` se účtuje zvlášť: 5 000 dotazů s vyhledáváním měsíčně je zdarma, pak 14 USD za 1 000 vyhledávání.

## Dobré vědět

- Google ukládá interakce, aby šlo navazovat: na placených projektech 55 dní, na bezplatném tarifu 1 den. U citlivých fotek použij `--no-store`, nebo interakci dodatečně smaž přes `--delete`.
- Každý vygenerovaný obrázek nese neviditelný vodoznak SynthID a C2PA Content Credentials.
- Model si vymýšlí detaily. Když má obrázek odpovídat skutečnému druhu, produktu nebo budově, dej mu přes `-i` 2-3 referenční fotky. Postup skillu na tom trvá.
- Po chybě skript řekne, jestli je bezpečné to zkusit znovu. Odmítnutý požadavek (4xx, třeba špatná volba, chybějící klíč nebo vyčerpaná kvóta) se neúčtoval. Chyba serveru nebo vypršení času se zaúčtovat mohly, proto skript nikdy neopakuje sám od sebe.
- Při živém ověření na modelu 3 trval obrázek 1K, úprava nebo zvětšení na 2K 11-14 sekund, zvětšení na 8K 33, SVG 47 a rozložení do vrstev 70. Agent, kterému vyprší časový limit příkazu, přijde o obrázek, který už zaplatil, proto mu skill říká, ať nechá dost času nebo dlouhé úlohy pustí na pozadí; samotný skript čeká na jedno volání až 10 minut.
- Model 3 vrací skutečnou průhlednost přes `--background transparent`. Modely 2.1, 2 a lite to neumí: dodávají JPEG a když o průhlednost požádáš, namalují falešnou šachovnici. U nich si řekni o čisté pozadí a odstraň ho přes `finish.py --transparent`, který smaže jednu plochou barvu; měkké stíny a přechody zůstanou.
- SVG z `--svg` v testu načítalo písma z Google Fonts. Než soubor dáš na web, hostuj je u sebe.
- Pokud zveřejníš výstup vytvořený přes `--search`, Google vyžaduje zobrazit návrhy vyhledávání. Skript je ukládá vedle obrázku.
- Když chceš na modelu 3 upravit jednu věc na fotce, udělej masku přes `finish.py --mask-area` a předej ji přes `--mask`. V testu se z croissantu stal muffin a mimo masku se znatelně změnilo jen 1,45 % pixelů. U ostatních modelů `finish.py --mark` nakreslí rámeček, na který se model zaměří; na 2.1 model rámeček vždycky odstranil a úpravu udělal uvnitř něj, jednou ji ale provedl jen zčásti a jednou vůbec.

## Časté otázky

**Google má vlastní CLI `gemini-api`. K čemu je tohle?**
CLI provede volání a dělá to dobře. Tenhle skill přidává to, co se děje kolem volání. Můžeš chtít obojí.

| | Google `gemini-api` CLI a skilly | nano-banana |
|---|---|---|
| Odhad ceny předem, skutečná cena potom | ne | ano |
| Drahý běh se zastaví, dokud nezvýšíš limit | ne | ano (`--max-cost`) |
| Útrata za dnešek a tento měsíc, denní limit | ne | ano (`--daily-limit`) |
| Řekne, jestli neúspěšné volání mohlo být zaúčtované | ne | ano |
| Volby zkontrolované podle modelu | ne, odmítne je až API | ano |
| Navazující úpravy bez opisování ID | ručně | `--follow-up` |
| Prompt a volby uložené vedle každého obrázku | ne | ano |
| Výsledky dávky vyzvednutelné v dalším běhu | ne | `--batch-result` |
| Ořez, převod a průhledné pozadí pro web | ne | `finish.py` |
| Favicon a ikony aplikace, obrázek pro Open Graph | ne | `--preset icons / og` |
| Styl projektu a záznam hotových assetů | ne | brand kit, `--lock` |
| Průvodce prompty a šablony | ne | ano |

CLI je beta a rychle se mění, takže před volbou zkontroluj obojí.

**Funguje to i mimo Claude Code?**
Skill používá otevřený formát [Agent Skills](https://agentskills.io), takže ho mohou použít i další agenti, kteří načítají soubory `SKILL.md`. Já jsem ho vyzkoušel jen v Claude Code.

**Ceny se změnily. Co mám upravit?**
Soubor `skills/nano-banana/scripts/models.json` a tabulky v `SKILL.md`, tady a v překladech. Testy ti řeknou, když na některou zapomeneš.

**Proč se ptá na referenční fotky?**
Bez nich si model detaily skutečné věci domýšlí a výsledek vypadá věrohodně a přitom je špatně.

## Přispívání

Issues i pull requesty jsou vítané, hlavně když Google změní modely, ceny nebo API. Soubor `models.json`, tabulky v `SKILL.md` a README upravuj společně. Tento překlad vznikl s pomocí AI, opravy jsou vítané.

Offline testy nepotřebují API klíč ani připojení k síti (testy `finish.py` běží, když je nainstalovaný Pillow, jinak se přeskočí):

```bash
python -m unittest discover -s tests
```

## Licence

[MIT](../LICENSE)
