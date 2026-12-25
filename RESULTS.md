# Results

Made by `python bench/compare.py`. Don't edit it by hand.

Each number is how many texts in 100 have the sign at least once.

## How the test works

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
```

## late 2026

90 texts by people and 118 by AI: Claude Fable 5.2 (14), GPT-6.1 (14), Claude Opus 5.5 (14), Claude Sonnet 5.5 (14), GPT-6.1 Terra (14), a mix of Claude 5.5 models and GPT-6.1 (48).

### Overused by AI

AI uses these far more than people do, and people rarely use them at all. The checker flags each one.

| Sign | AI | People |
|---|---:|---:|
| wrapping up | 27.1 | 0 |
| a useful | 23.7 | 0 |
| you don't need a | 14.4 | 1.1 |

### Everyday words AI leans on

AI uses these more, but so do plenty of people. One is fine. The checker only speaks up when several land together.

| Sign | AI | People |
|---|---:|---:|
| small | 78.8 | 16.7 |
| bold label: | 60.2 | 7.8 |
| matters | 40.7 | 6.7 |
| rather than | 38.1 | 4.4 |
| numbered heading | 35.6 | 3.3 |
| keeps | 29.7 | 2.2 |
| worth doing | 30.5 | 3.3 |
| practical | 27.1 | 0 |
| in the comments | 29.7 | 4.4 |
| deliberate | 22.9 | 0 |
| nobody | 18.6 | 2.2 |

### Not a sign of AI

People use these more than AI does. The checker never flags them.

| Sign | AI | People |
|---|---:|---:|
| exclamation | 27.1 | 90 |
| ellipsis | 4.2 | 38.9 |
| pretty | 0 | 28.9 |
| as well | 7.6 | 35.6 |
| very | 11 | 37.8 |
| parenthesis | 58.5 | 84.4 |
| really | 10.2 | 35.6 |
| emoji | 16.1 | 41.1 |
| a lot of | 18.6 | 42.2 |
| just | 53.4 | 76.7 |
| however | 3.4 | 23.3 |
| so that | 5.1 | 20 |
| of course | 1.7 | 15.6 |
| in fact | 0.8 | 13.3 |
| etc | 0.8 | 12.2 |
| various | 0 | 10 |
| when it comes to | 0 | 8.9 |
| that said | 0 | 8.9 |

## 2024-25

1,595 texts by people and 6,380 by AI: Claude Haiku 4.5 (1,595), GPT-5 mini (1,595), GPT-4o (1,595), Llama 3 70B (1,595).

### Overused by AI

AI uses these far more than people do, and people rarely use them at all. The checker flags each one.

| Sign | AI | People |
|---|---:|---:|
| in conclusion | 7.7 | 0.2 |
| underscore | 7.1 | 0.3 |
| intricate | 7.1 | 0.3 |
| tapestry | 6.3 | 0.1 |
| testament to | 6.5 | 0.3 |
| foster | 6.4 | 0.4 |
| nuanced | 6 | 0.1 |
| not merely | 5.8 | 0.1 |
| the weight of | 5.7 | 0.1 |
| represents a | 5.4 | 0.3 |
| essential for | 5.1 | 0.4 |
| multifaceted | 4.5 | 0 |
| meaningful | 4.7 | 0.4 |
| pivotal | 4.4 | 0.3 |
| interplay | 4.3 | 0.2 |
| leverage | 4.3 | 0.2 |
| navigate | 4.2 | 0.2 |
| a reminder that | 4.1 | 0.1 |
| resonate | 4 | 0.1 |
| vibrant | 4 | 0.2 |
| palpable | 3.6 | 0 |
| align with | 3.1 | 0.1 |
| unwavering | 3.2 | 0.2 |
| unspoken | 3.2 | 0.3 |
| stark | 3 | 0.1 |
| enduring | 3.2 | 0.4 |
| genuinely | 3 | 0.3 |
| meticulous | 2.7 | 0.1 |
| realm | 3 | 0.5 |
| symphony | 2.6 | 0.1 |
| beacon | 2.4 | 0.1 |
| seamless | 2.4 | 0.2 |
| delve | 2.1 | 0.1 |
| paramount | 2 | 0 |
| holistic | 2.4 | 0.4 |
| bustling | 2.3 | 0.3 |
| more than just | 1.9 | 0.1 |
| empower | 1.8 | 0.1 |
| transformative | 1.6 | 0 |
| trade-offs | 1.8 | 0.2 |
| careful consideration | 1.7 | 0.1 |
| while simultaneously | 1.5 | 0 |
| hum (noun) | 1.3 | 0 |
| unlock | 1.3 | 0.1 |
| despite challenges | 1.2 | 0 |
| there's something about | 1.2 | 0 |
| quiet (figurative) | 1.1 | 0 |
| stands as | 1 | 0 |
| cutting-edge | 1 | 0.1 |

### Everyday words AI leans on

AI uses these more, but so do plenty of people. One is fine. The checker only speaks up when several land together.

| Sign | AI | People |
|---|---:|---:|
| -ing tail (importance) | 28.8 | 6.5 |
| list of three | 37.6 | 20.1 |
| as if/like simile | 33.5 | 17 |
| furthermore | 18.1 | 4.7 |
| whispered | 14.6 | 2.8 |
| enhance | 14.9 | 3.8 |
| particularly | 17.4 | 6.4 |
| shadows | 13.3 | 2.6 |
| seemed to | 18.1 | 7.8 |
| dynamic | 13.6 | 3.8 |
| complexities | 11.3 | 1.6 |
| significant | 19.3 | 9.7 |
| rather than | 14.2 | 4.6 |
| -ing tail (strict list) | 10.5 | 0.9 |
| additionally | 10.5 | 1.4 |
| frameworks | 11.6 | 2.8 |
| insights | 10.6 | 2 |
| crucial | 10.3 | 2 |
| comprehensive | 10 | 1.8 |
| moreover | 11.4 | 3.6 |
| facilitate | 9.8 | 2.3 |
| perhaps | 15.6 | 8.1 |
| increasingly | 8.7 | 1.3 |
| robust | 8.8 | 1.6 |
| practical | 8.9 | 1.8 |
| ultimately | 9 | 1.9 |
| thereby | 8.7 | 1.9 |
| not only but | 10.5 | 3.9 |
| profound | 7.3 | 0.8 |
| considerable | 9.3 | 2.9 |
| substantial | 8.7 | 2.3 |
| genuine | 7 | 0.7 |
| a sense of | 6.9 | 0.8 |
| fundamental | 7.8 | 1.9 |
| I found myself | 6.6 | 1.4 |
| inherent | 5.7 | 0.9 |
| valuable | 6.2 | 1.7 |
| methodologies | 5.4 | 0.9 |
| serves as | 6.2 | 1.8 |
| steady | 5.9 | 1.6 |
| simultaneously | 5.3 | 1.3 |
| a mix of | 4.5 | 0.6 |
| conversely | 4.5 | 0.7 |
| as though | 5.9 | 2.3 |
| not just X, Y | 6.9 | 3.3 |
| play a role | 5.5 | 1.9 |
| deliberate | 4.7 | 1.5 |
| subtle | 4.2 | 1 |
| matters | 5.3 | 2.1 |
| the kind of | 4.5 | 1.4 |
| consequently | 4.1 | 1.8 |
| harness | 2.5 | 0.4 |
| something else entirely | 2.8 | 0.9 |
| explicit | 3.4 | 1.6 |
| bolster | 2 | 0.4 |
| honestly | 2.4 | 0.9 |
| embark | 1.5 | 0.3 |
| myriad/plethora | 1.4 | 0.2 |
| clearer | 1.3 | 0.3 |

### Not a sign of AI

People use these more than AI does. The checker never flags them.

| Sign | AI | People |
|---|---:|---:|
| parenthesis | 24.4 | 53.9 |
| very | 16.2 | 34.3 |
| exclamation | 10.5 | 28.1 |
| really | 7.4 | 18.7 |
| starts with And/But | 37 | 47.7 |
| list of three, no comma | 27.5 | 35.4 |
| as well | 5.5 | 13.2 |
| a few | 7.1 | 14.5 |
| I think | 6.2 | 12.4 |
| pretty | 2.9 | 9 |
| in order to | 0.5 | 5.7 |
| ellipsis | 8.3 | 13.2 |
| a lot of | 1.2 | 5.9 |
| so that | 1.6 | 6.3 |
| of course | 5 | 9.2 |
| in fact | 0.8 | 4.6 |
| thus | 8 | 10.9 |
| etc | 0.1 | 2.9 |
| nobody | 1.6 | 3.2 |

## No clear answer

Too close to call, or too rare to judge. Some of these are famous AI signs. The checker leaves them alone.

Elara/Sarah Chen (AI 0, people 0); a kind of (AI 3, people 2); actually (AI 6.7, people 7.6); and that's (AI 0.7, people 0.4); arguably (AI 0.2, people 0.8); at its core (AI 0.1, people 0.1); at the end of the day (AI 0.1, people 0.2); basically (AI 0.7, people 1.6); boasts (AI 0.2, people 0.2); bold phrase (AI 0.1, people 0.5); boring (as praise) (AI 0.6, people 0.4); breathtaking (AI 0.6, people 0.3); bullet (AI 0, people 0); colon mid-sentence (AI 25, people 14.7); contractions (AI 76.4, people 77.1); curly quotes (AI 0, people 0); elevate (AI 1.1, people 0.3); em dash (AI 25.6, people 24.3); essentially (AI 0.8, people 0.8); experts agree (AI 1.1, people 0.6); feel free (AI 0.1, people 0.1); firstly (AI 0, people 0); footgun (AI 0, people 0); for example (AI 6.1, people 6.5); from X to Y (AI 0.6, people 0.5); game-changer (AI 0.3, people 0.1); garner (AI 0.7, people 0.3); great question (AI 0.1, people 0); groundbreaking (AI 0.4, people 0.1); heading that asks (AI 0, people 0); here's the thing (AI 0.3, people 0); hold space (AI 0, people 0); hope this helps (AI 0.5, people 0.8); in other words (AI 0.1, people 0.8); in summary (AI 0.8, people 0.3); in this post (AI 0, people 0.1); in today's world (AI 0.1, people 0.1); indeed (AI 6.3, people 8.6); it's not X, it's Y (AI 0.5, people 0.3); it's worth noting (AI 0.3, people 0.6); journey (figurative) (AI 0.6, people 0.1); key takeaway (AI 0, people 0); landscape (figurative) (AI 0.4, people 0); let's dive in (AI 0.2, people 0); load-bearing (AI 0, people 0); needless to say (AI 0.1, people 0.4); nestled (AI 1.2, people 0.4); no X, no Y (AI 1.1, people 0.7); not X but Y (AI 12.4, people 6.9); notably (AI 1.7, people 0.8); one-line closer (AI 0, people 0.1); oops (AI 0.1, people 0.1); or a second option (AI 13, people 14.5); overall, (AI 0, people 0); peace of mind (AI 0.1, people 0); peel back (AI 0.1, people 0); question (AI 32.7, people 38.8); question then short answer (AI 3.2, people 4.5); quietly (AI 3.9, people 1.8); reach for (AI 1, people 0.4); rhetorical 'The result?' (AI 0.2, people 0.3); room for (AI 1, people 0.6); semicolon (AI 37.8, people 48); sharp edges (AI 0.1, people 0.1); showcase (AI 1.3, people 0.6); something far more (AI 0.6, people 0); state-of-the-art (AI 0.3, people 0.5); streamline (AI 0.5, people 0.3); studies show (AI 1.3, people 0.9); surface (verb) (AI 2.1, people 1.2); the good news (AI 0.1, people 0); the real X (AI 0.6, people 0.1); therefore (AI 7.8, people 9); title case heading (AI 0, people 0); tricolon fragments (AI 0.7, people 0.6); utilize (AI 3.1, people 2.3); whether you're X or Y (AI 0.2, people 0); which means (AI 0.3, people 0.3); worth it/earns its (AI 0, people 0); you're not alone (AI 0.1, people 0). Numbers are from 2024-25.

## Thanks

- [HAP-E 2](https://huggingface.co/datasets/browndw/human-ai-parallel-corpus-2) for the matching texts, from the paper [Do LLMs write like humans?](https://arxiv.org/abs/2410.16107)
- [Quirón](https://github.com/illien-dev/quiron) for the late 2026 posts. It rewrites from your own notes.
- [Wikipedia's Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) and [The Slop Bible](https://promptplay.io/guides/ai-slop-words-list-by-model) for signs to test.
- The people on dev.to who wrote blog posts the slow way.

None of their texts are in this repo, only the counts.
