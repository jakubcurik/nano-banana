<p align="center">
  <img src="../assets/logo.png" width="132" alt="Logo do nano-banana: um personagem de banana amarela brilhante acenando sobre um quadrado cinza grafite escuro">
</p>

<h1 align="center">nano-banana</h1>

<p align="center">
  <em>Imagens do seu agente de programação, com a conta sob controle.</em>
</p>

<p align="center">
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml"><img alt="Testes" src="https://github.com/jakubcurik/nano-banana/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml"><img alt="Validação" src="https://github.com/jakubcurik/nano-banana/actions/workflows/validate.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/jakubcurik/nano-banana/releases"><img alt="Versão" src="../assets/badges/release.svg"></a>
  <a href="../LICENSE"><img alt="Licença: MIT" src="../assets/badges/license-mit.svg"></a>
  <a href="https://github.com/jakubcurik/nano-banana/stargazers"><img alt="Estrelas" src="../assets/badges/stars.svg"></a>
</p>

<p align="center">
  <img alt="Plugin do Claude Code" src="../assets/badges/claude-code-plugin.svg">
  <a href="https://agentskills.io"><img alt="Formato Agent Skills" src="../assets/badges/agent-skills.svg"></a>
  <img alt="Python 3.11 ou mais recente" src="../assets/badges/python.svg">
  <img alt="Gemini API" src="../assets/badges/gemini-api.svg">
</p>

<p align="center">
  <a href="#install">Instalação</a> &middot;
  <a href="#quick-start">Início rápido</a> &middot;
  <a href="#gallery">Galeria</a> &middot;
  <a href="#how-it-works">Como funciona</a> &middot;
  <a href="#for-a-whole-project">Para um projeto inteiro</a> &middot;
  <a href="#models-and-prices">Modelos e preços</a> &middot;
  <a href="#faq">Perguntas frequentes</a>
</p>

<p align="center">
  <sub><a href="../README.md">English</a> &middot;
  <a href="README.zh-CN.md">简体中文</a> &middot;
  <a href="README.es.md">Español</a> &middot;
  <a href="README.ja.md">日本語</a> &middot;
  Português (Brasil) &middot;
  <a href="README.de.md">Deutsch</a> &middot;
  <a href="README.fr.md">Français</a> &middot;
  <a href="README.ko.md">한국어</a> &middot;
  <a href="README.cs.md">Čeština</a></sub>
</p>

<p align="center">
  <img src="../assets/hero.jpg" width="880" alt="Um personagem de banana 3D brilhante pinta uma paisagem ensolarada num pequeno cavalete, ao lado de um longo recibo de papel e algumas moedas de ouro. O título diz nano-banana.">
</p>

O nano-banana é uma skill de agente que permite ao Claude Code e a outros agentes de programação criar e editar imagens com os modelos Nano Banana, do Google. Ela também acompanha quanto isso custa.

Peça uma imagem de destaque a um agente e você recebe uma. Peça para "tentar mais algumas variações" e uma chamada simples à API pode rodar uma dúzia de gerações em 4K enquanto você ainda está olhando para a primeira. Cada imagem é cobrada, e nada no chat mostra quanto.

Esta skill mostra o preço estimado antes de cada chamada e o custo real depois dela, incluindo os tokens de raciocínio e de entrada, e mantém um total acumulado do dia e do mês. Uma execução cuja estimativa passa do seu limite (0,50 USD, a menos que você defina outro) para antes de enviar qualquer coisa, assim como uma execução que faria o gasto do dia passar do seu limite diário, se você tiver definido um. Ela confere as suas opções com o que o modelo escolhido suporta, então um tamanho errado ou um nível de raciocínio não suportado falha na sua máquina e não na API. No resto, ela dá ao agente uma rotina curta: descobrir para que serve a imagem, buscar fotos de referência quando o assunto precisa parecer algo real, escrever o prompt em inglês e olhar o resultado antes de dá-lo como pronto.

A versão 2 traz o que um projeto com mais de uma imagem precisa: um kit de marca que mantém todas as imagens no mesmo estilo, assets finalizados que lembram o prompt de onde vieram, favicons e ícones de app com um único comando, folhas de contato numeradas para comparar variações e uma galeria em HTML com tudo o que foi gerado.

