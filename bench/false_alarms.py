"""How often does the checker flag people? Uses texts and AI models that never took part in a fight.

python bench/false_alarms.py
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills" / "slopkos" / "scripts"))
import slopkos  # noqa: E402


def load():
    by = {}
    for doc, texts in json.loads((HERE / "data" / "holdout.json").read_text(encoding="utf-8")).items():
        if doc.split("_")[0] not in ("acad", "blog", "news", "fic"):  # no TV scripts or podcasts, same as in the fights
            continue
        for who, text in texts.items():
            by.setdefault(who, []).append(text)
    for path, text in json.loads((HERE / "data" / "posts-ai.json").read_text(encoding="utf-8")).items():
        part = path.split("/")
        if part[2] in ("readme", "email", "fiction"):
            by.setdefault("late 2026 " + part[2], []).append(text)
    return by


def run(who):
    ko = many = house = cluster = 0
    texts = load()[who]
    for text in texts:
        text = slopkos.plain(text)
        hits, points = slopkos.check(slopkos.pieces_of(text), [(1, text)])
        n = sum(h[1] == "KO" for h in hits)
        ko, many, house, cluster = ko + (n > 0), many + (n > 2), house + any(h[1] == "HOUSE" for h in hits), cluster + bool(points)
    return who, len(texts), [round(100 * x / len(texts), 1) for x in (ko, many, cluster, house)]


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        print("In 100 texts:               texts   any KO  3+ KOs  cluster  house")
        for who, n, share in pool.map(run, load()):
            print(f"{who:26} {n:6}" + "".join(f"{x:9}" for x in share))
