<p align="center">
  <img src="../assets/logo.png" width="132" alt="Logo de nano-banana : un personnage de banane jaune brillante qui salue, sur un carré gris graphite foncé">
</p>

<h1 align="center">nano-banana</h1>

<p align="center">
  <em>Des images depuis ton agent de code, avec la facture sous contrôle.</em>
</p>

<p align="center">
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml"><img alt="Validate" src="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/releases"><img alt="Release" src="../assets/badges/release.svg"></a>
  <a href="../LICENSE"><img alt="Licence MIT" src="../assets/badges/license-mit.svg"></a>
  <a href="https://github.com/jakubcurik/nano-banana/stargazers"><img alt="Étoiles" src="../assets/badges/stars.svg"></a>
</p>

<p align="center">
  <img alt="Plugin pour Claude Code" src="../assets/badges/claude-code-plugin.svg">
  <a href="https://agentskills.io"><img alt="Format Agent Skills" src="../assets/badges/agent-skills.svg"></a>
  <img alt="Python 3.11 ou plus récent" src="../assets/badges/python.svg">
  <img alt="Gemini API" src="../assets/badges/gemini-api.svg">
</p>

<p align="center">
  <a href="#install">Installation</a> &middot;
  <a href="#quick-start">Démarrage rapide</a> &middot;
  <a href="#gallery">Galerie</a> &middot;
  <a href="#how-it-works">Fonctionnement</a> &middot;
  <a href="#for-a-whole-project">Pour tout un projet</a> &middot;
  <a href="#models-and-prices">Modèles et prix</a> &middot;
  <a href="#faq">FAQ</a>
</p>

<p align="center">
  <sub><a href="../README.md">English</a> &middot;
  <a href="README.zh-CN.md">简体中文</a> &middot;
  <a href="README.es.md">Español</a> &middot;
  <a href="README.ja.md">日本語</a> &middot;
  <a href="README.pt-BR.md">Português (Brasil)</a> &middot;
  <a href="README.de.md">Deutsch</a> &middot;
  Français &middot;
  <a href="README.ko.md">한국어</a> &middot;
  <a href="README.cs.md">Čeština</a></sub>
</p>

<p align="center">
  <img src="../assets/hero.jpg" width="880" alt="Un personnage de banane 3D brillante peint un paysage ensoleillé sur un petit chevalet, à côté d'un long ticket de caisse et de quelques pièces d'or. Le titre indique nano-banana.">
</p>

nano-banana est un skill d'agent qui permet à Claude Code et à d'autres agents de code de créer et de modifier des images avec les modèles Nano Banana de Google. Il garde aussi un œil sur ce que ça coûte.

Si tu demandes une image d'en-tête à un agent, tu l'obtiens. Si tu lui demandes d'« essayer encore quelques variantes », un simple appel d'API peut lancer une douzaine de générations en 4K pendant que tu regardes encore la première. Chaque image est facturée, et rien dans le chat ne te dit combien.

Ce skill affiche le prix estimé avant chaque appel et le coût réel après, jetons de réflexion et d'entrée compris, et tient un total cumulé pour la journée et pour le mois. Une exécution dont l'estimation dépasse ta limite (0,50 USD sauf si tu en fixes une autre) s'arrête avant que quoi que ce soit ne soit envoyé, tout comme une exécution qui ferait passer la journée au-dessus de ta limite quotidienne, si tu en as fixé une. Il vérifie tes options par rapport à ce que le modèle choisi accepte : une mauvaise taille ou un niveau de réflexion non pris en charge échoue donc sur ta machine, et non côté API. Pour le reste, il donne à l'agent une routine courte : comprendre à quoi sert l'image, récupérer des photos de référence quand le sujet doit ressembler à quelque chose de réel, écrire le prompt en anglais et regarder le résultat avant de le déclarer terminé.

La version 2 ajoute ce dont a besoin un projet qui compte plus d'une image : un kit de marque qui garde toutes les images dans un même style, des assets finalisés qui se souviennent du prompt dont ils sont issus, les favicons et les icônes d'application en une seule commande, des planches contact numérotées pour comparer les variantes, et une galerie HTML de tout ce qui a été généré.

