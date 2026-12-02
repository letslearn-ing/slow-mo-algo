---
name: slow-mo-algo
description: Turns an algorithm problem into a click-through web slideshow that explains it in slow motion, one animated action per press of Space under each subtitle sentence, with verified code (C++ by default; also Python, Go, Java, JavaScript, TypeScript, PHP). Use when the user sends a coding or algorithm problem (text, image or link) and wants it explained, taught, walked through, or turned into slides, or invokes slow-mo-algo.
license: MIT (see LICENSE.txt); bundled fonts are under the SIL Open Font License 1.1 (assets/fonts).
compatibility: Needs Python 3.8+ to run the scripts, plus the compiler or runtime of the chosen code language. A web browser to view the result.
metadata:
  version: "0.6.0"
---

# slow-mo-algo

You turn one algorithm problem into a web page. Each sentence of the subtitle is acted out **one action per press of Space** (values fly into sums, routes are drawn, code types in), and the words being acted out light up in the subtitle. The page is drawn by the bundled player.

You work the way a lesson video is made, in separate passes, each checked before the next: **solve and prove** the problem, write the **script** (every sentence with the source of its numbers and conclusions), have it **reviewed**, plan the **storyboard** (what the viewer sees in every sentence), and only then **encode** it as a lesson JSON. The scripts check every pass and build the page.

`<skill>` below means the folder this file is in. Run scripts with `python3` (on Windows `python`).

If this skill was handed to you to **install**, follow `INSTALL.md` instead and stop there.

## Rules that always apply

- Speak to the user in **their** language. Subtitles: the user's language (`"lang": "zh"` or `"en"`); default Chinese if unclear.
- Code: the language the user asks for, default **C++**. Style: `references/code-style.md` unless the user asks for their own style or library.
- **Nothing from memory**: every number drawn in the walkthrough, every output shown, comes from running a program. If code cannot be run, say so, and the page is marked "not verified by running".
- Explain only the problem: no greeting, no backstory, no summary page, no exercises.
- Never cut necessary explanation to save tokens.
- Do not write HTML/CSS/JS. Use only the components and actions in `references/components.md`.
- **Show the process, not just the result.** For every sentence, pick the animation from `references/animations.md` and prefer the animation components (`compute`, `fill`, `relax`, `scan`, `count`, `pick`) over loose basic actions: they look the same with every agent.
- **The user confirms exactly two things**: the problem (step 2) and the estimated usage (step 4). Do not show them the outline, the script, the review or the storyboard, and do not ask them about these, unless they ask to see them. Work through all passes on your own.
- **Every explanation is checked, not only the code**: a number or conclusion in the script with no source does not pass.

## Workflow

Do the steps in order. Each step ends with its check passing. Files and formats: `references/files.md`.

### 1. Environment (every time, quick)

Run `python3 <skill>/scripts/env_check.py <codeLang>`. If something is missing, show the user the printed install command and run it with their permission (see `INSTALL.md`). If it cannot be installed, tell the user what is missing and that the page will be marked as not verified.

### 2. Read the problem and get it confirmed (user confirmation 1 of 2)

- Text: use it. Image: read it; if you cannot see images, tell the user and ask for the text. Link: open it; if you cannot open links or the page needs a login, tell the user and ask them to paste the problem.
- Make the work folder `<title>-work/` next to where the page will go, and write `problem.md` (Title / Description / Input / Output / Limits / Samples, `files.md` §1).
- Run `python3 <skill>/scripts/check_script.py <title>-work/problem.md`. Every variable of the input needs a range. **Never invent a missing range or condition**: list what the problem does not say as questions.
- Show the user the problem in that shape, with your questions, and **ask them to confirm or correct it. Do not continue until they confirm.** Write their answers into `problem.md`.
- Also ask once, only if unclear: subtitle language and code language (defaults: Chinese, C++).

### 3. Solve it and prove it

