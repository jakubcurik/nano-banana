<p align="center">
  <img src="../assets/logo.png" width="132" alt="nano-banana-Logo: eine glänzende gelbe Bananenfigur, die auf einem dunklen graphitgrauen Quadrat winkt">
</p>

<h1 align="center">nano-banana</h1>

<p align="center">
  <em>Bilder von deinem Coding-Agenten, mit Kontrolle über die Kosten.</em>
</p>

<p align="center">
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml"><img alt="Validierung" src="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/releases"><img alt="Release" src="../assets/badges/release.svg"></a>
  <a href="../LICENSE"><img alt="Lizenz: MIT" src="../assets/badges/license-mit.svg"></a>
  <a href="https://github.com/jakubcurik/nano-banana/stargazers"><img alt="Sterne" src="../assets/badges/stars.svg"></a>
</p>

<p align="center">
  <img alt="Plugin für Claude Code" src="../assets/badges/claude-code-plugin.svg">
  <a href="https://agentskills.io"><img alt="Agent-Skills-Format" src="../assets/badges/agent-skills.svg"></a>
  <img alt="Python 3.11 oder neuer" src="../assets/badges/python.svg">
  <img alt="Gemini API" src="../assets/badges/gemini-api.svg">
</p>

<p align="center">
  <a href="#install">Installation</a> &middot;
  <a href="#quick-start">Schnellstart</a> &middot;
  <a href="#gallery">Galerie</a> &middot;
  <a href="#how-it-works">So funktioniert es</a> &middot;
  <a href="#for-a-whole-project">Für ein ganzes Projekt</a> &middot;
  <a href="#models-and-prices">Modelle und Preise</a> &middot;
  <a href="#faq">FAQ</a>
</p>

<p align="center">
  <sub><a href="../README.md">English</a> &middot;
  <a href="README.zh-CN.md">简体中文</a> &middot;
  <a href="README.es.md">Español</a> &middot;
  <a href="README.ja.md">日本語</a> &middot;
  <a href="README.pt-BR.md">Português (Brasil)</a> &middot;
  Deutsch &middot;
  <a href="README.fr.md">Français</a> &middot;
  <a href="README.ko.md">한국어</a> &middot;
  <a href="README.cs.md">Čeština</a></sub>
</p>

<p align="center">
  <img src="../assets/hero.jpg" width="880" alt="Eine glänzende 3D-Bananenfigur malt auf einer kleinen Staffelei eine sonnige Landschaft, daneben ein langer Papierbeleg und ein paar Goldmünzen. Der Titel lautet nano-banana.">
</p>

nano-banana ist ein Agent Skill, mit dem Claude Code und andere Coding-Agenten Bilder mit Googles Modellen Nano Banana erstellen und bearbeiten. Er behält außerdem im Blick, was das kostet.

Wenn du einen Agenten um ein Hero-Bild bittest, bekommst du eins. Sagst du aber „probier noch ein paar Varianten“, kann ein einfacher API-Aufruf ein Dutzend 4K-Generierungen starten, während du noch das erste Ergebnis ansiehst. Jedes Bild wird berechnet, und im Chat steht nirgends, wie viel.

Dieser Skill gibt vor jedem Aufruf den geschätzten Preis aus und danach die tatsächlichen Kosten, Thinking- und Eingabe-Tokens eingeschlossen, und führt eine laufende Summe für den Tag und den Monat. Ein Lauf, dessen Schätzung über deinem Limit liegt (0,50 USD, wenn du kein anderes setzt), stoppt, bevor etwas gesendet wird, ebenso ein Lauf, der den Tag über dein Tageslimit bringen würde, falls du eines gesetzt hast. Er prüft deine Optionen gegen das, was das gewählte Modell unterstützt, sodass eine falsche Größe oder eine nicht unterstützte Thinking-Stufe auf deinem Rechner scheitert und nicht erst bei der API. Dazu gibt er dem Agenten eine kurze Routine: herausfinden, wofür das Bild gedacht ist, Referenzfotos besorgen, wenn das Motiv wie etwas Reales aussehen muss, den Prompt auf Englisch schreiben und sich das Ergebnis ansehen, bevor er es für fertig erklärt.

Version 2 bringt mit, was ein Projekt mit mehr als einem Bild braucht: ein Brand-Kit, das alle Bilder in einem Stil hält, fertige Assets, die sich an ihren Prompt erinnern, Favicons und App-Icons mit einem einzigen Befehl, nummerierte Kontaktbögen zum Vergleichen von Varianten und eine HTML-Galerie mit allem, was generiert wurde.