<sub>Projet non officiel, sans lien avec Google et non approuvé par Google. « Nano Banana » et « Gemini » sont les noms que Google donne à ses modèles d'image et à son API.</sub>

## Voir en action

<p align="center">
  <img src="../assets/terminal.png" width="880" alt="Sortie du terminal pour une génération : le modèle, un coût estimé de 0,0336 USD, la réponse de l'API en 17,9 secondes, le chemin du fichier enregistré, la courte réponse du modèle, l'ID d'interaction et un coût réel de 0,0426 USD réparti entre jetons d'image, de réflexion, de texte et d'entrée.">
</p>

C'est une vraie exécution. L'image elle-même est estimée à 0,0336 USD en 1K avec le modèle par défaut. Le coût réel après l'appel y ajoute la réflexion, la courte réponse textuelle du modèle et le prompt, ici 0,0426 USD, et la sortie montre que l'appel a pris 18 secondes.

<a id="gallery"></a>

## Galerie

À part le texte et la capture d'écran du terminal, toutes les images de ce README ont été créées avec le skill. Toutes les personnes, tous les lieux et tous les objets qui y figurent sont générés par IA. Les prompts se trouvent dans [`assets/prompts`](../assets/prompts).

<p align="center">
  <img src="../assets/gallery/photo-gallery-wall.jpg" width="266" alt="Photo prise au smartphone d'une seule banane collée sur un mur blanc de galerie avec du ruban adhésif argenté, à côté d'un cartel blanc vide. À l'arrière-plan flou, deux visiteurs l'observent avec sérieux.">
  <img src="../assets/gallery/photo-shopping-cart.jpg" width="266" alt="Photo prise au smartphone d'une banane attachée par une ceinture rouge dans le siège enfant d'un caddie de supermarché.">
  <img src="../assets/gallery/photo-car-seat.jpg" width="266" alt="Photo prise au smartphone depuis le siège conducteur : une banane est assise bien droite sur le siège passager, la ceinture de sécurité bouclée par-dessus.">
  <br>
  <sub><b>Photos façon smartphone.</b> Une banane scotchée sur le mur d'une galerie, attachée dans un caddie et bouclée dans un siège auto. Model 2.1, 2K, 3:4, environ 5 cents par image.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/edit-before-night-flash.jpg" width="372" alt="Une femme passe de nuit devant une vitrine, éclairée par le flash brutal de l'appareil photo. Elle tient une banane à moitié pelée et regarde vers la gauche.">
  <img src="../assets/gallery/edit-after-sunny-day.jpg" width="372" alt="La même photo en plein soleil de l'après-midi sous un ciel bleu : la même femme, la même pose, la même banane et la même vitrine.">
  <br>
  <sub><b>Retouche avec <code>--image</code>.</b> Une photo au flash prise de nuit est devenue un après-midi ensoleillé. Tout est resté identique, sauf la lumière. Model 2.1, 1K, environ 3 cents.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/graphic-infographic.jpg" width="760" alt="Une infographie intitulée Anatomy of a banana : une banane brillante sur fond sombre avec quatre étiquettes qui pointent vers Stem, Peel, Fruit et Tip.">
  <br>
  <img src="../assets/gallery/graphic-poster.jpg" width="300" alt="Une affiche de voyage rétro avec les textes BANANA ISLAND et Visit the sunny side, une île en forme de banane, des palmiers et un voilier au coucher du soleil.">
  <img src="../assets/gallery/graphic-vector.jpg" width="375" alt="Une illustration vectorielle plate d'une banane composée de formes géométriques jaunes et ambrées sur un fond turquoise doux.">
  <br>
  <sub><b>Graphismes.</b> Une infographie et une affiche de texte avec Model Pro (2K, environ 13 cents pièce), et une illustration vectorielle plate avec Model 2.1 (2K, environ 5 cents).</sub>
</p>

