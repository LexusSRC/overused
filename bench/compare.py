"""Counts every sign in signs.json in texts by people and in matching texts by AI.

python bench/compare.py          writes receipts.json (the checker reads it) and RESULTS.md

Period "2024-25": 500-word texts. A person wrote each one, and AI models were asked to write the same next 500 words.
Period "late 2026": blog posts from before ChatGPT, and posts AI models wrote from the same titles.

What counts is the share of texts a sign shows up in, not how often it's used, so one odd text can't decide a result.
Every count runs twice, on two halves of the texts. The gap has to show up in both.
"""
import json
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "overused" / "scripts"
DATA = Path(__file__).resolve().parent / "data"
sys.path.insert(0, str(SCRIPTS))
import overused  # noqa: E402

PERIODS = ("2024-25", "late 2026")
NAMES = {"claude-haiku-4.5": "Claude Haiku 4.5", "gpt-5-mini": "GPT-5 mini", "gpt-4o": "GPT-4o", "llama-3-70b": "Llama 3 70B",
         "test-opus55": "Claude Opus 5.5", "test-sonnet55": "Claude Sonnet 5.5", "test-fable52": "Claude Fable 5.2", "test-gpt61": "GPT-6.1",
         "test-terra": "GPT-6.1 Terra", "train-2026-11": "a mix of Claude 5.5 models and GPT-6.1"}


def load(period):
    """{writer: {text id: text}}. The id says which texts belong together."""
    out = {}
    if period == PERIODS[0]:
        for doc, by in json.loads((DATA / "pairs.json").read_text(encoding="utf-8")).items():
            if doc.split("_")[0] in ("acad", "blog", "news", "fic"):
                for who, text in by.items():
                    out.setdefault(NAMES.get(who, who), {})[doc] = text
        return out
    people = json.loads((DATA / "posts-human.json").read_text(encoding="utf-8"))
    out["human"] = {i: overused.plain(p["text"]) for i, p in people.items() if p["date"] < "2022-11-30"}
    for path, text in json.loads((DATA / "posts-ai.json").read_text(encoding="utf-8")).items():
        m = re.search(r"/blog/([^/]+)/.*-(\d+)\.\w+$", path)
        if m and m.group(2) in out["human"]:
            out.setdefault(NAMES.get(m.group(1), m.group(1)), {})[m.group(2) + "@" + path] = overused.plain(text)
    return out


def half(doc):
    return sum(map(ord, doc.split("@")[0])) % 2


def count(job):
    period, who = job
    texts = load(period)[who]
    signs = overused.load_signs()
    seen = {s["name"]: [0, 0] for s in signs}
    size = [0, 0]
    for doc, text in texts.items():
        h = half(doc)
        size[h] += 1
        for s in signs:
            seen[s["name"]][h] += bool(s["re"].search(text))
    return period, who, size, seen


def chance(a, n, b, m):
    """How likely a gap this big is by luck alone (two-sided z test on two shares)."""
    p = (a + b) / (n + m)
    if p in (0, 1):
        return 1.0
    z = abs(a / n - b / m) / math.sqrt(p * (1 - p) * (1 / n + 1 / m))
    return math.erfc(z / math.sqrt(2))


def judge(human, ai, small, everyday):
    """human and ai: [(texts with the sign, texts), ...] for the two halves.
    everyday: how many in 100 human texts use the sign in the big period. An overused sign has to be rare there."""
    (a, n), (b, m) = [tuple(map(sum, zip(*x))) for x in (ai, human)]
    ratio = [((x + .5) / (n_ + 1)) / ((y + .5) / (m_ + 1)) for (x, n_), (y, m_) in zip(ai, human)]
    luck = chance(a, n, b, m)
    if a + b < (8 if small else 25):
        return "no show"
    if luck > .001:
        return "draw"
    if min(ratio) >= (3 if small else 4) and b / m <= .02 and everyday <= .5:
        return "overused"
    if min(ratio) >= 1.7 and b / m <= .25:  # a habit that a quarter of people share says nothing
        return "common"
    if max(ratio) <= .8:
        return "fine"
    return "draw"


