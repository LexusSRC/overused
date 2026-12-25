"""overused: finds words and habits AI overuses, and shows the proof for each one.

python overused.py page.html post.md            check .html, .md or .txt files
python overused.py -                            check text piped in
python overused.py post.md --mine old1.md ...   leave alone what you already do in your own writing
python overused.py new.md --before old.md       after a rewrite: were any facts added or lost?
python overused.py --record "delve"             show how one sign did against people and AI
python overused.py --fine                       signs people blame on AI that people use more

OVERUSED  AI uses this far more than people do. Rewrite it.
STYLE     a writing rule with no numbers behind it, like a button that says "Submit". Rewrite it.
PILE-UP   a normal word AI leans on. Only shown when several turn up together.
LOOK      might be fine. Read it and decide.

It only reads, it never changes a file. It can't tell you who wrote something, so never use it to accuse anyone.
Ends with code 2 if something is OVERUSED, breaks a STYLE rule or is a new fact, 1 if a file can't be read, otherwise 0.
"""
import argparse
import json
import re
import statistics
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
PERIODS = ("late 2026", "2024-25")  # newest first

# Style rules. The test texts have no web pages or app screens, so these rest on taste.
HYPE = r"""\b(?:seamless(?:ly)?|effortless(?:ly)?|unleash(?:es|ing)?|supercharg(?:e|es|ed|ing)|revolutioni[sz](?:e|es|ed|ing)|game[- ]chang(?:er|ing)
|next[- ]level|next[- ]gen(?:eration)?|cutting[- ]edge|synerg(?:y|ies)|peace of mind|hassle[- ]free|take your [\w ]{1,25} to the next level
|we(?:['’]re| are) (?:thrilled|excited|delighted) to|look no further|say goodbye to|without further ado|in today['’]s (?:[\w-]+ ){0,3}(?:world|age|era|landscape|market)
|let['’]s (?:dive in|break (?:it|this) down|unpack)|great question|i hope this helps)\b"""
CLAIMS = r"""\b(?:(?:experts|critics|observers|analysts) (?:agree|say|argue|believe)|industry[- ]leading|world[- ]class|best[- ]in[- ]class
|unparalleled|unmatched|second to none|award[- ]winning|trusted by (?:thousands|millions|teams)|loved by|thousands of (?:happy )?(?:users|customers|teams))\b"""
# Bad news that hides what happened.
BAD_NEWS = r"\b(?:oops|whoops|uh[- ]oh|oh no)\b|something went wrong|an (?:unexpected )?error (?:has )?occurred|invalid input|are you sure\??"
# Buttons that could be on any site.
BUTTONS = {"get started", "learn more", "submit", "click here", "explore", "discover more", "discover", "read more", "find out more",
           "start now", "try it now", "ok", "okay", "yes", "no", "continue", "go", "here"}

# A pile-up of everyday words. Five in 500 words is where people and AI part ways (see RESULTS.md).
CLUSTER = 4
CLUSTER_PER_1000 = 10

SMALL = set("a an the and or but to of in on at for with by from up so if as is are was be been do does did don't doesn't not no can will just".split())
SAME = {"us": "we", "our": "we", "me": "i", "my": "i", "your": "you", "yours": "you", "them": "they", "their": "they"}
BLOCKS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "div", "section", "article", "main", "header", "footer", "nav", "td", "th", "dt", "dd",
          "label", "legend", "option", "figcaption", "blockquote", "title", "br", "tr", "ul", "ol", "form", "aside", "dialog", "summary"}
SKIP = {"script", "style", "svg", "code", "pre", "s", "del", "template", "noscript"}

def one_line(pattern):
    return re.sub(r"\s*\n\s*", "", pattern)