Version 2.1 macht Nano Banana 3 zum Standard und unterstützt alles, was es mitbringt: transparente PNGs, auf eine Maske begrenzte Bearbeitungen, Hochskalieren auf 2K, 4K oder 8K, das Zerlegen eines Bildes in Ebenen, mehrschichtiges SVG mit bearbeitbarem Text, exakte Pixelgrößen wie 1920x1080 und ein Video als Eingabe. Jede dieser Funktionen wurde vor dem Release live geprüft, und Aufrufe, die mehrere Bilder zurückgeben (eine Zerlegung in Ebenen, das Hochskalieren mehrerer Eingaben), berechnet das Skript nach jedem zurückgegebenen Bild.

<sub>Inoffiziell. Nicht mit Google verbunden und nicht von Google unterstützt. „Nano Banana“ und „Gemini“ sind Googles Namen für seine Bildmodelle und die API.</sub>

## So sieht es aus

<p align="center">
  <img src="../assets/terminal.png" width="880" alt="Terminal-Ausgabe einer Generierung: das Modell, geschätzte Kosten von 0,0336 USD, die Antwort der API nach 17,9 Sekunden, der Pfad der gespeicherten Datei, die kurze Antwort des Modells, die Interaktions-ID und tatsächliche Kosten von 0,0426 USD, aufgeteilt in Bild-, Thinking-, Text- und Eingabe-Tokens.">
</p>

Das ist ein echter Lauf. Das Bild selbst ist bei 1K mit dem Standardmodell auf 0,0336 USD geschätzt. Die tatsächlichen Kosten nach dem Aufruf rechnen Thinking, die kurze Textantwort des Modells und den Prompt dazu, hier 0,0426 USD, und die Ausgabe zeigt, dass der Aufruf 18 Sekunden gedauert hat.

<a id="gallery"></a>

## Galerie

Bis auf den Text und den Terminal-Screenshot ist jedes Bild in diesem README mit dem Skill entstanden. Alle Personen, Orte und Gegenstände darauf sind KI-generiert. Die Prompts findest du unter [`assets/prompts`](../assets/prompts).

<p align="center">
  <img src="../assets/gallery/photo-gallery-wall.jpg" width="266" alt="Handyfoto einer einzelnen Banane, die mit silbernem Klebeband an eine weiße Galeriewand geklebt ist, daneben ein leeres weißes Schild. Im unscharfen Hintergrund betrachten zwei Besucher sie ernst.">
  <img src="../assets/gallery/photo-shopping-cart.jpg" width="266" alt="Handyfoto einer Banane, die mit einem roten Gurt im Kindersitz eines Supermarkt-Einkaufswagens angeschnallt ist.">
  <img src="../assets/gallery/photo-car-seat.jpg" width="266" alt="Handyfoto vom Fahrersitz aus: Eine Banane sitzt aufrecht auf dem Beifahrersitz, der Sicherheitsgurt ist über sie gelegt.">
  <br>
  <sub><b>Fotos im Handy-Look.</b> Eine Banane, die an eine Galeriewand geklebt, in einen Einkaufswagen geschnallt und im Auto angegurtet ist. Model 2.1, 2K, 3:4, etwa 5 Cent pro Bild.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/edit-before-night-flash.jpg" width="372" alt="Eine Frau geht nachts an einem Schaufenster vorbei, angestrahlt vom harten Kamerablitz. Sie hält eine halb geschälte Banane und schaut nach links.">
  <img src="../assets/gallery/edit-after-sunny-day.jpg" width="372" alt="Dasselbe Foto bei hellem Nachmittagssonnenlicht unter blauem Himmel: dieselbe Frau, dieselbe Pose, dieselbe Banane und dasselbe Schaufenster.">
  <br>
  <sub><b>Bearbeiten mit <code>--image</code>.</b> Aus einem nächtlichen Blitzfoto wurde ein sonniger Nachmittag. Bis auf das Licht blieb alles gleich. Model 2.1, 1K, etwa 3 Cent.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/graphic-infographic.jpg" width="760" alt="Eine Infografik mit dem Titel Anatomy of a banana: eine glänzende Banane auf dunklem Hintergrund mit vier Beschriftungen, die auf Stem, Peel, Fruit und Tip zeigen.">
  <br>
  <img src="../assets/gallery/graphic-poster.jpg" width="300" alt="Ein Retro-Reiseposter mit den Schriftzügen BANANA ISLAND und Visit the sunny side, mit einer bananenförmigen Insel, Palmen und einem Segelboot bei Sonnenuntergang.">
  <img src="../assets/gallery/graphic-vector.jpg" width="375" alt="Eine flache Vektorillustration einer Banane aus geometrischen Formen in Gelb und Bernstein auf weichem petrolfarbenem Hintergrund.">
  <br>
  <sub><b>Grafiken.</b> Eine Infografik und ein Textposter mit Model Pro (2K, etwa 13 Cent pro Stück) sowie eine flache Vektorillustration mit Model 2.1 (2K, etwa 5 Cent).</sub>
