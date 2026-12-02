# The work folder: file names and formats

Everything for one lesson lives in `<title>-work/`. The scripts find files by these **fixed names**.

| file | written in step | checked by |
|---|---|---|
| `problem.md` | 2 (confirmed by the user) | `check_script.py problem.md` |
| `solution.<ext>`, `brute.<ext>`, `gen.<ext>` | 3 | `check.py` (stress test) |
| `trace.<ext>` | 3 | `check_script.py`, `check.py` |
| `plan.md` | 4 (outline, not shown to the user) | — |
| `script.md` | 5 | `check_script.py script.md` |
| `claims.<ext>` | 5 | `check_script.py` |
| `review.json` | 6 | `check_script.py` |
| `storyboard.md` | 7 | `check_storyboard.py` |
| `lesson.json` | 8 | `check.py` |

`<ext>` is any supported language (`.py` is easiest). The user sees none of these unless they ask.

## 1. `problem.md`

```markdown
# Shortest delivery routes
## Description
…the problem in full, in the user's words or the source's…
## Input
The first line has n and m. Each of the next m lines has u, v, w: …
## Output
…
## Limits
1 ≤ n ≤ 1000, 0 ≤ m ≤ 10000, 1 ≤ u, v ≤ n, u ≠ v, 1 ≤ w ≤ 1000
## Samples
input:
…
output:
…
```

Every variable named in **Input** needs a range in **Limits** (the checker warns otherwise). If the source does not give one, do not invent it: ask the user while confirming the problem ("the problem does not say how long a road can be; may I assume 1 to 1000?") and write down what they answered.

## 2. `trace` and `claims`

Both print JSON and nothing else.

- `trace`: `{label: {componentId: value}}`, the values the walkthrough draws (format: `components.md` §6).
- `claims`: every general statement the script makes, checked by brute force on small inputs:

```json
{"settled_is_final": {"ok": true, "cases": 2400, "says": "the smallest undecided distance never gets smaller later"},
 "routes_grow":      {"ok": true, "cases": 7,    "says": "complete graphs: 5, 16, 65, 326, 1957 routes for 4..8 villages", "values": [5, 16, 65, 326, 1957]}}
```

  - `ok`: computed by the program (never written as a constant `true`); `cases`: how many inputs were checked (tens to thousands); `says`: the statement in words; `values`: numbers the script quotes from it.
  - Check the statement itself, independently of `solution`: enumerate all small graphs / arrays / strings, run a brute-force method, and test the statement on each.
  - If a claim is false, the **script** is wrong: change the explanation, never weaken the check.

## 3. `script.md`: every sentence, with its sources

```markdown
# script
## problem
S1 There are 5 villages, A to E, and 8 roads between them. [card]
S2 From A to E through C is 1 plus 8, 9 metres. [calc]
S3 Of all 8 routes from A to E, the shortest is 7 metres. [trace:routes]
## derive
S20 So C is decided: no other route can reach it in less than 1 metre. [claim:settled_is_final]
```

- `## <section>` lines: `problem`, `naive`, `derive`, `mistake`, `rule`, `code`, `test`, in this order.
- One sentence per line: `S<number> <sentence> [source] [source]`, numbered S1, S2, … with no gaps.
- Sources:

| tag | means |
|---|---|
| `[card]` | stated in the problem |
| `[trace:label]` | the numbers come from this trace label |
| `[claim:id]` | this statement is checked by that claim |
| `[calc]` | the sentence does its own arithmetic ("1 plus 8, 9") and the checker recomputes it |
| `[said:S12]` | repeats what sentence S12 established |
| `[code]`, `[test]` | about the code / a test run (checked against the solution in `check.py`) |

- A sentence with a number, a count, or a conclusion ("so", "must", "shortest", "all") needs a source. A sentence about growth needs a `claim`.
- The lesson's subtitles must be these sentences, word for word, in this order.

## 4. `storyboard.md`: the picture for every sentence

```markdown
# storyboard
## Elements
| id | type | slot | from | to | shows |
|---|---|---|---|---|---|
| prob | card | top | S1 | S12 | the problem |
| g | graph | main | S3 | S50 | the example map, nodes A–E |
| dist | array | side | S15 | S50 | nearest known distance from A |

## Looks
| meaning | op | elements |
|---|---|---|
| decided | green | g, dist |
| candidate | white | dist |

## Sentences
### S1
- means: what the problem gives us: 5 villages and the roads
- eye: prob
- pink: none
- acts: white prob "n villages"; white prob "m roads"
- hide: -
### S20
- means: C is final because every other route already costs more than 1
- eye: g
- pink: g[C]
- acts: draw g A-B pink (the cheapest other start, 4 > 1); green g C (decided); green dist 3 (decided)
- hide: -
```

- **Elements**: every component of the lesson, once. `from`: the sentence where it first appears; `to`: the last sentence that needs it. In sentence `to + 1` it must be in `hide`.
- **Looks**: one look per meaning, for the whole lesson. Every state that lasts (visited, decided, chosen, wrong, in the queue …) is a row. A meaning shown on two elements at once (the node and its cell) lists both: the lesson must mark both in the same sentence. In `lesson.json`, every `green` / `dim` action names its meaning: `"means": "decided"`.
- **Sentences**: one block per sentence of `script.md`, with all five fields:
  - `means`: what the sentence really says in context (not a copy of it);
  - `eye`: where the viewer looks when the sentence starts (element ids);
  - `pink`: the one thing being talked about: `id` or `id[at]` (as the checker prints it: `dist[3]`, `g[n:C]`, `g[e:A-B]`, `prob[t:…]`), several separated by `;` if it moves during the sentence, or `none`;
  - `acts`: the actions in the order of the words, in short form;
  - `hide`: elements leaving at the start of this sentence, or `-`.
  - `keep` (optional): an element that stays on stage unused on purpose, and the later sentence that needs it, e.g. `keep: stairs (S15 looks at the last step on it)`. Without it, an element unused for 6 sentences is a warning.

## 5. `review.json`

```json
{"reviewer": "second agent (only problem.md and script.md)",
 "sentences": [{"s": "S1", "say": "…exact sentence…", "verdict": "ok"},
               {"s": "S9", "say": "…", "verdict": "fixed: compared all 8 routes, not 3"}]}
```

- `verdict`: `ok`, `wrong: why`, `unclear: why`, or after fixing `fixed: what changed`.
- `say` is the sentence as it was reviewed. If a sentence changes later, the checker asks for it to be reviewed again.