class Page(HTMLParser):
    """Collects (line, kind, text). Kind is "text" or "button"."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.found, self.buf, self.line, self.skip, self.button = [], [], None, 0, 0

    def flush(self, kind="text"):
        text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        if text:
            self.found.append((self.line or self.getpos()[0], kind, text))
        self.buf, self.line = [], None

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in SKIP:
            self.skip += 1
        if self.skip:
            return
        line = self.getpos()[0]
        for key in ("alt", "aria-label", "placeholder"):
            if a.get(key):
                self.found.append((line, "text", a[key]))
        if tag == "meta" and a.get("name") == "description":
            self.found.append((line, "text", a.get("content", "")))
        if tag == "input" and a.get("type") in ("submit", "button") and a.get("value"):
            self.found.append((line, "button", a["value"]))
        if tag == "button" or a.get("role") == "button":
            self.flush()
            self.button += tag == "button"
        elif tag in BLOCKS:
            self.flush()

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif self.skip:
            return
        elif tag == "button":
            self.flush("button")
            self.button = max(0, self.button - 1)
        elif tag in BLOCKS and not self.button:
            self.flush()

    def handle_data(self, data):
        if self.skip:
            return
        if data.strip() and self.line is None:
            self.line = self.getpos()[0]
        self.buf.append(data)

    def close(self):
        super().close()
        self.flush()


def sentences(text):
    parts = re.split(r"(?<=[.!?])[\"'”’)]*\s+(?=[\"'“‘(]?[A-Z0-9])", text)
    return [p.strip() for p in parts if re.search(r"\w", p)]


def words(s):
    return re.findall(r"[a-z0-9]+(?:['’][a-z]+)?", s.lower())


def key_words(s):
    out = []
    for w in words(s):
        w = SAME.get(w, w)
        if w not in SMALL:
            out.append(w[:-1] if len(w) > 3 and w.endswith("s") else w)
    return out


def flips(a, b):
    """True when two words both sentences share come back in the opposite order."""
    a, b = key_words(a), key_words(b)
    if not (2 <= len(a) <= 8 and 2 <= len(b) <= 8):
        return False
    both = [w for w in dict.fromkeys(a) if w in b]
    # "you" and "we" alone turn up everywhere, so at least one shared word has to be a real one
    return any(b.index(x) > b.index(y) and not {x, y} <= {"you", "we", "i", "they", "it"}
               for i, x in enumerate(both) for y in both[i + 1:])


def load_signs():
    signs = json.loads((HERE / "signs.json").read_text(encoding="utf-8"))
    for s in signs:
        if s["kind"] == "shape":
            s["re"] = re.compile(s["pattern"])
        else:  # a phrase can run over a line break
            s["re"] = re.compile(s["pattern"].replace(" ", r"\s"), re.I)
    return signs


def load_receipts():
    path = HERE / "receipts.json"
    return json.loads(path.read_text(encoding="utf-8"))["signs"] if path.exists() else {}


def plain(raw):
    """Markdown without the code, link addresses and frontmatter. Line numbers stay the same."""
    blank = lambda m: "\n" * m.group().count("\n")
    raw = raw.replace("\r\n", "\n")
    raw = re.sub(r"\A---\n.*?\n---\n", blank, raw, flags=re.S)
    raw = re.sub(r"```.*?(?:```|\Z)|~~~.*?~~~|<!--.*?-->|\{%.*?%\}", blank, raw, flags=re.S)
    raw = re.sub(r"`[^`\n]+`", "CODE", raw)
    raw = re.sub(r"!\[[^\]\n]*\]\([^)\n]*\)|~~[^~\n]*~~", "", raw)
    raw = re.sub(r"\[([^\]\n]*)\]\([^)\n]*\)", r"\1", raw)
    return re.sub(r"</?[a-zA-Z][^<>]*>", blank, raw)  # HTML tags inside markdown


def pieces_of(text):
    """Paragraphs, headings and list items as (line, kind, text)."""
    out, buf, start = [], [], 0
    for n, line in enumerate(text.split("\n") + [""], 1):
        item = re.match(r"\s*(?:[-*+]|\d+\.|#+|>|\|)\s", line)
        if (not line.strip() or item) and buf:
            out.append((start, "text", re.sub(r"\s+", " ", " ".join(buf)).strip()))
            buf = []
        if line.strip():
            start = start if buf else n
            buf.append(re.sub(r"^\s*(?:[-*+]|\d+\.|#+|>)\s+|\*\*|__", "", line))
    return out


def read(name):
    """Returns (pieces, [(line, text), ...]). The second part keeps the layout, for signs like bold labels."""
    if name == "-":
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    else:
        if Path(name).suffix.lower() not in (".html", ".htm", ".md", ".txt"):
            raise ValueError("only .html, .md and .txt files. For an app, save the words on the screen to a .txt file")
        raw = Path(name).read_text(encoding="utf-8", errors="replace")
    if name.lower().endswith((".html", ".htm")):
        page = Page()
        page.feed(raw)
        page.close()
        return page.found, [(line, text) for line, _, text in page.found]
    text = plain(raw)
    return pieces_of(text), [(1, text)]


def proof(receipt):
    """The period where a sign did best, as (verdict, sentence)."""
    order = {"overused": 0, "common": 1, "fine": 2, "draw": 3, "no show": 4}
    period = min((a for a in PERIODS if a in receipt), key=lambda a: order[receipt[a]["verdict"]])
    r = receipt[period]
    return r["verdict"], f"AI {r['ai']:g} in 100 texts, people {r['human']:g} ({period})"


def check(pieces, layout, mine=()):
    hits, points = set(), {}
    receipts = load_receipts()

    def add(level, line, why, text):
        text = re.sub(r"\s+", " ", text).strip(" ,")
        hits.add((line, level, why, text if len(text) <= 90 else text[:87] + "..."))

    for s in load_signs():
        verdict, why = proof(receipts[s["name"]]) if s["name"] in receipts else ("draw", "")
        if s["name"] in mine or verdict not in ("overused", "common"):
            continue
        for first, text in layout:
            for m in s["re"].finditer(text):
                line = first + text.count("\n", 0, m.start() + len(m.group()) - len(m.group().lstrip()))
                if verdict == "overused":
                    same = s["name"] == re.sub(r"\s+", " ", m.group()).strip(" ,").lower()  # no need to say the word twice
                    add("OVERUSED", line, why if same else f"{s['name']}: {why}", m.group())
                else:
                    points.setdefault(s["name"], [why, line, 0])[2] += 1

    for line, kind, text in pieces:
        for pattern, why in ((HYPE, "hype or filler"), (CLAIMS, "a claim with nothing behind it"), (BAD_NEWS, "say what happened and what to do next")):
            for m in re.finditer(one_line(pattern), text, re.I):
                add("STYLE", line, why, m.group())
        if kind == "button":
            label = text.strip(" .!→>»")
            if label.lower() in BUTTONS:
                add("STYLE", line, "this button could be on any site", text)
            continue
        parts, run = sentences(text), []
        for s in parts + [""]:
            if s and len(words(s)) <= 4 and s[-1] in ".!?":
                run.append(s)
                continue
            if len(run) >= 3:
                add("LOOK", line, "string of tiny sentences (people do this as often as AI)", " ".join(run))
            run = []
        for a, b in zip(parts, parts[1:]):
            if flips(a, b):
                add("LOOK", line, "sentence that flips itself around (people do this as often as AI)", f"{a} {b}")
        if len(parts) >= 5 and statistics.pstdev([len(words(s)) for s in parts]) < 2:
            add("LOOK", line, f"{len(parts)} sentences in a row are about the same length", parts[0])
    seen = {}
    for line, kind, text in pieces:
        k = " ".join(words(text))
        if kind == "text" and k.count(" ") >= 5:
            if seen.setdefault(k, line) != line:
                add("LOOK", line, f"same words as line {seen[k]}", text)

    # one phrase found twice counts once, and OVERUSED beats STYLE
    rank = {"OVERUSED": 0, "STYLE": 1, "LOOK": 2}
    kept = [h for h in hits if not any(o != h and o[0] == h[0] and h[3] in o[3] and (rank[o[1]], -len(o[3])) < (rank[h[1]], -len(h[3])) for o in hits)]
    total = sum(len(words(t)) for _, _, t in pieces)
    if len(points) < max(CLUSTER, total / 1000 * CLUSTER_PER_1000):
        points = {}
    return sorted(kept, key=lambda h: (rank[h[1]], h[0], h[2])), points


def own_signs(names):
    """Signs that turn up at least twice in your own writing. They're your voice, so they're left alone."""
    count = {}
    for name in names:
        _, layout = read(name)
        for s in load_signs():
            count[s["name"]] = count.get(s["name"], 0) + sum(len(s["re"].findall(t)) for _, t in layout)
    return {n for n, c in count.items() if c >= 2}


def facts(name):
    """Numbers, names, links and quotes in a text."""
    raw = Path(name).read_text(encoding="utf-8", errors="replace") if name != "-" else ""
    pieces, _ = read(name)
    text = "\n".join(t for _, _, t in pieces)
    numbers = {n.rstrip(".,").replace(",", "") for n in re.findall(r"\d[\d.,:]*", text)}
    proper = set()
    for s in (s for _, _, t in pieces for s in sentences(t)):
        proper |= set(re.findall(r"(?<=[\w,;)] )[A-Z][\w'’-]*[a-z][\w'’-]*", s))
    links = {u.rstrip(".,)") for u in re.findall(r"https?://[^\s\"'<>)]+", raw)}
    quotes = {" ".join(words(q)) for q in re.findall(r"[\"“]([^\"“”\n]{12,})[\"”]", text)}
    return numbers, proper, links, quotes, {re.sub(r"['’]s$", "", w) for w in words(text)}


def compare(before, after):
    old, new = facts(before), facts(after)
    known = lambda w: re.sub(r"['’]s$", "", w.lower()) in old[4]
    added = [("number", x) for x in sorted(new[0] - old[0])] + [("name", x) for x in sorted(new[1]) if not all(known(p) for p in words(x))]
    added += [("link", x) for x in sorted(new[2] - old[2])] + [("quote", x) for x in sorted(new[3] - old[3])]
    lost = [("number", x) for x in sorted(old[0] - new[0])] + [("name", x) for x in sorted(old[1]) if not all(re.sub(r"['’]s$", "", p) in new[4] for p in words(x))]
    lost += [("link", x) for x in sorted(old[2] - new[2])]
    return added, lost


def record(query):
    found = [(n, r) for n, r in load_receipts().items() if query.lower() in n.lower()]
    for name, r in found:
        print(name)
        for period in PERIODS:
            a = r[period]
            print(f"  {period}: {a['verdict']}. In 100 texts: people {a['human']:g}, " + ", ".join(f"{w} {v:g}" for w, v in a["writers"].items()))
    if not found:
        print(f"No sign called {query!r}. The full list is in signs.json.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--mine", nargs="+", default=[], metavar="FILE")
    ap.add_argument("--before", metavar="FILE")
    ap.add_argument("--record", metavar="SIGN")
    ap.add_argument("--fine", action="store_true")
    a = ap.parse_args()
    if a.record:
        return record(a.record)
    if a.fine:
        for name, r in load_receipts().items():
            for period in PERIODS:
                if r[period]["verdict"] == "fine":
                    print(f"{name}: people {r[period]['human']:g} in 100 texts, AI {r[period]['ai']:g} ({period})")
        return 0
    if not a.files:
        ap.print_help()
        return 1
    bad = failed = False
    try:
        mine = own_signs(a.mine)
    except (OSError, ValueError) as e:
        print(f"Can't read your own writing: {e}")
        return 1
    for name in a.files:
        try:
            pieces, layout = read(name)
            hits, points = check(pieces, layout, mine)
            change = compare(a.before, name) if a.before else ([], [])
        except (OSError, ValueError) as e:
            print(f"{name}: can't read it: {e}")
            failed = True
            continue
        print("piped text" if name == "-" else name)
        if not pieces:
            print("  No words found. If a script builds the page, save the words on the screen to a .txt file.")
            failed = True
        for line, level, why, text in hits:
            print(f"  {level:8} line {line}: \"{text}\"  {why}")
        if points:
            print("  PILE-UP  normal words that AI leans on, too many at once:")
            for n, (why, line, times) in sorted(points.items(), key=lambda p: -p[1][2]):
                print(f"           {n} ({times}x, first on line {line}): {why}")
        for kind, x in change[0]:
            print(f"  NEW      {kind} that wasn't in the original: {x}")
        for kind, x in change[1]:
            print(f"  GONE     {kind} that was in the original: {x}")
        level = [h[1] for h in hits]
        print(f"  {level.count('OVERUSED')} overused, {level.count('STYLE')} style, {len(points)} in a pile-up, {level.count('LOOK')} to look at" + (f", {len(change[0])} new facts" if a.before else ""))
        bad = bad or "OVERUSED" in level or "STYLE" in level or bool(change[0])
    if mine:
        print("Left alone, because it's how you write: " + ", ".join(sorted(mine)))
    return 1 if failed else 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
