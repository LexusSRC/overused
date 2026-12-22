---
name: slopkos
description: Knocks AI slop out of finished words and pages, and shows the proof for every sign it flags. Use as the last check on words people will read, such as a README, blog post, web page, app screen, email or game text. Also use when someone says "slopkos", "sounds like AI", "is this slop", "de-slop this" or "why does this page look AI-made". Not for chat replies, code, or deciding who wrote something.
argument-hint: <text, file or page>
---

# slopkos

Check this: $ARGUMENTS

If nothing is named, check the words or page you just made. If there isn't one, ask which.

The script is `${CLAUDE_SKILL_DIR}/scripts/slopkos.py`. If that path wasn't filled in, it's in the `scripts` folder next to this file. It needs Python 3.8 or newer and nothing else.

## Words

1. **Save the original.** Copy the text to a temporary file first, so step 6 can compare.
2. **Run the script:** `python slopkos.py file.md`. It takes `.html`, `.md` and `.txt`. For an app, or a page built by a script, save the words on the screen to a `.txt` file.
   - If the user has things they wrote themselves, add them: `--mine old-post.md another.md`. Signs that are part of their own voice are then left alone.
3. **Sort the findings:**
   - `KO`: AI uses this far more than people do. Rewrite it, unless it's a name, a quote or the plain right word.
   - `HOUSE`: a writing rule with no numbers behind it. Rewrite it.
   - `POINTS`: everyday words piling up. Don't swap them one by one. Find the paragraph with the most of them and say it more plainly.
   - `LOOK`: read it and decide. Leaving it is fine.
4. **Read it yourself** for what a script can't see:
   - A line any competitor could use word for word.
   - Praise or importance with nothing behind it.
   - Bad news that hides what happened, or jokes about it.
   - A voice that changes halfway.
   - A name, number, quote or story nobody gave you.
5. **Fix only the lines that failed.** Write what you'd say to one person. If a line needs a fact you don't have, cut it or ask. Leave acquitted signs alone: "very", "really", exclamation marks and sentences starting with "But" are how people write.
6. **Check the facts:** `python slopkos.py new.md --before original.md`. Anything marked `NEW` wasn't in the original. Take it out unless the user gave it to you. Read what's `GONE` and put it back if it mattered.

## Looks

For a page or a screen, open the real thing and check it against [looks.md](references/looks.md), at phone and desktop width. Then name the three most generic things about it, and offer something better for the worst one.

## Answer with

- First line: clean, or how many got knocked out.
- Up to 5 fixes, worst first, as before → after, each with its proof. Say how many more there are.
- Anything the user has to answer, like a missing fact.

## Never

- Never add a story, an opinion, a number or a fact to make text sound human.
- Never add mistakes on purpose, or promise the text will pass an AI detector.
- Never say a person used AI because of these signs. They turn up in human writing too.
- Never change quotes, reviews, legal text or other people's words. Point them out instead.
