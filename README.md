<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" alt="slopkos. Red words like tapestry, delve and rather than lie in a heap on the floor. Very, really and an exclamation mark are still standing." width="100%">
</picture></p>

**Knocks AI slop out of your writing, and shows the proof for every sign.** The red words lost: AI leans on them. The blue ones are still standing, because people use them more.

Most AI slop lists are somebody's opinion. Here, every word and habit had to fight for its place: 1,685 texts by people against 6,498 by AI. If AI didn't use a sign more than people did, it's not on the list.

```text
$ python slopkos.py post.md
post.md
  KO     line 3: "tapestry"  tapestry: AI 6.3 in 100 texts, people 0.1 (2024-25)
  KO     line 9: "Wrapping up"  wrapping up: AI 27.1 in 100 texts, people 0 (late 2026)
  2 KO, 0 house, 0 on points, 0 to look at
```

## What the fights showed

### The famous words are old news

`delve`, `tapestry` and `robust` didn't show up once in 118 blog posts by late 2026 models. Those models have new habits:

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/new-habits-dark.svg">
  <img src="assets/new-habits-light.svg" alt="Out of 100 blog posts. Bold list labels: AI 60, people 8. Rather than: AI 38, people 4. Wrapping up: AI 27, people 0. Practical: AI 27, people 0. A useful: AI 24, people 0." width="100%">
</picture></p>

How many blog posts in 100 have it. "Bold list labels" means list items that start with a bold label.

### Some signs got blamed for nothing

People use these more than AI does, so slopkos never flags them:

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/acquitted-dark.svg">
  <img src="assets/acquitted-light.svg" alt="Out of 100 texts. Very: AI 16, people 34. Exclamation marks: AI 11, people 28. Really: AI 7, people 19. A lot of: AI 1, people 6. In order to: AI 0.5, people 6." width="100%">
</picture></p>

How many texts in 100 have it.

### The em dash is a draw

AI used it in 26 of 100 texts and people in 24. It depends on the model. GPT-5 mini used it in 63 texts and GPT-4o in fewer than 1.

All the numbers are in [RESULTS.md](RESULTS.md).

## Install

For Claude Code, Codex, Cursor and other agents that read skills:

```bash
npx skills add LexusSRC/slopkos
```

Or as a Claude Code plugin:

```text
/plugin marketplace add LexusSRC/slopkos
/plugin install slopkos@slopkos
```

Then ask for it by name: "run slopkos on my README".

The checker also runs without any AI. It's one Python script with nothing to install:

```bash
python skills/slopkos/scripts/slopkos.py post.md
```

## What it does

1. **Finds slop with proof.** Everyday words only count when several land together, because one `practical` means nothing.
2. **Leaves your voice alone.** Give it things you wrote yourself with `--mine old-post.md`, and it skips the signs that are simply how you write.
3. **Catches made-up facts.** AI likes to invent details to sound human. `--before original.md` lists every number, name, link and quote that wasn't in your version.
4. **Looks at pages too.** The skill has a [short list](skills/slopkos/references/looks.md) of signs that nobody chose how a page looks.

## How often it's wrong

I ran it on 698 matching sets of texts that took no part in the fights, with two AI models it had never met, and on 229 other texts by late 2026 models:

| In 100 texts | At least one KO | A pile-up of everyday words |
|---|---:|---:|
| **People** | **9** | **5** |
| Claude Haiku 4.5 | 63 | 69 |
| GPT-5 mini | 32 | 22 |
| Gemma 2 27B (new to it) | 66 | 39 |
| GPT-4o mini (new to it) | 93 | 61 |
| Late 2026 READMEs | 27 | 7 |
| Late 2026 emails | 14 | 13 |
| Late 2026 stories | 12 | 0 |

**The newest models are the weak spot.** Outside blog posts, most of what they write gets through, so a clean result doesn't mean good writing. The skill has your agent read the text too.

And 9 in 100 texts by people get flagged. **Use it to edit your own writing. Never use it to accuse someone of using AI.** It also won't get you past an AI detector, and doesn't try to.

## How the fights work

- **2024-25:** people wrote 1,595 texts of about 500 words each: articles, news, blogs and fiction. Four AI models were given the start of each one and wrote what came next.
- **Late 2026:** 90 blog posts from before ChatGPT, against 118 posts that newer models wrote from the same titles.
- What counts is how many texts have the sign, so one odd text can't win a fight.
- Every fight runs on two halves of the texts, and a sign has to win both.

Where it falls short:

- The late 2026 round is small, and all of it is blog posts about programming.
- There are no web pages or ads in the texts. The rules for buttons, hype and empty claims rest on taste, and the checker marks them `HOUSE`.
- The fiction by people is old, so some fiction words may only be old-fashioned.
- English only.

## New models, new fights

Slop changes with every model, so the list has to keep fighting. To run it yourself:

```bash
python bench/fetch.py          # gets the texts, about 7 minutes
python bench/fight.py          # every sign fights again
python bench/false_alarms.py   # how often it's wrong
```

Think a sign is missing? Add it to [signs.json](skills/slopkos/scripts/signs.json), run the fights and send a pull request with the result. If it loses, that's worth knowing too.

## Thanks

- [HAP-E 2](https://huggingface.co/datasets/browndw/human-ai-parallel-corpus-2) for the matching texts, from the paper [Do LLMs write like humans?](https://arxiv.org/abs/2410.16107)
- [Quirón](https://github.com/illien-dev/quiron) for the late 2026 posts. It's a good tool that rewrites from your own notes.
- [Wikipedia's Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) and [The Slop Bible](https://promptplay.io/guides/ai-slop-words-list-by-model) for signs to test.
- The people on dev.to who wrote blog posts the slow way.

None of their texts are in this repo, only the counts.

The banner is set in [Bebas Neue](https://github.com/dharmatype/Bebas-Neue) and the charts in Montserrat, both free under the Open Font License. The code is under the [MIT license](LICENSE).