def main():
    jobs = [(a, w) for a in PERIODS for w in load(a)]
    with ProcessPoolExecutor(6) as pool:
        got = list(pool.map(count, jobs))
    receipts, totals = {}, {}
    for period in PERIODS:
        rows = {w: (size, seen) for a, w, size, seen in got if a == period}
        hs, hseen = rows.pop("human")
        totals[period] = {"human": sum(hs), "ai": sum(sum(s) for s, _ in rows.values()), "writers": {w: sum(s) for w, (s, _) in rows.items()}}
        for name in hseen:
            ai = [(sum(seen[name][h] for _, seen in rows.values()), sum(s[h] for s, _ in rows.values())) for h in (0, 1)]
            human = [(hseen[name][h], hs[h]) for h in (0, 1)]
            pct = lambda pairs: round(100 * sum(x for x, _ in pairs) / sum(n for _, n in pairs), 1)
            everyday = receipts[name][PERIODS[0]]["human"] if name in receipts else pct(human)
            receipts.setdefault(name, {})[period] = {
                "human": pct(human), "ai": pct(ai), "verdict": judge(human, ai, period != PERIODS[0], everyday),
                "writers": {w: round(100 * sum(seen[name]) / sum(s), 1) for w, (s, seen) in rows.items()}}
    (SCRIPTS / "receipts.json").write_text(json.dumps({"texts": totals, "signs": receipts}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "RESULTS.md").write_text(report(receipts, totals), encoding="utf-8", newline="\n")
    return receipts, totals


HOW = """## How the test works

- **2024-25:** people wrote 1,595 texts of about 500 words each: articles, news, blogs and fiction. Four AI models got the start of each one and wrote what came next.
- **Late 2026:** 90 blog posts from before ChatGPT, against 118 posts that newer models wrote from the same titles.
- It counts how many texts have a sign, so one odd text can't decide a result.
- Every count runs on two halves of the texts, and the gap has to show up in both.

Where it falls short:

- The late 2026 part is small, and all of it is blog posts about programming.
- There are no web pages or ads in the texts. The rules for buttons, hype and empty claims rest on taste, and the checker marks them `STYLE`.
- The fiction by people is old, so some fiction words may only be old-fashioned.
- English only.

## How often it's wrong

Tried on 698 matching sets of texts that weren't used to pick the signs, with two AI models it had never seen, and on 229 other texts by late 2026 models. This table comes from `python bench/false_alarms.py`.

| In 100 texts | At least one overused word | A pile-up of everyday words |
|---|---:|---:|
| **People** | **9** | **5** |
| Claude Haiku 4.5 | 63 | 69 |
| GPT-5 mini | 32 | 22 |
| Gemma 2 27B (never seen before) | 66 | 39 |
| GPT-4o mini (never seen before) | 93 | 61 |
| Late 2026 READMEs | 27 | 7 |
| Late 2026 emails | 14 | 13 |
| Late 2026 stories | 12 | 0 |

## Run it yourself

```bash
python bench/fetch.py          # gets the texts, about 7 minutes
python bench/compare.py        # counts every sign again
python bench/false_alarms.py   # how often it's wrong
```""".split("\n")
THANKS = """## Thanks

- [HAP-E 2](https://huggingface.co/datasets/browndw/human-ai-parallel-corpus-2) for the matching texts, from the paper [Do LLMs write like humans?](https://arxiv.org/abs/2410.16107)
- [Quirón](https://github.com/illien-dev/quiron) for the late 2026 posts. It rewrites from your own notes.
- [Wikipedia's Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) and [The Slop Bible](https://promptplay.io/guides/ai-slop-words-list-by-model) for signs to test.
- The people on dev.to who wrote blog posts the slow way.

None of their texts are in this repo, only the counts.""".split("\n")


def report(receipts, totals):
    said = {"overused": "Overused by AI", "common": "Everyday words AI leans on", "fine": "Not a sign of AI"}
    note = {"overused": "AI uses these far more than people do, and people rarely use them at all. The checker flags each one.",
            "common": "AI uses these more, but so do plenty of people. One is fine. The checker only speaks up when several land together.",
            "fine": "People use these more than AI does. The checker never flags them."}
    out = ["# Results", "", "Made by `python bench/compare.py`. Don't edit it by hand.", "",
           "Each number is how many texts in 100 have the sign at least once.", "", *HOW, ""]
    for period in reversed(PERIODS):
        t = totals[period]
        out += [f"## {period}", "", f"{t['human']:,} texts by people and {t['ai']:,} by AI: " + ", ".join(f"{w} ({n:,})" for w, n in t["writers"].items()) + ".", ""]
        for verdict in said:
            rows = sorted(((n, r[period]) for n, r in receipts.items() if r[period]["verdict"] == verdict), key=lambda x: -abs(x[1]["ai"] - x[1]["human"]))
            out += [f"### {said[verdict]}", "", note[verdict], "", "| Sign | AI | People |", "|---|---:|---:|"]
            out += [f"| {n} | {r['ai']:g} | {r['human']:g} |" for n, r in rows] + [""]
    rest = sorted(n for n, r in receipts.items() if all(a["verdict"] in ("draw", "no show") for a in r.values()))
    out += ["## No clear answer", "", "Too close to call, or too rare to judge. Some of these are famous AI signs. The checker leaves them alone.", "",
            "; ".join(f"{n} (AI {receipts[n][PERIODS[0]]['ai']:g}, people {receipts[n][PERIODS[0]]['human']:g})" for n in rest) + ". Numbers are from 2024-25.", "", *THANKS, ""]
    return "\n".join(out)


if __name__ == "__main__":
    receipts, totals = main()
    print(json.dumps(totals))
    for period in PERIODS:
        for v in ("overused", "common", "fine"):
            hit = sorted((r[period] | {"n": n} for n, r in receipts.items() if r[period]["verdict"] == v), key=lambda r: -abs(r["ai"] - r["human"]))
            print(f"\n{period} / {v} ({len(hit)}): " + "; ".join(f"{r['n']} {r['ai']}/{r['human']}" for r in hit))
