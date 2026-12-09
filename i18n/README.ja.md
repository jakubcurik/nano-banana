<p align="center">
  <img src="../assets/logo.png" width="132" alt="nano-banana のロゴ：ダークグラファイト色の正方形の上で手を振る、つやのある黄色いバナナのキャラクター">
</p>

<h1 align="center">nano-banana</h1>

<p align="center">
  <em>コーディングエージェントから画像を生成。請求額は把握したままで。</em>
</p>

<p align="center">
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml"><img alt="テスト" src="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml"><img alt="検証" src="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/releases"><img alt="リリース" src="../assets/badges/release.svg"></a>
  <a href="../LICENSE"><img alt="ライセンス: MIT" src="../assets/badges/license-mit.svg"></a>
  <a href="https://github.com/jakubcurik/nano-banana/stargazers"><img alt="スター" src="../assets/badges/stars.svg"></a>
</p>

<p align="center">
  <img alt="Claude Code プラグイン" src="../assets/badges/claude-code-plugin.svg">
  <a href="https://agentskills.io"><img alt="Agent Skills 形式" src="../assets/badges/agent-skills.svg"></a>
  <img alt="Python 3.11 以上" src="../assets/badges/python.svg">
  <img alt="Gemini API" src="../assets/badges/gemini-api.svg">
</p>

<p align="center">
  <a href="#install">インストール</a> &middot;
  <a href="#quick-start">クイックスタート</a> &middot;
  <a href="#gallery">ギャラリー</a> &middot;
  <a href="#how-it-works">仕組み</a> &middot;
  <a href="#for-a-whole-project">プロジェクト全体で使う</a> &middot;
  <a href="#models-and-prices">モデルと料金</a> &middot;
  <a href="#faq">よくある質問</a>
</p>

<p align="center">
  <sub><a href="../README.md">English</a> &middot;
  <a href="README.zh-CN.md">简体中文</a> &middot;
  <a href="README.es.md">Español</a> &middot;
  日本語 &middot;
  <a href="README.pt-BR.md">Português (Brasil)</a> &middot;
  <a href="README.de.md">Deutsch</a> &middot;
  <a href="README.fr.md">Français</a> &middot;
  <a href="README.ko.md">한국어</a> &middot;
  <a href="README.cs.md">Čeština</a></sub>
</p>

<p align="center">
  <img src="../assets/hero.jpg" width="880" alt="つやのある3Dバナナのキャラクターが小さなイーゼルに日差しの風景を描いていて、その横に長い紙のレシートと数枚の金貨があります。タイトルは nano-banana です。">
</p>

nano-banana は、Claude Code などのコーディングエージェントが Google の Nano Banana モデルで画像を作成・編集できるようにするエージェントスキルです。かかった費用も記録します。

エージェントにヒーロー画像を頼めば、1枚作ってくれます。ただ「バリエーションをもう少し試して」と頼むと、素の API 呼び出しでは、最初の1枚をまだ眺めているうちに 4K の生成が12回ほど走ることがあります。画像は1枚ごとに課金されますが、チャットのどこにも金額は表示されません。

このスキルは、呼び出しの前に見積もり価格を、呼び出しの後に thinking と入力のトークンを含めた実際の費用を表示し、その日とその月の累計も記録します。見積もりが上限（別の値を設定しない限り 0.50 USD）を超える実行は、何も送信しないうちに止まります。1日の上限を設定していれば、その日の合計が上限を超えてしまう実行も同じように止まります。指定したオプションが選んだモデルで使えるかも事前にチェックするので、サイズの間違いや未対応の thinking レベルは、API ではなく手元のマシン上で失敗します。それ以外の部分では、エージェントに短い手順を与えます。画像の用途を把握する、被写体が実在のものに似ている必要があるときは参考写真を集める、プロンプトは英語で書く、結果を確認してから完了とする、という流れです。

