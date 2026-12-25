# Overused

> A skill for Claude Code and other AI agents that finds the words AI uses too much in your writing

You give it a README, a blog post, an email or a web page. It lists the words and habits that AI uses far more than people do, with the numbers for each one. Then your agent rewrites those lines and leaves the rest alone.

## What makes this different?

Most lists of AI words are somebody's opinion. This one was tested.

I counted 222 words and habits in 1,685 texts written by people and 6,498 written by AI. A word is only flagged if AI really used it more.

## Getting started

Install it as a skill:

```bash
npx skills add LexusSRC/overused
```

Or as a Claude Code plugin:

```text
/plugin marketplace add LexusSRC/overused
/plugin install overused@overused
```

Then ask your agent:

```text
Run overused on my README
```

### Without an AI agent

The checker is one Python script. It needs Python 3.8 or newer and nothing else. Download this repo, then run:

```bash
python skills/overused/scripts/overused.py post.md
```

It reads `.md`, `.txt` and `.html` files, and it never changes them.

## Example

This sentence:

```text
Wrapping up, the market is a rich tapestry of smells.
```

Gives you this:

```text
OVERUSED line 1: "Wrapping up"  AI 27.1 in 100 texts, people 0 (late 2026)
OVERUSED line 1: "tapestry"  AI 6.3 in 100 texts, people 0.1 (2024-25)
2 overused, 0 style, 0 in a pile-up, 0 to look at
```

## How it works

1. The script checks your text against the list.
2. Your agent reads the text too, because a script can't notice everything.
3. It rewrites only the lines that need it.
4. It compares the new version with your original, so no made-up facts slip in.

Each line in the report starts with one of these:

| Label | What it means |
|---|---|
| `OVERUSED` | AI uses this far more than people do. Rewrite it |
| `STYLE` | A writing rule with no numbers behind it, like a button that says "Submit" |
| `PILE-UP` | Everyday words that AI likes. One is fine, so it only shows up when there are several |
| `LOOK` | It might be fine. Read it and decide |

### Options

| Option | What it does |
|---|---|
| `--mine old-post.md` | Learns how you write, and leaves your own habits alone |
| `--before original.md` | Lists the numbers, names, links and quotes that were added or lost in a rewrite |
| `--record "delve"` | Shows the test results for one word |
| `--fine` | Lists the words people use more than AI does |

## What the test showed

Newer AI models have new habits. `delve`, `tapestry` and `robust` didn't show up once in 118 blog posts by late 2026 models. These did:

| In 100 blog posts | AI | People |
|---|---:|---:|
| List items that start with a bold label | 60 | 8 |
| rather than | 38 | 4 |
| wrapping up | 27 | 0 |
| practical | 27 | 0 |
| a useful | 24 | 0 |

People use some words more than AI does, so these are never flagged:

| In 100 texts | AI | People |
|---|---:|---:|
| very | 16 | 34 |
| Exclamation marks | 11 | 28 |
| really | 7 | 19 |
| a lot of | 1 | 6 |

The long dash is close to a tie. AI used it in 26 of 100 texts, and people in 24.

All the results, and how the test was done, are in [RESULTS.md](RESULTS.md).

## Limits

- **It flags people too.** 9 in 100 texts written by people had at least one overused word. Use it on your own writing, and never to accuse someone of using AI.
- **It misses a lot from the newest models.** It flagged 27 in 100 of their READMEs and 14 in 100 of their emails. A clean result doesn't mean the writing is good.
- **It's weak on marketing copy.** There were no ads or web pages in the test, so a lot of hype gets through.
- **It only works in English.**
- **It won't get text past an AI detector.** That isn't what it's for.

## Project structure

```text
skills/overused/
├── SKILL.md              # What the agent reads
├── references/looks.md   # Signs that a page looks AI-made
└── scripts/
    ├── overused.py       # The checker
    ├── signs.json        # The words and habits it looks for
    └── receipts.json     # The test results for each one
bench/                    # Runs the test again
tests/                    # Checks that the script works
RESULTS.md                # All the results
```

## Contributing

If you think a word is missing, add it to [signs.json](skills/overused/scripts/signs.json) and run the test again. The steps are in [RESULTS.md](RESULTS.md#run-it-yourself). Then send a pull request with the result.

## License

[MIT](LICENSE). The people whose texts and lists made the test possible are thanked in [RESULTS.md](RESULTS.md#thanks).