</p>

<p align="center">
  <img src="../assets/gallery/mascot-hammock.jpg" width="372" alt="Das glänzende 3D-Bananenmaskottchen mit Sonnenbrille entspannt in einer Hängematte zwischen zwei Palmen an einem tropischen Strand.">
  <img src="../assets/gallery/mascot-surf.jpg" width="372" alt="Das glänzende 3D-Bananenmaskottchen fährt auf einem kleinen Surfbrett über eine türkisfarbene Welle und hält die Arme zum Balancieren ausgestreckt.">
  <br>
  <sub><b>Dasselbe Maskottchen in neuen Szenen</b> mit <code>--follow-up</code>. Model 2.1, 1K, etwa 3 Cent pro Bild.</sub>
</p>

<a id="install"></a>

## Installation

Claude Code, über den Plugin-Marketplace:

```
/plugin marketplace add jakubcurik/nano-banana
/plugin install nano-banana@nano-banana
```

Jeder Agent, der `SKILL.md`-Skills liest, über [`npx skills`](https://github.com/vercel-labs/skills):

```bash
npx skills add jakubcurik/nano-banana
```

Oder kopiere `skills/nano-banana/` von Hand in den Skills-Ordner deines Agenten, zum Beispiel `~/.claude/skills/` für Claude Code oder `~/.agents/skills/` für Codex, Gemini CLI und Cursor.

Außerdem brauchst du:

- [`uv`](https://docs.astral.sh/uv/), das `google-genai` und Python 3.11+ selbst holt. Ohne uv installierst du Python 3.11+ und `pip install "google-genai>=3.8,<4"`.
- Einen Gemini-API-Key aus [Google AI Studio](https://aistudio.google.com/apikey) mit aktivierter Abrechnung. Die Bildmodelle haben keinen kostenlosen Tarif.

Gib dem Skript den Key über die Umgebung, oder speichere ihn einmal außerhalb jedes Repositorys:

```bash
export GEMINI_API_KEY="your-key"
# or
mkdir -p ~/.config/nano-banana && printf '%s' "your-key" > ~/.config/nano-banana/api-key
```

<a id="quick-start"></a>

## Schnellstart

Sag deinem Agenten: „Mach ein Hero-Bild für die Website meines Cafés, 16:9“, „Entferne das Auto aus diesem Foto“, „Kombiniere diese beiden Fotos“. Der Skill springt von selbst an. Er fragt, wofür das Bild gedacht ist, schreibt den Prompt, nennt dir den Preis, wenn er nicht trivial ist, führt das Skript aus und prüft das Ergebnis.

Du kannst das Skript auch selbst aufrufen:

```bash
S=skills/nano-banana/scripts/generate.py

uv run --script $S "A flat illustration of a red apple on a white table" --estimate
uv run --script $S "A flat illustration of a red apple on a white table" -a 16:9 -s 2K --format jpeg
uv run --script $S "Make the apple green. Keep everything else the same." --follow-up
uv run --script $S "Put this product on a marble table" -i product.jpg -m pro -s 2K
uv run --script $S "A banner with the text \"Open daily\"" --batch -n 4 --currency EUR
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

Die Bilder landen in `.cache/nano-banana/`, jedes neben einer `.txt`-Datei mit dem Prompt, den Optionen, der Interaktions-ID, der Dauer des Aufrufs und seinen Kosten. Der Ordner bekommt eine eigene `.gitignore`, damit nichts daraus in Git landet. Jeder Lauf endet mit dem, was du heute und in diesem Monat ausgegeben hast.

Ein Batch-Job wartet höchstens 8 Minuten (`--wait`), dann beendet sich das Skript und sagt dir, wie du das Ergebnis abholst. `--batch-result` speichert die Bilder, sobald der Job fertig ist; ein zweiter Aufruf legt sie nicht doppelt an.

<details>
<summary>Alle Optionen</summary>

| Option | Bedeutung |
|---|---|
| `-m 3 / 2.1 / 2 / pro / lite` | Modell, Standard `3` oder das des Brand-Kits |
| `-s 1K / 2K / 4K / 8K` | Auflösung, Standard `1K` oder die des Brand-Kits (8K nur beim Modell `3`, 512 nur beim Modell `2`); beim Modell `3` auch eine exakte Größe wie `1920x1080` |
| `-a 16:9` | Seitenverhältnis: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9; bei 3, 2.1 und 2 auch 1:4, 4:1, 1:8, 8:1 |
| `-i photo.jpg` | Eingabebild zum Bearbeiten oder als Referenz, wiederholbar, maximal 14 |
| `-t minimal / medium / high` | Thinking-Stufe, hängt vom Modell ab |
| `--background transparent / opaque / auto` | Modell 3: ein PNG mit echtem Alphakanal oder ein erzwungener Hintergrund |
| `--mask mask.png` | Modell 3: nur den weißen Bereich einer binären PNG-Maske im ersten `-i`-Bild ändern |
| `--upscale` | Modell 3: die `-i`-Bilder oder das `--follow-up`-Ergebnis auf 2K, 4K oder 8K hochskalieren, das Bild bleibt erhalten |
| `--layers [N]` | Modell 3: ein Bild in 3-6 PNG-Ebenen zerlegen, zuerst der aufgefüllte Hintergrund |
| `--svg` | Modell 3: ein mehrschichtiges SVG mit bearbeitbarem Text, dazu eine PNG-Vorschau |
| `--video FILE or URL` | eine Videodatei oder ein YouTube-Link als Eingabe (Modelle 3, 2.1, 2, lite) |
| `--search` | Google-Search-Grounding, auch mit Bildersuche (nicht bei `lite`) |
| `--follow-up [IMAGE or ID]` | an das letzte Ergebnis, an ein ausgewähltes Bild (die ID steht in seiner `.txt`) oder an eine angegebene Interaktion anknüpfen |
| `-n 4` | Anzahl der Aufrufe, jeder wird einzeln berechnet |
| `-o Ordner` | Ausgabeordner |
| `--name hero` | Anfang des Dateinamens statt des Prompt-Anfangs |
| `--format png / jpeg` | Dateiformat; Modell 3 liefert beides, 2.1, 2 und lite nur JPEG, deshalb wird `png` dort abgelehnt |
| `--prompt-file Datei` | liest den Prompt aus einer Datei |
| `--no-store` | Google bitten, die Interaktion nicht zu speichern (daran lässt sich dann nicht anknüpfen) |
| `--delete IMAGE or ID` | eine gespeicherte Interaktion bei Google löschen |
| `--batch` | halber Preis, dauert bis zu 24 h (Modelle 3, 2.1 und lite; einfache Generierung und Bearbeitungen) |
| `--wait 8` | so viele Minuten auf einen Batch-Job warten, bevor das Skript endet; `0` schickt ihn nur ab |
| `--batch-result [JOB]` | einen Batch-Job abholen, standardmäßig den zuletzt in den Ausgabeordner abgeschickten |
| `--estimate` | gibt die Preisschätzung aus und stoppt |
| `--max-cost 0.50` | vor dem Aufruf stoppen, wenn die Schätzung über so vielen USD liegt |
| `--daily-limit 2` | vor dem Aufruf stoppen, wenn die heutigen Ausgaben plus die Schätzung über so vielen USD liegen (standardmäßig aus) |
| `--no-brand` | die `.nano-banana.json` des Projekts für diesen Lauf ignorieren |
| `--currency CZK` | zeigt Preise zusätzlich in dieser Währung (Kurs der Tschechischen Nationalbank, 12 Stunden zwischengespeichert) |

`--currency`, `--max-cost` und `--daily-limit` können auch aus `NANO_BANANA_CURRENCY`, `NANO_BANANA_MAX_COST` und `NANO_BANANA_DAILY_LIMIT` kommen oder aus `~/.config/nano-banana/config.json` (`{"currency": "EUR", "max_cost": 1, "daily_limit": 3}`). Die Kommandozeile gewinnt, dann die Umgebung, dann die Datei.

`--currency` akzeptiert die Codes aus der Tagestabelle der Tschechischen Nationalbank: AUD, BRL, CAD, CHF, CNY, CZK, DKK, EUR, GBP, HKD, HUF, IDR, ILS, INR, ISK, JPY, KRW, MXN, MYR, NOK, NZD, PHP, PLN, RON, SEK, SGD, THB, TRY, USD, XDR, ZAR. Ohne Netzwerk nimmt das Skript die zuletzt zwischengespeicherte Tabelle oder zeigt nur USD.

`finish.py` kennt `--size WxH` (füllend skalieren und zuschneiden, `--keep` wählt den Teil, der bleibt), `--format webp / avif / jpeg / png`, `--quality`, `--transparent [COLOR]`, `--preset icons / og`, `--background` (Füllfarbe für das Apple Touch Icon und JPEG), `--grid` (mehrere Eingaben; transparente Bilder auf Schachbrettmuster), `--mark X,Y,W,H`, `--mask-area X,Y,W,H` (eine Maske für `--mask`) und `--lock`.

`gallery.py [FOLDER] [-o page.html] [--open]` schreibt die HTML-Galerie, standardmäßig `index.html` in `.cache/nano-banana`.

</details>

<a id="how-it-works"></a>

## So funktioniert es

Der Skill lässt den Agenten in einer festen Reihenfolge arbeiten. Zuerst ermittelt er aus deiner Anfrage und deinem Projekt, wofür das Bild gedacht ist, und fragt nur nach, was fehlt. Soll es eine echte Art, ein Produkt oder einen Ort zeigen, besorgt er zwei oder drei Referenzfotos und lässt sie dich bestätigen. Danach schreibt er den Prompt auf Englisch und schätzt den Preis. Über 0,50 USD oder über deinem Tageslimit verweigert das Skript selbst den Lauf, und der Agent hebt das Limit erst an, wenn du zustimmst; vor mehr als vier Bildern fragt er ebenfalls. Nach der Generierung sieht er sich das Ergebnis an (mehrere Varianten auf einem nummerierten Bogen), korrigiert Kleinigkeiten per Follow-up, statt von vorn anzufangen, und kann das Bild für die Seite zuschneiden und umwandeln, auf die es gehört.

Der vollständige Ablauf steht in [`SKILL.md`](../skills/nano-banana/SKILL.md). Prompt-Vorlagen, Bearbeitungsvorlagen und eine Liste häufiger Fehler findest du in [`references/prompting.md`](../skills/nano-banana/references/prompting.md).

<a id="for-a-whole-project"></a>

## Für ein ganzes Projekt

Braucht eine Website oder App mehr als ein Bild, hält der Skill sie zusammen. Die Details stehen in [`references/project-workflow.md`](../skills/nano-banana/references/project-workflow.md).

- **Brand-Kit.** Eine `.nano-banana.json` im Projekt enthält den Stil, die Palette, Konsistenzregeln, freigegebene Referenzbilder sowie Standardmodell, -größe und -seitenverhältnis. Der Agent schreibt den Stil in jeden Prompt, das Skript übernimmt die Standardwerte. Ein Kit kann deine Ausgabenlimits nicht ändern, ein geklontes Repository kann sie also nicht anheben.
- **Asset-Lockfile.** `finish.py --lock` hält jedes fertige Asset in `nano-banana.lock.json` fest: den Prompt, das Modell und die Optionen, die Nachbearbeitungsschritte, die Kosten des Ausgangsbilds und eine Prüfsumme, nur mit projektrelativen Pfaden. So sieht jeder im Team, wie ein Bild entstanden ist, und kann es nach einem Rebranding neu generieren.
- **Platzhalter.** Markiere Bilder im Code (`data-nano-banana="..."` oder ein Kommentar `@nano-banana: ...`). Der Agent listet sie mit einem Gesamtpreis auf, wartet auf ein einziges Okay, generiert und bearbeitet sie und füllt `src`, `width`, `height` und `alt` aus.
- **Icons und Social-Bilder.** `--preset icons` erzeugt aus einem quadratischen Bild favicon.ico, das Apple Touch Icon und die PWA-Icons und gibt die Zeilen für HTML und Manifest aus; `--preset og` erzeugt das Teilen-Bild mit 1200 x 630.
- **Galerie.** `gallery.py` macht aus dem Ausgabeordner eine einzige HTML-Seite mit Suche, Filtern, Follow-up-Verlauf und Kopier-Buttons. Sie lädt nichts aus dem Internet.
- **Ausgaben.** Jeder berechnete Aufruf landet in einem Ausgabenbuch auf deinem Rechner, außerhalb aller Projekte. Daraus entstehen die Tages- und Monatssummen und `--daily-limit`, es zählt Aufrufe mit Search-Grounding gegen die kostenlosen 5.000 pro Monat und zählt einen Batch-Job nie doppelt.

<a id="models-and-prices"></a>

## Modelle und Preise

Stand 9. Dezember 2026, USD pro Bild. Thinking- und Eingabe-Tokens kommen dazu, meist weniger als ein Cent pro Bild (mehr bei Zerlegungen in Ebenen und SVG, bei denen das Modell länger nachdenkt).

| Modell | Am besten für | 1K | 2K | 4K | 8K |
|---|---|---|---|---|---|
| `3` (`gemini-nano-banana-3`) | fast alles: präzise Bearbeitungen, Transparenz, Masken, Ebenen, SVG, Hochskalieren | 0,034 | 0,050 | 0,113 | 0,340 |
| `2.1` (`gemini-nano-banana-2.1`) | der bisherige Standard; Stiländerungen | 0,034 | 0,050 | 0,113 | n/a |
| `2` (`gemini-3.1-flash-image`) | 512 px; von Google als veraltet markiert, noch kein Abschaltdatum | 0,067 | 0,101 | 0,151 | n/a |
| `pro` (`gemini-3-pro-image`) | die schwierigsten Prompts, Text in fotografierten Szenen | 0,134 | 0,134 | 0,240 | n/a |
| `lite` (`gemini-3.1-flash-lite-image`) | viele einfache Bilder, nur 1K, keine Suche | 0,034 | n/a | n/a | n/a |

Eine Zerlegung in Ebenen berechnet jede Ebene als Bild (5 Ebenen in 1K kamen mit Thinking auf 0,22 USD), `--svg` das SVG und seine Vorschau als zwei Bilder und `--upscale` ein Bild pro Eingabe in der Stufe, die es erreicht.

Preise und Modelldaten stehen in [`models.json`](../skills/nano-banana/scripts/models.json). Aus dieser einen Datei liest das Skript die Preise, wenn Google seine [Preisliste](https://aistudio.google.com/docs/pricing) ändert; ein Test schlägt fehl, wenn die Tabellen hier und in `SKILL.md` nicht mehr dazu passen. `--search` wird zusätzlich berechnet: 5.000 Prompts mit Grounding pro Monat sind kostenlos, danach kosten 1.000 Suchanfragen 14 USD.

## Gut zu wissen

- Google speichert Interaktionen, damit Folgeaufrufe funktionieren: 55 Tage bei bezahlten Projekten, 1 Tag im kostenlosen Tarif. Nutze `--no-store` für sensible Fotos oder lösche eine Interaktion nachträglich mit `--delete`.
- Jedes generierte Bild trägt ein unsichtbares SynthID-Wasserzeichen und C2PA Content Credentials.
- Das Modell erfindet Details. Wenn ein Bild zu einer echten Art, einem echten Produkt oder Gebäude passen muss, gib ihm per `-i` 2-3 Referenzfotos. Der Ablauf des Skills besteht darauf.
- Nach einem Fehler sagt das Skript, ob ein neuer Versuch sicher ist. Eine abgelehnte Anfrage (4xx, etwa eine falsche Option, ein fehlender Key oder ein Kontingent) wurde nicht berechnet. Ein Serverfehler oder ein Timeout kann berechnet worden sein, deshalb wiederholt das Skript nie von selbst.
- In den Live-Tests mit Modell 3 dauerten ein 1K-Bild, eine Bearbeitung oder ein Hochskalieren auf 2K 11-14 Sekunden, ein Hochskalieren auf 8K 33, ein SVG 47 und eine Zerlegung in Ebenen 70. Ein Agent, dessen Shell-Aufruf ins Timeout läuft, verliert ein bereits bezahltes Bild, deshalb sagt ihm der Skill, genug Zeit einzuplanen oder lange Jobs im Hintergrund laufen zu lassen; das Skript selbst wartet bis zu 10 Minuten auf einen Aufruf.
- Modell 3 liefert mit `--background transparent` echte Transparenz. Die Modelle 2.1, 2 und lite können das nicht: Sie geben JPEG aus und malen, wenn man um Transparenz bittet, ein falsches Schachbrettmuster. Bitte dort um einen schlichten Hintergrund und stelle mit `finish.py --transparent` frei, das eine flache Farbe entfernt; weiche Schatten und Verläufe bleiben.
- Ein SVG aus `--svg` hat im Test seine Schriften von Google Fonts geladen. Hoste sie selbst, bevor du die Datei auf eine Website stellst.
- Wenn du Ergebnisse veröffentlichst, die mit `--search` entstanden sind, verlangt Google, dass du seine Suchvorschläge anzeigst. Das Skript speichert sie neben dem Bild.
- Um auf Modell 3 eine einzelne Sache in einem Foto zu bearbeiten, erstelle mit `finish.py --mask-area` eine Maske und übergib sie mit `--mask`. In einem Test wurde aus einem Croissant ein Muffin, und außerhalb der Maske veränderten sich nur 1,45 % der Pixel merklich. Bei den anderen Modellen zeichnet `finish.py --mark` einen Rahmen, auf den das Modell zielen kann; bei 2.1 hat das Modell den Rahmen immer entfernt und die Änderung innerhalb davon gehalten, einmal aber nur einen Teil der Änderung ausgeführt und einmal gar nichts.

<a id="faq"></a>

## FAQ

**Google hat eine eigene `gemini-api`-CLI. Wozu dann dieser Skill?**
Die CLI führt den Aufruf aus, und das macht sie gut. Dieser Skill ergänzt, was um den Aufruf herum passiert. Vielleicht willst du beides.

| | Google `gemini-api`-CLI und Skills | nano-banana |
|---|---|---|
| Preisschätzung vorher, echte Kosten nachher | nein | ja |
| Teure Läufe stoppen, bis du das Limit anhebst | nein | ja (`--max-cost`) |
| Ausgaben heute und in diesem Monat, Tageslimit | nein | ja (`--daily-limit`) |
| Sagt, ob ein fehlgeschlagener Aufruf berechnet worden sein kann | nein | ja |
| Optionen werden gegen das Modell geprüft | nein, die API lehnt sie ab | ja |
| Folgebearbeitungen ohne ID-Abtippen | manuell | `--follow-up` |
| Prompt und Optionen neben jedem Bild gespeichert | nein | ja |
| Batch-Ergebnisse in einem späteren Lauf abholbar | nein | `--batch-result` |
| Zuschneiden, umwandeln und freistellen fürs Web | nein | `finish.py` |
| Favicon und App-Icons, Open-Graph-Bild | nein | `--preset icons / og` |
| Projektstil und ein Verzeichnis fertiger Assets | nein | Brand-Kit, `--lock` |
| Prompting-Leitfaden und Vorlagen | nein | ja |

Die CLI ist eine Beta und entwickelt sich schnell, prüfe also beide, bevor du dich entscheidest.

**Funktioniert das auch außerhalb von Claude Code?**
Der Skill folgt dem offenen Format [Agent Skills](https://agentskills.io), andere Agenten, die `SKILL.md`-Dateien laden, können ihn also nutzen. Ich habe ihn nur in Claude Code getestet.

**Die Preise haben sich geändert. Was muss ich anpassen?**
`skills/nano-banana/scripts/models.json` sowie die Tabellen in `SKILL.md`, hier und in den Übersetzungen. Die Tests sagen dir, wenn eine davon hinterherhinkt.

**Warum fragt er nach Referenzfotos?**
Ohne sie denkt sich das Modell die Details einer echten Sache aus, und das Ergebnis sieht plausibel aus und ist trotzdem falsch.

## Mitwirken

Issues und Pull Requests sind willkommen, besonders wenn Google Modelle, Preise oder die API ändert. Aktualisiere `models.json` und die Tabellen in `SKILL.md` und in diesem README gemeinsam.

Diese Übersetzung ist mit Hilfe von KI entstanden, Korrekturen sind willkommen.

Die Offline-Tests brauchen weder API-Key noch Netzwerk (die Tests für `finish.py` laufen, wenn Pillow installiert ist, sonst werden sie übersprungen):

```bash
python -m unittest discover -s tests
```

## Lizenz

[MIT](../LICENSE)