バージョン 2 では、複数の画像を使うプロジェクトに必要な機能が加わりました。すべての画像を1つのスタイルにそろえるブランドキット、元になったプロンプトを覚えている完成アセット、1つのコマンドで作れるファビコンとアプリアイコン、バリエーションを見比べるための番号付きコンタクトシート、生成した画像をすべてまとめた HTML ギャラリーです。

バージョン 2.1 では Nano Banana 3 がデフォルトになり、このモデルで加わった機能にすべて対応しました。本物の透過 PNG、マスクで範囲を限った編集、2K・4K・8K へのアップスケール、画像のレイヤー分割、テキストを編集できるレイヤー付き SVG、1920x1080 のような正確なピクセルサイズ、動画の入力です。どの機能もリリース前に実機で確認しました。複数の画像が返ってくる呼び出し（レイヤー分割や、複数の入力のアップスケール）は、返ってきた画像すべての分で料金を計算します。

<sub>非公式です。Google とは無関係で、Google による承認も受けていません。「Nano Banana」と「Gemini」は、Google が画像モデルと API につけている名称です。</sub>

## 動作例

<p align="center">
  <img src="../assets/terminal.png" width="880" alt="1回の生成のターミナル出力: モデル、見積もり 0.0336 USD、17.9 秒での API の応答、保存したファイルのパス、モデルの短い返答、インタラクション ID、画像・thinking・テキスト・入力のトークンに分けた実費 0.0426 USD。">
</p>

これは実際の実行結果です。デフォルトのモデルで 1K の画像そのものは 0.0336 USD と見積もられます。呼び出し後の実費には thinking、モデルの短いテキストの返答、プロンプトが加わり、ここでは 0.0426 USD です。呼び出しに 18 秒かかったことも表示されています。

<a id="gallery"></a>

## ギャラリー

テキストとターミナルのスクリーンショットを除き、このREADMEの画像はすべてこのスキルで作成しました。画像に写っている人物、場所、物はすべてAIが生成したものです。プロンプトは [`assets/prompts`](../assets/prompts) にあります。

<p align="center">
  <img src="../assets/gallery/photo-gallery-wall.jpg" width="266" alt="白いギャラリーの壁に銀色のダクトテープで貼られた1本のバナナを、スマホで撮った写真です。隣には何も書かれていない白いカードがあり、ピントの合っていない背景で来場者2人が真剣に眺めています。">
  <img src="../assets/gallery/photo-shopping-cart.jpg" width="266" alt="赤いシートベルトで、スーパーのショッピングカートの子ども用シートに固定されたバナナをスマホで撮った写真です。">
  <img src="../assets/gallery/photo-car-seat.jpg" width="266" alt="運転席からスマホで撮った写真です。助手席にバナナがまっすぐ座り、シートベルトが締められています。">
  <br>
  <sub><b>スマホで撮ったような写真。</b>ギャラリーの壁にテープで貼られたバナナ、ショッピングカートにベルトで固定されたバナナ、車のシートにシートベルトで固定されたバナナです。Model 2.1、2K、3:4、1枚あたり約5セント。</sub>
</p>

<p align="center">
  <img src="../assets/gallery/edit-before-night-flash.jpg" width="372" alt="夜、ショップのウィンドウの前を歩く女性が、カメラの強いフラッシュに照らされています。半分皮をむいたバナナを持ち、左を向いています。">
  <img src="../assets/gallery/edit-after-sunny-day.jpg" width="372" alt="青空の下、午後の明るい日差しで撮った同じ写真です。同じ女性、同じポーズ、同じバナナ、同じショップのウィンドウです。">
  <br>
  <sub><b><code>--image</code> での編集。</b>夜にフラッシュで撮った写真を、晴れた日の午後の写真に変えました。光以外はすべて同じままです。Model 2.1、1K、約3セント。</sub>
</p>

