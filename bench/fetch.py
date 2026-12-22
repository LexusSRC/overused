"""Gets the texts for the fights and puts them in bench/data/. About 7 minutes, because dev.to is slow on purpose.

python bench/fetch.py

Nothing here is ours, so none of it is in this repo:
- HAP-E 2 (MIT), browndw/human-ai-parallel-corpus-2 on Hugging Face: people and AI continuing the same texts
- quiron (AGPL-3.0), illien-dev/quiron on GitHub: posts by late 2026 models
- dev.to: the original posts by people, from before ChatGPT
"""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
ROWS = "https://datasets-server.huggingface.co/rows?dataset=browndw%2Fhuman-ai-parallel-corpus-2&config=default&split=train&offset={}&length=100"
QUIRON = "illien-dev/quiron"
DOCS = 8290  # texts per writer. The writers sit one after another in the dataset.
FIGHTERS = {5: "human", 6: "claude-haiku-4.5", 13: "gpt-5-mini", 11: "gpt-4o", 0: "llama-3-70b"}
UNSEEN = {5: "human", 6: "claude-haiku-4.5", 13: "gpt-5-mini", 7: "gemma-2-27b", 12: "gpt-4o-mini"}


def get(url, tries=7):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "slopkos-bench/1.0"}), timeout=30) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(3 + 4 * t)
    raise SystemExit(f"Gave up on {url}")


def save(name, data):
    DATA.mkdir(exist_ok=True)
    (DATA / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"{name}: {len(data)}", flush=True)


def corpus(writers, pages):
    """Only keeps texts that every writer has."""
    jobs = [(name, k * DOCS + p) for k, name in writers.items() for p in pages]
    out = {}
    with ThreadPoolExecutor(5) as pool:
        for (name, _), body in zip(jobs, pool.map(lambda j: get(ROWS.format(j[1])), jobs)):
            for row in json.loads(body)["rows"]:
                if row["row"]["text"]:
                    out.setdefault(row["row"]["doc_id"].split("@")[0], {})[name] = row["row"]["text"]
    return {d: v for d, v in out.items() if len(v) == len(writers)}


def main():
    pages = [int(i * (DOCS - 100) / 23) for i in range(24)]
    save("pairs.json", corpus(FIGHTERS, pages))
    save("holdout.json", corpus(UNSEEN, [p + 180 for p in pages[1:22:2]]))

    tree = json.loads(get(f"https://api.github.com/repos/{QUIRON}/git/trees/HEAD?recursive=1"))["tree"]
    wanted = r"eval/ai/(blog|readme|email|fiction|pr)/(test-(opus55|sonnet55|fable52|gpt61|terra)|train-2026-11)/"
    paths = [f["path"] for f in tree if re.match(wanted, f["path"])]
    with ThreadPoolExecutor(6) as pool:
        texts = pool.map(lambda p: get(f"https://raw.githubusercontent.com/{QUIRON}/HEAD/{urllib.parse.quote(p)}"), paths)
        posts = {p: t for p, t in zip(paths, texts) if t}
    save("posts-ai.json", posts)

    people = {}
    for i in sorted({m.group(1) for p in posts if "/blog/" in p and (m := re.search(r"-(\d+)\.\w+$", p))}):
        body = get(f"https://dev.to/api/articles/{i}")
        if body:
            post = json.loads(body)
            people[i] = {"date": post["published_at"][:10], "url": post["url"], "text": post["body_markdown"]}
        time.sleep(1.1)
    save("posts-human.json", people)


if __name__ == "__main__":
    main()