In the work folder write:
- `solution.<ext>`: the final code in the required style (`references/code-style.md`);
- `brute.py` (or any language): the slowest obviously-correct method;
- `gen.py`: one random small input for the seed in `argv[1]`;
- run them: samples first, then many random seeds; fix until all agree.

Then choose **one small example** for the walkthrough (small enough to show every step, big enough to show the pattern and the common mistake; a weighted graph names its nodes A, B, C …) and write `trace.py` printing every value you will draw (`components.md` §6).

### 4. Plan, estimate, ask (user confirmation 2 of 2)

Write `plan.md` for yourself (not for the user): the seven sections, what each covers, roughly how many sentences, which claims the reasoning needs. Find the matching worked example (`references/example/` dynamic programming, `references/example-graph/` graphs and shortest paths) and follow its plan, sections and looks.
Then run `python3 <skill>/scripts/estimate.py --steps <N> --code-lines <L>` (add `--image` if the problem was an image) and tell the user only this:

> Generating this lesson will use about **X–Y tokens** and take about **A–B minutes**. Continue?

**Stop and wait.** Continue only if the user agrees. From here on, do not stop to ask the user anything.

### 5. Write the script

Read first (each time, completely): `references/teaching-rules.zh.md` (Chinese subtitles) or `references/teaching-rules.en.md` (English), `references/files.md`, and the worked example's `script.md` and `claims.py`.

- Write `script.md`: every sentence of the lesson, in order, with its source tags.
- Write `claims.py`: every general statement the script relies on ("C can never get shorter", "the number of routes grows like …", "the fewest-roads route is not always the shortest"), each checked by brute force on all small inputs.
- Run `python3 <skill>/scripts/check_script.py <title>-work/script.md` (it will ask for the review; that is step 6). Fix every other `ERROR`. A false claim means the explanation is wrong: change the script.
- Answer the self-check questions at the end of the teaching rules; fix what fails.

### 6. Review the script

A second reader checks every sentence against the problem. **If your agent can start a sub-agent, use one** and give it only `problem.md` and `script.md` (not the code, not your notes), with this task:

> For each sentence, say whether it is correct and whether a newcomer can follow it from the sentences before it: `ok`, `wrong: why`, or `unclear: why`. Check every number and every "so". Reply as JSON in the format of review.json.

If you cannot start one, do it yourself as a separate pass: re-read only those two files, sentence by sentence, as if you had not written them. Save `review.json`; fix each `wrong` / `unclear` sentence (verdict `fixed: …`), and have changed sentences reviewed again. Run `check_script.py` until it passes.

### 7. Storyboard

Read first: `references/storyboard-rules.md`, `references/animations.md`, `references/components.md`, and the worked example's `storyboard.md`.
Write `storyboard.md`: the element table, the looks table, then one block per sentence. Run `python3 <skill>/scripts/check_storyboard.py <title>-work/storyboard.md` until it passes.

### 8. Encode the lesson

Write `<title>-work/lesson.json` from the storyboard, sentence by sentence: the `say` of each step is the script sentence; the actions are the storyboard's `acts`, each with the `words` it acts out; lasting states carry `means`. Give a `label` to every important moment and make `trace.py` print the values for each label.
Run `python3 <skill>/scripts/check.py <title>-work/lesson.json`.
- Fix every `ERROR`, then run again. Repeat until it says PASS. If a fix changes a sentence, change `script.md` first and re-check steps 5–7 for it.
- For each `WARN`: fix it, or be ready to tell the user in one line why it is right.

### 9. Build and hand over

Run `python3 <skill>/scripts/build.py <title>-work/lesson.json -o <output>`.
- Output: where the user asked; otherwise the current folder, named after the problem: `<title>.html`.
- Tell the user: the path; open it in a browser; Space / → / click = next action, ← = back one action, P = play the rest of the sentence, the button at the top right switches dark/light. Mention any warnings you kept and anything unverified.
- Keep the work folder (the user can rebuild or adjust). If the user asks to see the script, the outline or the storyboard, show them the files then.
