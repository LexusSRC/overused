"""How often does the checker flag people? Uses texts and AI models that weren't used to pick the signs.

python bench/false_alarms.py
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills" / "overused" / "scripts"))
import overused  # noqa: E402


def load():
    by = {}
    for doc, texts in json.loads((HERE / "data" / "holdout.json").read_text(encoding="utf-8")).items():
        if doc.split("_")[0] not in ("acad", "blog", "news", "fic"):  # no TV scripts or podcasts, same as in compare.py
            continue
        for who, text in texts.items():
            by.setdefault(who, []).append(text)
    for path, text in json.loads((HERE / "data" / "posts-ai.json").read_text(encoding="utf-8")).items():
        part = path.split("/")
        if part[2] in ("readme", "email", "fiction"):
            by.setdefault("late 2026 " + part[2], []).append(text)
    return by


def run(who):
    over = many = style = cluster = 0
    texts = load()[who]
    for text in texts:
        text = overused.plain(text)
        hits, points = overused.check(overused.pieces_of(text), [(1, text)])
        n = sum(h[1] == "OVERUSED" for h in hits)
        over, many, style, cluster = over + (n > 0), many + (n > 2), style + any(h[1] == "STYLE" for h in hits), cluster + bool(points)
    return who, len(texts), [round(100 * x / len(texts), 1) for x in (over, many, cluster, style)]


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        print("In 100 texts:               texts     any      3+  pile-up    style")
        for who, n, share in pool.map(run, load()):
            print(f"{who:26} {n:6}" + "".join(f"{x:9}" for x in share))