<p align="center">
  <img src="../assets/gallery/graphic-infographic.jpg" width="760" alt="「Anatomy of a banana」というタイトルのインフォグラフィックです。暗い背景に光沢のあるバナナがあり、4つのラベルが Stem、Peel、Fruit、Tip を指しています。">
  <br>
  <img src="../assets/gallery/graphic-poster.jpg" width="300" alt="BANANA ISLAND と Visit the sunny side の文字が入ったレトロな旅行ポスターです。バナナの形をした島、ヤシの木、夕日の中のヨットが描かれています。">
  <img src="../assets/gallery/graphic-vector.jpg" width="375" alt="黄色とアンバーの幾何学的な図形で作ったバナナのフラットなベクターイラストです。背景は柔らかいティールです。">
  <br>
  <sub><b>グラフィック。</b>インフォグラフィックとテキストポスターは Model Pro（2K、1枚あたり約13セント）、フラットなベクターイラストは Model 2.1（2K、約5セント）で作りました。</sub>
</p>

<p align="center">
  <img src="../assets/gallery/mascot-hammock.jpg" width="372" alt="サングラスをかけた光沢のある3Dバナナのマスコットが、熱帯のビーチで2本のヤシの木の間のハンモックでくつろいでいます。">
  <img src="../assets/gallery/mascot-surf.jpg" width="372" alt="光沢のある3Dバナナのマスコットが、ターコイズ色の波の上で小さなサーフボードに乗っています。バランスを取るために両腕を広げています。">
  <br>
  <sub><b>同じマスコットで新しいシーン。</b><code>--follow-up</code> を使いました。Model 2.1、1K、1枚あたり約3セント。</sub>
</p>

<a id="install"></a>

## インストール

Claude Code の場合は、プラグインマーケットプレイスから入れます。

```
/plugin marketplace add jakubcurik/nano-banana
/plugin install nano-banana@nano-banana
```