<p align="center">
  <img src="../assets/gallery/mascot-hammock.jpg" width="372" alt="La mascotte banane 3D brillante, avec des lunettes de soleil, se détend dans un hamac entre deux palmiers sur une plage tropicale.">
  <img src="../assets/gallery/mascot-surf.jpg" width="372" alt="La mascotte banane 3D brillante file sur une petite planche de surf sur une vague turquoise, les bras écartés pour garder l'équilibre.">
  <br>
  <sub><b>La même mascotte dans de nouvelles scènes</b> avec <code>--follow-up</code>. Model 2.1, 1K, environ 3 cents par image.</sub>
</p>

<a id="install"></a>

## Installation

Claude Code, depuis le marketplace de plugins :

```
/plugin marketplace add jakubcurik/nano-banana
/plugin install nano-banana@nano-banana
```

Tout agent qui lit les skills `SKILL.md`, via [`npx skills`](https://github.com/vercel-labs/skills) :

```bash
npx skills add jakubcurik/nano-banana
```

Ou copie `skills/nano-banana/` à la main dans le dossier de skills de ton agent, par exemple `~/.claude/skills/` pour Claude Code ou `~/.agents/skills/` pour Codex, Gemini CLI et Cursor.

Il te faut aussi :

- [`uv`](https://docs.astral.sh/uv/), qui récupère tout seul `google-genai` et Python 3.11+. Sans lui, installe Python 3.11+ et `pip install "google-genai>=3.6,<4"`.
- Une clé d'API Gemini de [Google AI Studio](https://aistudio.google.com/apikey), avec la facturation activée. Les modèles d'image n'ont pas d'offre gratuite.

Donne la clé au script par l'environnement, ou enregistre-la une fois en dehors de tout dépôt :

```bash
export GEMINI_API_KEY="your-key"
# or
mkdir -p ~/.config/nano-banana && printf '%s' "your-key" > ~/.config/nano-banana/api-key
```

<a id="quick-start"></a>

## Démarrage rapide

Demande à ton agent : « fais une image d'en-tête pour le site de mon café, en 16:9 », « retire la voiture de cette photo », « combine ces deux photos ». Le skill se déclenche tout seul. Il demande à quoi sert l'image, écrit le prompt, t'indique le prix quand il n'est pas négligeable, lance le script et vérifie le résultat.

Tu peux aussi appeler le script toi-même :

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

F=skills/nano-banana/scripts/finish.py
uv run --script $F .cache/nano-banana/*-a-logo-for-a-bakery-*.jpg --grid
uv run --script $F .cache/nano-banana/hero.jpg --size 1920x1080 --format webp -o public/hero.webp --lock
uv run --script $F .cache/nano-banana/hero.jpg --preset og
uv run --script $F .cache/nano-banana/logo.jpg --transparent --preset icons -o public/
uv run --script $F photo.jpg --mark 820,310,240,180

uv run --script skills/nano-banana/scripts/gallery.py --open
```

Les images sont enregistrées dans `.cache/nano-banana/`, chacune à côté d'un fichier `.txt` contenant le prompt, les options, l'ID d'interaction, la durée de l'appel et son coût. Le dossier reçoit son propre `.gitignore`, donc rien de son contenu ne finit dans git. Chaque exécution se termine par ce que tu as dépensé aujourd'hui et ce mois-ci.

Un job batch attend au plus 8 minutes (`--wait`), puis le script s'arrête et t'indique comment récupérer le résultat. `--batch-result` enregistre les images une fois le job terminé ; le relancer ne les duplique pas.

<details>
<summary>Toutes les options</summary>

| Option | Signification |
|---|---|
| `-m 2.1 / 2 / pro / lite` | modèle, `2.1` par défaut ou celui du kit de marque |
| `-s 512 / 1K / 2K / 4K` | résolution, `1K` par défaut ou celle du kit de marque (512 uniquement sur le modèle `2`) |
| `-a 16:9` | format d'image : 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 ; aussi 1:4, 4:1, 1:8, 8:1 sur 2.1 et 2 |
| `-i photo.jpg` | image d'entrée pour une modification ou comme référence, répétable, 14 maximum |
| `-t minimal / medium / high` | niveau de réflexion, selon le modèle |
| `--search` | ancrage dans Google Search, y compris la recherche d'images (pas sur `lite`) |
| `--follow-up [IMAGE or ID]` | continuer à partir du dernier résultat, d'une image choisie (son `.txt` contient l'ID) ou d'une interaction donnée |
| `-n 4` | nombre d'images, chacune facturée séparément |
| `-o folder` | dossier de sortie |
| `--name hero` | début du nom de fichier au lieu du début du prompt |
| `--format png / jpeg` | format du fichier ; 2.1, 2 et lite ne renvoient que du JPEG, donc `png` y est refusé |
| `--prompt-file file` | lire le prompt depuis un fichier |
| `--no-store` | demander à Google de ne pas conserver l'interaction (on ne peut alors plus la poursuivre avec un suivi) |
| `--delete IMAGE or ID` | supprimer une interaction stockée chez Google |
| `--batch` | moitié prix, jusqu'à 24 h (modèles 2.1 et lite) |
| `--wait 8` | minutes d'attente d'un job batch avant de s'arrêter ; `0` l'envoie seulement |
| `--batch-result [JOB]` | récupérer un job batch, par défaut le dernier envoyé dans le dossier de sortie |
| `--estimate` | afficher l'estimation du prix et s'arrêter |
| `--max-cost 0.50` | s'arrêter avant l'appel si l'estimation dépasse ce montant en USD |
| `--daily-limit 2` | s'arrêter avant l'appel si les dépenses du jour plus l'estimation dépassent ce montant en USD (désactivé par défaut) |
| `--no-brand` | ignorer le `.nano-banana.json` du projet pour cette exécution |
| `--currency CZK` | afficher aussi les prix dans cette devise (taux de la Banque nationale tchèque, mis en cache 12 heures) |

`--currency`, `--max-cost` et `--daily-limit` peuvent aussi venir de `NANO_BANANA_CURRENCY`, `NANO_BANANA_MAX_COST` et `NANO_BANANA_DAILY_LIMIT`, ou de `~/.config/nano-banana/config.json` (`{"currency": "EUR", "max_cost": 1, "daily_limit": 3}`). La ligne de commande l'emporte, puis l'environnement, puis le fichier.

`--currency` accepte les codes du tableau quotidien de la Banque nationale tchèque : AUD, BRL, CAD, CHF, CNY, CZK, DKK, EUR, GBP, HKD, HUF, IDR, ILS, INR, ISK, JPY, KRW, MXN, MYR, NOK, NZD, PHP, PLN, RON, SEK, SGD, THB, TRY, USD, XDR, ZAR. Sans réseau, le script utilise le dernier tableau mis en cache, ou n'affiche que l'USD.

`finish.py` accepte `--size WxH` (remplissage puis recadrage, `--keep` choisit la partie conservée), `--format webp / avif / jpeg / png`, `--quality`, `--transparent [COLOR]`, `--preset icons / og`, `--background` (remplissage pour l'icône Apple touch et le JPEG), `--grid` (plusieurs entrées), `--mark X,Y,W,H` et `--lock`.

`gallery.py [FOLDER] [-o page.html] [--open]` écrit la galerie HTML, par défaut `index.html` dans `.cache/nano-banana`.

</details>

<a id="how-it-works"></a>

## Fonctionnement

Le skill fait travailler l'agent dans un ordre précis. Il déduit d'abord à quoi sert l'image à partir de ta demande et de ton projet, et ne pose de questions que sur ce qui manque. Si elle doit montrer une espèce, un produit ou un lieu réels, il trouve deux ou trois photos de référence et te les fait confirmer. Il écrit ensuite le prompt en anglais et estime le prix. Au-delà de 0,50 USD, ou au-delà de ta limite quotidienne, le script refuse lui-même de tourner, et l'agent ne relève la limite qu'avec ton accord ; il demande aussi avant plus de quatre images. Après la génération, il regarde le résultat (plusieurs variantes sur une seule planche numérotée), corrige les détails par un suivi plutôt que de tout recommencer, et peut recadrer et convertir l'image pour la page à laquelle elle est destinée.

Le workflow complet est dans [`SKILL.md`](../skills/nano-banana/SKILL.md). Les modèles de prompts, les modèles de modifications et une liste d'erreurs courantes se trouvent dans [`references/prompting.md`](../skills/nano-banana/references/prompting.md).

<a id="for-a-whole-project"></a>

## Pour tout un projet

Quand un site ou une application a besoin de plus d'une image, le skill les garde cohérentes entre elles. Les détails se trouvent dans [`references/project-workflow.md`](../skills/nano-banana/references/project-workflow.md).

- **Kit de marque.** Un `.nano-banana.json` dans le projet contient le style, la palette, les règles de cohérence, les images de référence approuvées ainsi que le modèle, la taille et le format d'image par défaut. L'agent inscrit le style dans chaque prompt ; le script reprend les valeurs par défaut. Un kit ne peut pas modifier tes limites de dépenses, donc un dépôt cloné ne peut pas les relever.
- **Lockfile des assets.** `finish.py --lock` consigne chaque asset finalisé dans `nano-banana.lock.json` : le prompt, le modèle et les options, les étapes de finition, le coût de l'image source et une somme de contrôle, avec uniquement des chemins relatifs au projet. N'importe qui dans l'équipe peut voir comment une image a été faite et la régénérer après un changement d'identité visuelle.
- **Emplacements réservés.** Marque les images dans le code (`data-nano-banana="..."` ou un commentaire `@nano-banana: ...`) : l'agent les liste avec un prix total, attend un seul feu vert, les génère et les finalise, puis remplit `src`, `width`, `height` et `alt`.
- **Icônes et images de partage.** `--preset icons` produit favicon.ico, l'icône Apple touch et les icônes PWA à partir d'une seule image carrée, et affiche les lignes HTML et de manifeste ; `--preset og` produit l'image de partage en 1200 x 630.
- **Galerie.** `gallery.py` transforme le dossier de sortie en une seule page HTML avec recherche, filtres, filiation des suivis et boutons de copie. Elle ne charge rien depuis Internet.
- **Dépenses.** Chaque appel facturé est inscrit dans un registre sur ta machine, en dehors de tout projet. Il alimente les totaux du jour et du mois ainsi que `--daily-limit`, décompte les appels avec ancrage dans la recherche sur les 5 000 gratuits par mois, et ne compte jamais deux fois un job batch.

<a id="models-and-prices"></a>

## Modèles et prix

État au 28 novembre 2026, en USD par image. Les jetons de réflexion et d'entrée s'ajoutent, en général moins d'un cent par image.

| Modèle | Idéal pour | 1K | 2K | 4K |
|---|---|---|---|---|
| `2.1` (`gemini-nano-banana-2.1`) | presque tout | 0,034 | 0,050 | 0,113 |
| `2` (`gemini-3.1-flash-image`) | 512 px ; déprécié par Google, pas encore de date d'arrêt | 0,067 | 0,101 | 0,151 |
| `pro` (`gemini-3-pro-image`) | les prompts les plus difficiles, beaucoup de texte | 0,134 | 0,134 | 0,240 |
| `lite` (`gemini-3.1-flash-lite-image`) | beaucoup d'images simples, 1K uniquement, sans recherche | 0,034 | n/a | n/a |

Les prix et les données des modèles sont dans [`models.json`](../skills/nano-banana/scripts/models.json), le seul fichier où le script lit les prix quand Google change sa [grille tarifaire](https://ai.google.dev/gemini-api/docs/pricing) ; un test échoue si les tableaux d'ici et de `SKILL.md` ne lui correspondent plus. `--search` est facturé en plus : 5 000 prompts avec ancrage par mois sont gratuits, puis 14 USD pour 1 000 requêtes de recherche.

## À savoir

- Google stocke les interactions pour que les suivis fonctionnent : 55 jours sur les projets payants, 1 jour avec l'offre gratuite. Utilise `--no-store` pour les photos sensibles, ou supprime une interaction après coup avec `--delete`.
- Chaque image générée porte un filigrane invisible SynthID.
- Le modèle invente des détails. Quand une image doit correspondre à une espèce, un produit ou un bâtiment réel, donne-lui 2-3 photos de référence avec `-i`. Le workflow du skill y tient.
- Après une erreur, le script dit si une nouvelle tentative est sans risque. Une requête refusée (4xx : mauvaise option, clé manquante, quota) n'a pas été facturée. Une erreur serveur ou un délai dépassé a pu l'être, c'est pourquoi le script ne réessaie jamais de lui-même.
- Lors des tests réels, une image 1K avec le modèle 2.1 a pris 11,1 à 20,5 secondes (13 appels). Un agent dont l'appel shell expire perd une image déjà payée, c'est pourquoi le skill lui dit de prévoir assez de temps ou de lancer les longs jobs en arrière-plan.
- Le modèle ne peut pas renvoyer d'image transparente : il livre du JPEG et, si on lui demande de la transparence, il peint un faux damier. Demande un fond uni et détoure-le avec `finish.py --transparent`, qui supprime une couleur unie ; les ombres douces et les dégradés restent.
- Si tu publies un résultat obtenu avec `--search`, Google exige d'afficher ses suggestions de recherche. Le script les enregistre à côté de l'image.
- Pour modifier un objet parmi plusieurs objets semblables, `finish.py --mark` dessine un cadre que le modèle doit viser. Lors d'un test sur 2.1, le modèle a toujours retiré le cadre et gardé la modification à l'intérieur, mais une fois il n'a fait qu'une partie de la modification et une fois rien du tout. Vérifie le résultat.

<a id="faq"></a>

## FAQ

**Google a son propre CLI `gemini-api`. Pourquoi utiliser celui-ci ?**
Le CLI fait l'appel, et il le fait bien. Ce skill ajoute ce qui entoure l'appel. Tu peux vouloir les deux.

| | CLI et skills Google `gemini-api` | nano-banana |
|---|---|---|
| Estimation du prix avant, coût réel après | non | oui |
| Les exécutions coûteuses s'arrêtent tant que tu ne relèves pas la limite | non | oui (`--max-cost`) |
| Dépenses du jour et du mois, limite quotidienne | non | oui (`--daily-limit`) |
| Dit si un appel échoué a pu être facturé | non | oui |
| Options vérifiées par rapport au modèle | non, l'API les rejette | oui |
| Modifications de suivi sans recopier d'ID | manuel | `--follow-up` |
| Prompt et options enregistrés à côté de chaque image | non | oui |
| Résultats batch récupérables lors d'une exécution ultérieure | non | `--batch-result` |
| Recadrage, conversion et détourage pour le web | non | `finish.py` |
| Favicon et icônes d'application, image Open Graph | non | `--preset icons / og` |
| Style du projet et registre des assets finalisés | non | kit de marque, `--lock` |
| Guide de prompting et modèles | non | oui |

Le CLI est en bêta et évolue vite, vérifie donc les deux avant de choisir.

**Est-ce que ça marche en dehors de Claude Code ?**
Le skill suit le format ouvert [Agent Skills](https://agentskills.io), donc les autres agents qui chargent des fichiers `SKILL.md` peuvent l'utiliser. Je ne l'ai testé que dans Claude Code.

**Les prix ont changé. Que dois-je modifier ?**
`skills/nano-banana/scripts/models.json`, ainsi que les tableaux de `SKILL.md`, d'ici et des traductions. Les tests te préviennent si l'un d'eux est oublié.

**Pourquoi demande-t-il des photos de référence ?**
Sans photo, le modèle comble les détails d'un objet réel avec son imagination, et le résultat paraît plausible mais faux.

## Contribuer

Les issues et les pull requests sont les bienvenues, surtout quand Google change les modèles, les prix ou l'API. Mets à jour `models.json` et les tableaux de `SKILL.md` et de ce README en même temps.

Cette traduction a été réalisée avec l'aide de l'IA, et les corrections sont les bienvenues.

Les tests hors ligne n'ont besoin ni de clé d'API ni de réseau (les tests de `finish.py` tournent si Pillow est installé et sont ignorés sinon) :

```bash
python -m unittest discover -s tests
```

## Licence

[MIT](../LICENSE)