A versão 2.1 torna o Nano Banana 3 o padrão e dá suporte a tudo o que ele trouxe: PNGs com transparência de verdade, edições restritas a uma máscara, upscaling para 2K, 4K ou 8K, divisão de uma imagem em camadas, SVG em camadas com texto editável, tamanhos exatos em pixels como 1920x1080 e vídeo como entrada. Cada um desses recursos foi testado ao vivo antes do lançamento, e o script calcula o preço das chamadas que devolvem várias imagens (uma divisão em camadas, um upscaling de várias entradas) por todas as imagens devolvidas.

<sub>Não oficial. Sem afiliação com o Google nem aprovação dele. "Nano Banana" e "Gemini" são os nomes que o Google dá aos seus modelos de imagem e à sua API.</sub>

## Veja funcionando

<p align="center">
  <img src="../assets/terminal.png" width="880" alt="Saída do terminal de uma geração: o modelo, um custo estimado de 0,0336 USD, a resposta da API em 17,9 segundos, o caminho do arquivo salvo, a resposta curta do modelo, o ID da interação e um custo real de 0,0426 USD dividido em tokens de imagem, raciocínio, texto e entrada.">
</p>

Essa é uma execução real. A imagem em si, em 1K no modelo padrão, tem estimativa de 0,0336 USD. O custo real depois da chamada soma o raciocínio, a resposta curta em texto do modelo e o prompt, aqui 0,0426 USD, e a saída mostra que a chamada levou 18 segundos.

<a id="gallery"></a>

## Galeria

Além do texto e da captura de tela do terminal, todas as imagens deste README foram feitas com a skill. Todas as pessoas, lugares e objetos nelas são gerados por IA. Os prompts estão em [`assets/prompts`](../assets/prompts).

<p align="center">
  <img src="../assets/gallery/photo-gallery-wall.jpg" width="266" alt="Foto de celular de uma única banana presa a uma parede branca de galeria com fita adesiva prateada, ao lado de um cartão branco em branco, enquanto dois visitantes ao fundo, fora de foco, a observam com seriedade.">
  <img src="../assets/gallery/photo-shopping-cart.jpg" width="266" alt="Foto de celular de uma banana presa com um cinto vermelho na cadeirinha de criança de um carrinho de supermercado.">
  <img src="../assets/gallery/photo-car-seat.jpg" width="266" alt="Foto de celular tirada do banco do motorista de uma banana sentada em pé no banco do passageiro, com o cinto de segurança afivelado sobre ela.">
  <br>
  <sub><b>Fotos no estilo de celular.</b> Uma banana colada com fita na parede de uma galeria, presa com cinto num carrinho de supermercado e com o cinto de segurança afivelado no banco de um carro. Model 2.1, 2K, 3:4, cerca de 5 centavos de dólar cada.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/edit-before-night-flash.jpg" width="372" alt="Uma mulher passa por uma vitrine à noite, iluminada pelo flash forte da câmera, segurando uma banana meio descascada e olhando para a esquerda.">
  <img src="../assets/gallery/edit-after-sunny-day.jpg" width="372" alt="A mesma foto sob a luz forte da tarde e um céu azul: a mesma mulher, a mesma pose, a mesma banana e a mesma vitrine.">
  <br>
  <sub><b>Edição com <code>--image</code>.</b> Uma foto noturna com flash virou uma tarde ensolarada. Tudo, exceto a luz, continuou igual. Model 2.1, 1K, cerca de 3 centavos de dólar.</sub>
</p>

<p align="center">
  <img src="../assets/gallery/graphic-infographic.jpg" width="760" alt="Um infográfico intitulado Anatomy of a banana: uma banana brilhante sobre fundo escuro, com quatro rótulos apontando para Stem, Peel, Fruit e Tip.">
  <br>
  <img src="../assets/gallery/graphic-poster.jpg" width="300" alt="Um pôster de viagem retrô com os textos BANANA ISLAND e Visit the sunny side, com uma ilha em forma de banana, palmeiras e um veleiro ao pôr do sol.">
  <img src="../assets/gallery/graphic-vector.jpg" width="375" alt="Uma ilustração vetorial plana de uma banana feita de formas geométricas em amarelo e âmbar sobre um fundo azul-petróleo suave.">
  <br>
  <sub><b>Gráficos.</b> Um infográfico e um pôster de texto no Model Pro (2K, cerca de 13 centavos de dólar cada) e uma ilustração vetorial plana no Model 2.1 (2K, cerca de 5 centavos de dólar).</sub>