`SKILL.md` 形式のスキルを読めるエージェントなら、[`npx skills`](https://github.com/vercel-labs/skills) で入れられます。

```bash
npx skills add jakubcurik/nano-banana
```

手動でもかまいません。`skills/nano-banana/` を、お使いのエージェントのスキルフォルダにコピーしてください。たとえば Claude Code なら `~/.claude/skills/`、Codex、Gemini CLI、Cursor なら `~/.agents/skills/` です。

そのほかに必要なものは次のとおりです。

- [`uv`](https://docs.astral.sh/uv/)。`google-genai` と Python 3.11 以上を自動で取得してくれます。使わない場合は、Python 3.11 以上を入れて `pip install "google-genai>=3.8,<4"` を実行してください。
- [Google AI Studio](https://aistudio.google.com/apikey) の Gemini API キー。課金を有効にしておく必要があります。画像モデルに無料枠はありません。

キーは環境変数でスクリプトに渡すか、リポジトリの外に一度だけ保存します。

```bash
export GEMINI_API_KEY="your-key"
# or
mkdir -p ~/.config/nano-banana && printf '%s' "your-key" > ~/.config/nano-banana/api-key
```

<a id="quick-start"></a>

## クイックスタート

エージェントにこう頼んでみてください。「コーヒーショップのサイト用にヒーロー画像を作って、16:9で」「この写真から車を消して」「この2枚の写真を合成して」。スキルは自動で起動します。画像の用途を尋ね、プロンプトを書き、金額が無視できない場合は価格を伝え、スクリプトを実行して結果を確認します。

スクリプトを自分で呼び出すこともできます。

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

画像は `.cache/nano-banana/` に保存され、それぞれの隣に、プロンプト、オプション、インタラクション ID、呼び出しの所要時間と費用を記した `.txt` ファイルが置かれます。このフォルダには専用の `.gitignore` が作られるので、中身が git に入ることはありません。実行の最後には毎回、今日と今月の支出額が表示されます。

バッチジョブは最大8分（`--wait`）待ち、その後スクリプトは終了して結果の受け取り方を表示します。`--batch-result` はジョブが完了していれば画像を保存します。もう一度実行してもファイルは重複しません。

<details>
<summary>すべてのオプション</summary>

| オプション | 意味 |
|---|---|
| `-m 3 / 2.1 / 2 / pro / lite` | モデル。デフォルトは `3`、ブランドキットがあればその値 |
| `-s 1K / 2K / 4K / 8K` | 解像度。デフォルトは `1K`、ブランドキットがあればその値（8K はモデル `3` のみ、512 はモデル `2` のみ）。モデル `3` では `1920x1080` のような正確なサイズも指定できます |
| `-a 16:9` | アスペクト比: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9。3、2.1、2 では 1:4, 4:1, 1:8, 8:1 も使えます |
| `-i photo.jpg` | 編集用、または参考用の入力画像。複数指定でき、最大14枚 |
| `-t minimal / medium / high` | thinking レベル。モデルによって異なります |
| `--background transparent / opaque / auto` | モデル 3: 本物のアルファチャンネルを持つ PNG、または背景を強制する |
| `--mask mask.png` | モデル 3: 最初の `-i` 画像のうち、2値の PNG マスクで白い部分だけを変える |
| `--upscale` | モデル 3: `-i` の画像または `--follow-up` の結果を、内容を保ったまま 2K、4K、8K にアップスケールする |
| `--layers [N]` | モデル 3: 1枚の画像を 3〜6 枚の PNG レイヤーに分割する。最初は穴を埋めた背景 |
| `--svg` | モデル 3: テキストを編集できるレイヤー付き SVG と、プレビューの PNG |
| `--video FILE or URL` | 動画ファイルまたは YouTube のリンクを入力にする（モデル 3、2.1、2、lite） |
| `--search` | Google 検索によるグラウンディング（画像検索を含む）。`lite` では使えません |
| `--follow-up [IMAGE or ID]` | 直前の結果、選んだ画像（ID はその `.txt` にあります）、または指定したインタラクションから続ける |
| `-n 4` | 呼び出しの回数。1回ごとに課金されます |
| `-o folder` | 出力フォルダ |
| `--name hero` | プロンプトの冒頭の代わりに使うファイル名 |
| `--format png / jpeg` | 出力ファイル形式。モデル 3 はどちらも返せますが、2.1、2、lite は JPEG しか返さないため、そこでは `png` は拒否されます |
| `--prompt-file file` | ファイルからプロンプトを読み込む |
| `--no-store` | インタラクションを保存しないよう Google に依頼する（そのインタラクションには続きの編集ができなくなります） |
| `--delete IMAGE or ID` | Google に保存されたインタラクションを削除する |
| `--batch` | 半額、最大24時間（モデル 3、2.1、lite。通常の生成と編集のみ） |
| `--wait 8` | 終了する前にバッチジョブを待つ分数。`0` は送信だけして終了 |
| `--batch-result [JOB]` | バッチジョブの結果を受け取る。デフォルトは出力フォルダに最後に送信したジョブ |
| `--estimate` | 見積もり価格を表示して終了する |
| `--max-cost 0.50` | 見積もりがこの USD を超えるときは呼び出し前に止める |
| `--daily-limit 2` | 今日の支出に見積もりを足した額がこの USD を超えるときは呼び出し前に止める（デフォルトはオフ） |
| `--no-brand` | この実行ではプロジェクトの `.nano-banana.json` を無視する |
| `--currency CZK` | この通貨でも価格を表示する（レートはチェコ国立銀行のもので、12時間キャッシュされます） |

`--currency`、`--max-cost`、`--daily-limit` は、`NANO_BANANA_CURRENCY`、`NANO_BANANA_MAX_COST`、`NANO_BANANA_DAILY_LIMIT`、または `~/.config/nano-banana/config.json`（`{"currency": "EUR", "max_cost": 1, "daily_limit": 3}`）からも指定できます。優先順位はコマンドライン、環境変数、ファイルの順です。

`--currency` に使えるのは、チェコ国立銀行の日次レート表にある通貨コードです: AUD, BRL, CAD, CHF, CNY, CZK, DKK, EUR, GBP, HKD, HUF, IDR, ILS, INR, ISK, JPY, KRW, MXN, MYR, NOK, NZD, PHP, PLN, RON, SEK, SGD, THB, TRY, USD, XDR, ZAR。ネットワークにつながらないときは、最後にキャッシュしたレート表を使うか、USD だけを表示します。

`finish.py` は `--size WxH`（埋めるように拡大縮小して切り抜き、`--keep` で残す部分を選ぶ）、`--format webp / avif / jpeg / png`、`--quality`、`--transparent [COLOR]`、`--preset icons / og`、`--background`（Apple touch icon と JPEG の背景色）、`--grid`（複数の入力。透過画像は市松模様の上に表示）、`--mark X,Y,W,H`、`--mask-area X,Y,W,H`（`--mask` 用のマスク）、`--lock` に対応しています。

`gallery.py [FOLDER] [-o page.html] [--open]` は HTML ギャラリーを書き出します。デフォルトの出力先は `.cache/nano-banana` の `index.html` です。

</details>

<a id="how-it-works"></a>

## 仕組み

このスキルは、エージェントを決まった順序で動かします。まず、依頼内容とプロジェクトから画像の用途を読み取り、足りない点だけを尋ねます。実在する種、製品、場所を描く必要がある場合は、参考写真を2〜3枚用意し、あなたに確認してもらいます。次に英語でプロンプトを書いて料金を見積もります。0.50 USD を超える場合や1日の上限を超える場合はスクリプト自体が実行を拒否し、エージェントはあなたが同意したときだけ上限を引き上げます。5枚以上生成する場合も先に確認します。生成後は結果を確認し（複数のバリエーションは番号付きの1枚のシートにまとめて見ます）、細かい修正はやり直さずに follow-up で行い、掲載するページに合わせて画像を切り抜いたり変換したりもできます。

ワークフロー全体は [`SKILL.md`](../skills/nano-banana/SKILL.md) にあります。プロンプトのテンプレート、編集用テンプレート、よくある間違いの一覧は [`references/prompting.md`](../skills/nano-banana/references/prompting.md) にあります。

<a id="for-a-whole-project"></a>

## プロジェクト全体で使う

サイトやアプリに複数の画像が必要なとき、スキルはそれらをひとまとまりとして扱います。詳しくは [`references/project-workflow.md`](../skills/nano-banana/references/project-workflow.md) にあります。

- **ブランドキット。** プロジェクトに置いた `.nano-banana.json` に、スタイル、配色、一貫性のためのルール、承認済みの参考画像、デフォルトのモデル・サイズ・アスペクト比をまとめます。エージェントはスタイルをすべてのプロンプトに書き込み、スクリプトはデフォルト値を使います。キットから支出の上限は変えられないので、クローンしたリポジトリが上限を引き上げることはありません。
- **アセットのロックファイル。** `finish.py --lock` は、完成したアセットを1つずつ `nano-banana.lock.json` に記録します。内容はプロンプト、モデルとオプション、仕上げの手順、元画像の費用、チェックサムで、パスはすべてプロジェクトからの相対パスです。チームの誰でも画像の作り方を確認でき、リブランドの後に作り直すこともできます。
- **プレースホルダー。** コードの中で画像に印をつけておくと（`data-nano-banana="..."` またはコメント `@nano-banana: ...`）、エージェントがそれを合計金額つきで一覧にし、1回の了承を待ってから生成と仕上げを行い、`src`、`width`、`height`、`alt` を埋めます。
- **アイコンと SNS 用画像。** `--preset icons` は1枚の正方形の画像から favicon.ico、Apple touch icon、PWA アイコンを作り、HTML とマニフェストに書く行を表示します。`--preset og` は 1200 x 630 のシェア用画像を作ります。
- **ギャラリー。** `gallery.py` は出力フォルダを、検索、フィルター、follow-up の系譜、コピーボタンを備えた1つの HTML ページにします。インターネットからは何も読み込みません。
- **支出。** 課金された呼び出しはすべて、どのプロジェクトにも属さない手元のマシン上の台帳に記録されます。この台帳が1日と1か月の合計や `--daily-limit` の元になり、検索グラウンディング付きの呼び出しは月5,000件の無料枠に数えられます。バッチジョブが二重に数えられることはありません。

<a id="models-and-prices"></a>

## モデルと料金

2026年12月9日時点、1枚あたりの USD です。thinking と入力のトークンは別途かかりますが、通常は1枚あたり1セント未満です（レイヤー分割と SVG は thinking が長いので、もう少しかかります）。

| モデル | 向いている用途 | 1K | 2K | 4K | 8K |
|---|---|---|---|---|---|
| `3` (`gemini-nano-banana-3`) | ほぼすべて。精密な編集、透過、マスク、レイヤー、SVG、アップスケール | 0.034 | 0.050 | 0.113 | 0.340 |
| `2.1` (`gemini-nano-banana-2.1`) | 以前のデフォルト。スタイルの変更 | 0.034 | 0.050 | 0.113 | n/a |
| `2` (`gemini-3.1-flash-image`) | 512 px。Google が非推奨にしているが、終了日は未定 | 0.067 | 0.101 | 0.151 | n/a |
| `pro` (`gemini-3-pro-image`) | 難しいプロンプト、写真のシーンの中の文字 | 0.134 | 0.134 | 0.240 | n/a |
| `lite` (`gemini-3.1-flash-lite-image`) | 単純な画像を大量に。1K のみ、検索なし | 0.034 | n/a | n/a | n/a |

レイヤー分割はレイヤー1枚ごとに画像1枚分が課金されます（1K で5レイヤーの場合、thinking 込みで 0.22 USD でした）。`--svg` は SVG とそのプレビューで画像2枚分、`--upscale` は入力1枚ごとに、到達したサイズの料金で画像1枚分です。

料金とモデルのデータは [`models.json`](../skills/nano-banana/scripts/models.json) にあります。Google が[料金表](https://aistudio.google.com/docs/pricing)を変えたとき、スクリプトが料金を読むのはこのファイルだけです。ここや `SKILL.md` の表と食い違うとテストが失敗します。`--search` は別途課金されます。グラウンディング付きのプロンプトは月5,000件まで無料で、それを超えると検索クエリ1,000件あたり14 USD です。

## 知っておくと便利なこと

- 続きの編集ができるように、Google はインタラクションを保存しています。保存期間は、有料プロジェクトで55日、無料枠で1日です。センシティブな写真には `--no-store` を使うか、後から `--delete` で削除してください。
- 生成された画像にはすべて、目に見えない SynthID の透かしと C2PA のコンテンツクレデンシャルが入ります。
- モデルは細部を勝手に作り出します。実在の種、製品、建物に合わせた画像が必要なときは、`-i` で参考写真を2〜3枚渡してください。このスキルのワークフローでも、それを必須にしています。
- エラーの後、スクリプトは再試行しても安全かどうかを表示します。拒否されたリクエスト（4xx。オプションの誤り、キーの不足、クォータなど）は課金されていません。サーバーエラーやタイムアウトは課金されている可能性があるため、スクリプトは自動で再試行しません。
- モデル 3 での実機確認では、1K の画像、編集、2K へのアップスケールはそれぞれ 11〜14 秒、8K へのアップスケールは 33 秒、SVG は 47 秒、レイヤー分割は 70 秒かかりました。シェル呼び出しがタイムアウトしたエージェントは、支払い済みの画像を失います。そのためスキルは、十分な時間を確保するか、長いジョブはバックグラウンドで実行するよう指示します。スクリプト自体は1回の呼び出しを最大10分待ちます。
- モデル 3 は `--background transparent` で本物の透過画像を返します。モデル 2.1、2、lite は返せません。出力は JPEG で、透過を頼むと偽の市松模様を描きます。これらのモデルでは無地の背景を指定し、`finish.py --transparent` で切り抜いてください。単色を1色だけ取り除くので、柔らかい影やグラデーションは残ります。
- テストでは、`--svg` で作った SVG はフォントを Google Fonts から読み込んでいました。Web サイトに載せる前に、フォントを自分のサーバーに置いてください。
- `--search` で作った出力を公開する場合、Google は検索候補の表示を義務づけています。スクリプトは、それを画像の隣に保存します。
- モデル 3 で写真の中の1か所だけを編集したいときは、`finish.py --mask-area` でマスクを作り、`--mask` で渡します。テストではクロワッサンがマフィンに変わり、マスクの外で目に見えて変わったピクセルは 1.45% だけでした。ほかのモデルでは、`finish.py --mark` でモデルが狙う場所に枠を描けます。2.1 では、モデルは毎回枠を消して編集を枠の中に収めましたが、編集が一部だけだったことが1回、何も変わらなかったことが1回ありました。

<a id="faq"></a>

## よくある質問

**Google には独自の `gemini-api` CLI があります。なぜこれを使うのですか？**
CLI は API 呼び出しを行い、その点はしっかりこなします。このスキルが加えるのは、呼び出しの周りのことです。両方使いたくなるかもしれません。

| | Google の `gemini-api` CLI とスキル | nano-banana |
|---|---|---|
| 事前の価格見積もり、事後の実費 | なし | あり |
| 上限を上げるまで高額な実行は止まる | なし | あり（`--max-cost`） |
| 今日と今月の支出、1日の上限 | なし | あり（`--daily-limit`） |
| 失敗した呼び出しが課金された可能性を示す | なし | あり |
| オプションをモデルに照らして検証 | なし（API が拒否する） | あり |
| ID をコピーせずに続きの編集 | 手動 | `--follow-up` |
| 各画像の隣にプロンプトとオプションを保存 | なし | あり |
| バッチの結果を後の実行で受け取れる | なし | `--batch-result` |
| Web 用の切り抜き、変換、背景の透過 | なし | `finish.py` |
| ファビコンとアプリアイコン、Open Graph 画像 | なし | `--preset icons / og` |
| プロジェクトのスタイルと完成アセットの記録 | なし | ブランドキット、`--lock` |
| プロンプトのガイドとテンプレート | なし | あり |

CLI はベータ版で変化が速いので、選ぶ前に両方を確認してください。

**Claude Code 以外でも動きますか？**
このスキルはオープンな [Agent Skills](https://agentskills.io) 形式に従っているので、`SKILL.md` ファイルを読み込むほかのエージェントでも使えます。ただし、動作を確認したのは Claude Code だけです。

**料金が変わりました。何を編集すればいいですか？**
`skills/nano-banana/scripts/models.json` と、`SKILL.md`、この README、各翻訳の表です。どれかを更新し忘れるとテストが教えてくれます。

**なぜ参考写真を求めてくるのですか？**
参考写真がないと、モデルは実在するものの細部を想像で埋めてしまい、もっともらしいのに間違った結果になります。

## コントリビュート

Issue と Pull Request を歓迎します。特に、Google がモデル、料金、API を変更したときはお願いします。`models.json`、`SKILL.md` の表、この README は、まとめて更新してください。

この日本語訳は AI の助けを借りて作成しました。誤りがあれば、修正をお待ちしています。

オフラインテストには、API キーもネットワークも必要ありません（`finish.py` のテストは Pillow がインストールされていれば実行され、なければスキップされます）。

```bash
python -m unittest discover -s tests
```

## ライセンス

[MIT](../LICENSE)