</p>

<p align="center">
  <img src="../assets/gallery/mascot-hammock.jpg" width="372" alt="O mascote banana 3D brilhante, de óculos escuros, relaxando numa rede entre duas palmeiras numa praia tropical.">
  <img src="../assets/gallery/mascot-surf.jpg" width="372" alt="O mascote banana 3D brilhante surfando numa pequena prancha sobre uma onda turquesa, com os braços abertos para manter o equilíbrio.">
  <br>
  <sub><b>O mesmo mascote em novas cenas</b> com <code>--follow-up</code>. Model 2.1, 1K, cerca de 3 centavos de dólar cada.</sub>
</p>

<a id="install"></a>

## Instalação

Claude Code, pelo marketplace de plugins:

```
/plugin marketplace add jakubcurik/nano-banana
/plugin install nano-banana@nano-banana
```

Qualquer agente que leia skills em `SKILL.md`, com o [`npx skills`](https://github.com/vercel-labs/skills):

```bash
npx skills add jakubcurik/nano-banana
```

Ou copie `skills/nano-banana/` manualmente para a pasta de skills do seu agente, por exemplo `~/.claude/skills/` no Claude Code ou `~/.agents/skills/` no Codex, no Gemini CLI e no Cursor.

Você também precisa de:

- [`uv`](https://docs.astral.sh/uv/), que baixa o `google-genai` e o Python 3.11+ sozinho. Sem ele, instale o Python 3.11+ e rode `pip install "google-genai>=3.8,<4"`.
- Uma chave da Gemini API do [Google AI Studio](https://aistudio.google.com/apikey), com o faturamento ativado. Os modelos de imagem não têm nível gratuito.

Passe a chave ao script por variável de ambiente ou salve-a uma vez fora de qualquer repositório:

```bash
export GEMINI_API_KEY="your-key"
# or
mkdir -p ~/.config/nano-banana && printf '%s' "your-key" > ~/.config/nano-banana/api-key
```

<a id="quick-start"></a>

## Início rápido

Peça ao seu agente: "faça uma imagem de destaque para o site da minha cafeteria, 16:9", "tire o carro desta foto", "combine estas duas fotos". A skill é acionada sozinha. Ela pergunta para que serve a imagem, escreve o prompt, informa o preço quando ele não é trivial, executa o script e confere o resultado.

Você também pode chamar o script diretamente:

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

As imagens vão para `.cache/nano-banana/`, cada uma ao lado de um arquivo `.txt` com o prompt, as opções, o ID da interação, a duração da chamada e o custo. A pasta ganha o próprio `.gitignore`, então nada dela vai parar no git. Toda execução termina mostrando quanto você gastou hoje e neste mês.

Um job em lote espera no máximo 8 minutos (`--wait`); depois o script termina e diz como buscar o resultado. `--batch-result` salva as imagens quando o job termina; rodar de novo não duplica os arquivos.

<details>
<summary>Todas as opções</summary>

| Opção | Significado |
|---|---|
| `-m 3 / 2.1 / 2 / pro / lite` | modelo, padrão `3` ou o do kit de marca |
| `-s 1K / 2K / 4K / 8K` | resolução, padrão `1K` ou a do kit de marca (8K só no modelo `3`, 512 só no modelo `2`); no modelo `3`, também um tamanho exato como `1920x1080` |
| `-a 16:9` | proporção: 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9; também 1:4, 4:1, 1:8, 8:1 no 3, no 2.1 e no 2 |
| `-i photo.jpg` | imagem de entrada para editar ou como referência, repetível, no máximo 14 |
| `-t minimal / medium / high` | nível de raciocínio, depende do modelo |
| `--background transparent / opaque / auto` | modelo 3: um PNG com canal alfa de verdade, ou um fundo forçado |
| `--mask mask.png` | modelo 3: muda só a área branca de uma máscara PNG binária na primeira imagem `-i` |
| `--upscale` | modelo 3: amplia as imagens `-i` ou o resultado do `--follow-up` para 2K, 4K ou 8K, mantendo a imagem |
| `--layers [N]` | modelo 3: divide uma imagem em 3-6 camadas PNG, primeiro o fundo preenchido |
| `--svg` | modelo 3: um SVG em camadas com texto editável, mais uma prévia em PNG |
| `--video FILE or URL` | um arquivo de vídeo ou link do YouTube como entrada (modelos 3, 2.1, 2, lite) |
| `--search` | embasamento com a Pesquisa Google, incluindo busca de imagens (não no `lite`) |
| `--follow-up [IMAGE or ID]` | continua a partir do último resultado, de uma imagem escolhida (o `.txt` dela guarda o ID) ou de uma interação específica |
| `-n 4` | número de chamadas, cada uma cobrada separadamente |
| `-o folder` | pasta de saída |
| `--name hero` | início do nome do arquivo em vez do começo do prompt |
| `--format png / jpeg` | formato do arquivo; o modelo 3 devolve os dois, 2.1, 2 e lite só JPEG, então `png` é recusado neles |
| `--prompt-file file` | lê o prompt de um arquivo |
| `--no-store` | pede ao Google que não guarde a interação (isso desativa as continuações dela) |
| `--delete IMAGE or ID` | apaga uma interação guardada no Google |
| `--batch` | metade do preço, até 24 h (modelos 3, 2.1 e lite; só geração simples e edições) |
| `--wait 8` | minutos de espera por um job em lote antes de sair; `0` só envia |
| `--batch-result [JOB]` | busca um job em lote; por padrão, o último enviado para a pasta de saída |
| `--estimate` | mostra a estimativa de preço e para |
| `--max-cost 0.50` | para antes da chamada quando a estimativa passa desse valor em USD |
| `--daily-limit 2` | para antes da chamada quando o gasto de hoje somado à estimativa passa desse valor em USD (desligado por padrão) |
| `--no-brand` | ignora o `.nano-banana.json` do projeto nesta execução |
| `--currency CZK` | mostra também os preços nessa moeda (cotação do Banco Nacional Tcheco, guardada em cache por 12 horas) |

`--currency`, `--max-cost` e `--daily-limit` também podem vir de `NANO_BANANA_CURRENCY`, `NANO_BANANA_MAX_COST` e `NANO_BANANA_DAILY_LIMIT`, ou de `~/.config/nano-banana/config.json` (`{"currency": "EUR", "max_cost": 1, "daily_limit": 3}`). A linha de comando vence, depois o ambiente, depois o arquivo.

`--currency` aceita os códigos da tabela diária do Banco Nacional Tcheco: AUD, BRL, CAD, CHF, CNY, CZK, DKK, EUR, GBP, HKD, HUF, IDR, ILS, INR, ISK, JPY, KRW, MXN, MYR, NOK, NZD, PHP, PLN, RON, SEK, SGD, THB, TRY, USD, XDR, ZAR. Sem rede, o script usa a última tabela guardada em cache ou mostra só USD.

`finish.py` aceita `--size WxH` (preenche e recorta; `--keep` escolhe a parte que fica), `--format webp / avif / jpeg / png`, `--quality`, `--transparent [COLOR]`, `--preset icons / og`, `--background` (preenchimento para o ícone Apple touch e para JPEG), `--grid` (várias entradas; imagens transparentes sobre um fundo xadrez), `--mark X,Y,W,H`, `--mask-area X,Y,W,H` (uma máscara para o `--mask`) e `--lock`.

`gallery.py [FOLDER] [-o page.html] [--open]` gera a galeria em HTML, por padrão `index.html` em `.cache/nano-banana`.

</details>

<a id="how-it-works"></a>

## Como funciona

O skill faz o agente trabalhar numa ordem fixa. Primeiro ele deduz para que serve a imagem a partir do seu pedido e do seu projeto, e só pergunta o que falta. Se ela precisa mostrar uma espécie, um produto ou um lugar reais, ele busca duas ou três fotos de referência e pede que você as confirme. Depois escreve o prompt em inglês e estima o preço. Acima de 0,50 USD, ou acima do seu limite diário, o próprio script se recusa a rodar, e o agente só aumenta o limite quando você concorda; ele também pergunta antes de mais de quatro imagens. Depois de gerar, olha o resultado (várias variações numa única folha numerada), corrige detalhes com um follow-up em vez de recomeçar do zero e pode recortar e converter a imagem para a página onde ela vai ficar.

O fluxo completo está no [`SKILL.md`](../skills/nano-banana/SKILL.md). Modelos de prompt, modelos de edição e uma lista de erros comuns estão em [`references/prompting.md`](../skills/nano-banana/references/prompting.md).

<a id="for-a-whole-project"></a>

## Para um projeto inteiro

Quando um site ou um app precisa de mais de uma imagem, a skill mantém todas juntas. Os detalhes estão em [`references/project-workflow.md`](../skills/nano-banana/references/project-workflow.md).

- **Kit de marca.** Um `.nano-banana.json` no projeto guarda o estilo, a paleta, as regras de consistência, as imagens de referência aprovadas e o modelo, o tamanho e a proporção padrão. O agente escreve o estilo em todo prompt; o script usa os padrões. Um kit não pode mudar os seus limites de gasto, então um repositório clonado não consegue aumentá-los.
- **Lockfile de assets.** `finish.py --lock` registra cada asset finalizado em `nano-banana.lock.json`: o prompt, o modelo e as opções, as etapas de acabamento, o custo da imagem de origem e um checksum, só com caminhos relativos ao projeto. Qualquer pessoa da equipe vê como uma imagem foi feita e pode gerá-la de novo depois de um rebranding.
- **Placeholders.** Marque imagens no código (`data-nano-banana="..."` ou um comentário `@nano-banana: ...`), e o agente lista todas com o preço total, espera um único sinal verde, gera e finaliza as imagens e preenche `src`, `width`, `height` e `alt`.
- **Ícones e imagens para redes sociais.** `--preset icons` cria o favicon.ico, o ícone Apple touch e os ícones de PWA a partir de uma única imagem quadrada e mostra as linhas de HTML e do manifest; `--preset og` cria a imagem de compartilhamento de 1200 x 630.
- **Galeria.** `gallery.py` transforma a pasta de saída numa única página HTML com busca, filtros, a linhagem dos follow-ups e botões de copiar. Ela não carrega nada da internet.
- **Gastos.** Toda chamada cobrada entra num registro na sua máquina, fora de todos os projetos. Ele alimenta os totais diário e mensal e o `--daily-limit`, conta as chamadas com embasamento na pesquisa contra os 5.000 gratuitos por mês e nunca conta um job em lote duas vezes.

<a id="models-and-prices"></a>

## Modelos e preços

Valores de 9 de dezembro de 2026, em USD por imagem. Os tokens de raciocínio e de entrada são cobrados à parte, em geral menos de um centavo por imagem (mais nas divisões em camadas e no SVG, que raciocinam por mais tempo).

| Modelo | Melhor para | 1K | 2K | 4K | 8K |
|---|---|---|---|---|---|
| `3` (`gemini-nano-banana-3`) | quase tudo: edições precisas, transparência, máscaras, camadas, SVG, upscaling | 0,034 | 0,050 | 0,113 | 0,340 |
| `2.1` (`gemini-nano-banana-2.1`) | o padrão anterior; mudanças de estilo | 0,034 | 0,050 | 0,113 | n/a |
| `2` (`gemini-3.1-flash-image`) | 512 px; descontinuado pelo Google, ainda sem data de encerramento | 0,067 | 0,101 | 0,151 | n/a |
| `pro` (`gemini-3-pro-image`) | os prompts mais difíceis, texto dentro de cenas fotografadas | 0,134 | 0,134 | 0,240 | n/a |
| `lite` (`gemini-3.1-flash-lite-image`) | muitas imagens simples, só 1K, sem busca | 0,034 | n/a | n/a | n/a |

Uma divisão em camadas cobra cada camada como uma imagem (5 camadas em 1K saíram por 0,22 USD com o raciocínio), o `--svg` cobra o SVG e a prévia como duas imagens, e o `--upscale` cobra uma imagem por entrada, na faixa de resolução que ela atinge.

Os preços e os dados dos modelos ficam em [`models.json`](../skills/nano-banana/scripts/models.json), o único arquivo de onde o script lê os preços quando o Google muda a [tabela de preços](https://aistudio.google.com/docs/pricing); um teste falha se as tabelas daqui e do `SKILL.md` deixarem de bater com ele. O `--search` é cobrado à parte: 5.000 prompts com embasamento por mês são gratuitos, depois disso são 14 USD por 1.000 consultas de pesquisa.

## Bom saber

- O Google guarda as interações para que as continuações funcionem: 55 dias em projetos pagos, 1 dia no nível gratuito. Use `--no-store` para fotos sensíveis, ou apague uma interação depois com `--delete`.
- Toda imagem gerada leva uma marca d'água invisível SynthID e Content Credentials C2PA.
- O modelo inventa detalhes. Quando uma imagem precisa corresponder a uma espécie, um produto ou um prédio reais, passe 2-3 fotos de referência com `-i`. O fluxo da skill insiste nisso.
- Depois de um erro, o script diz se é seguro tentar de novo. Uma requisição recusada (4xx, como uma opção errada, uma chave ausente ou uma cota esgotada) não foi cobrada. Um erro do servidor ou um timeout pode ter sido, por isso o script nunca tenta de novo por conta própria.
- Nos testes reais no modelo 3, uma imagem 1K, uma edição ou um upscaling para 2K levaram 11-14 segundos, um upscaling para 8K levou 33, um SVG 47 e uma divisão em camadas 70. Um agente cuja chamada de shell estoura o tempo perde uma imagem já paga, por isso o skill diz a ele para reservar tempo suficiente ou rodar jobs longos em segundo plano; o próprio script espera até 10 minutos por uma chamada.
- O modelo 3 devolve transparência de verdade com `--background transparent`. Os modelos 2.1, 2 e lite não conseguem: entregam JPEG e, quando você pede transparência, pintam um falso xadrez. Neles, peça um fundo liso e recorte com `finish.py --transparent`, que remove uma cor chapada; sombras suaves e degradês ficam.
- No teste, um SVG feito com `--svg` carregava as fontes do Google Fonts. Hospede as fontes você mesmo antes de colocar o arquivo num site.
- Se você publicar uma saída feita com `--search`, o Google exige que as sugestões de pesquisa sejam exibidas. O script as salva ao lado da imagem.
- Para editar uma coisa numa foto no modelo 3, crie uma máscara com `finish.py --mask-area` e passe-a com `--mask`. Num teste, um croissant virou um muffin, e só 1,45% dos pixels fora da máscara mudaram de forma perceptível. Nos outros modelos, `finish.py --mark` desenha uma caixa para o modelo mirar; no 2.1, o modelo sempre removeu a caixa e manteve a edição dentro dela, mas uma vez fez só parte da edição e outra vez não fez nada.

<a id="faq"></a>

## Perguntas frequentes

**O Google tem a própria CLI `gemini-api`. Por que usar esta?**
A CLI faz a chamada, e faz isso bem. Esta skill acrescenta o que fica em volta da chamada. Você pode querer as duas.

| | CLI e skills `gemini-api` do Google | nano-banana |
|---|---|---|
| Estimativa de preço antes, custo real depois | não | sim |
| Execuções caras param até você aumentar o limite | não | sim (`--max-cost`) |
| Gasto de hoje e deste mês, limite diário | não | sim (`--daily-limit`) |
| Diz se uma chamada que falhou pode ter sido cobrada | não | sim |
| Opções conferidas com o modelo | não, a API as rejeita | sim |
| Edições de continuação sem copiar IDs | manual | `--follow-up` |
| Prompt e opções salvos ao lado de cada imagem | não | sim |
| Resultados em lote recuperáveis numa execução posterior | não | `--batch-result` |
| Recorte, conversão e fundo transparente para a web | não | `finish.py` |
| Favicon e ícones de app, imagem Open Graph | não | `--preset icons / og` |
| Estilo do projeto e registro dos assets finalizados | não | kit de marca, `--lock` |
| Guia de prompts e modelos | não | sim |

A CLI está em beta e muda rápido, então confira as duas antes de escolher.

**Funciona fora do Claude Code?**
A skill segue o formato aberto [Agent Skills](https://agentskills.io), então outros agentes que carregam arquivos `SKILL.md` podem usá-la. Eu só testei no Claude Code.

**Os preços mudaram. O que eu edito?**
`skills/nano-banana/scripts/models.json`, e as tabelas do `SKILL.md`, deste README e das traduções. Os testes avisam se alguma ficar para trás.

**Por que ela pede fotos de referência?**
Sem uma, o modelo preenche os detalhes de uma coisa real com a imaginação, e o resultado parece plausível e está errado.

## Contribuindo

Issues e pull requests são bem-vindos, principalmente quando o Google mudar modelos, preços ou a API. Atualize o `models.json` e as tabelas do `SKILL.md` e deste README juntos.

Esta tradução foi feita com a ajuda de IA, e correções são bem-vindas.

Os testes offline não precisam de chave de API nem de rede (os testes do `finish.py` rodam quando o Pillow está instalado e são pulados quando não está):

```bash
python -m unittest discover -s tests
```

## Licença

[MIT](../LICENSE)
