# Teaching rules (for English subtitles)

Goal: the viewer clicks through one action at a time, keeps up with every sentence, and can write the solution alone afterwards. Start from the viewer's intuition, move one small step at a time, and say **why** each step is taken.

These rules cover **what to say and how** (used while writing `script.md`). How the picture follows is in `storyboard-rules.md` and `animations.md`. Look at the worked examples (`references/example*/script.md`) before writing.

---

## 1. Only this problem

- No greeting, no introducing yourself, no backstory: the first sentence is about the problem.
- Stop after the tests: no summary, no exercises, no preview, no recap page.
- Do not mention other courses, videos or "what we covered before".

## 2. Seven sections, in order

| section | what it does | common faults |
|---|---|---|
| `problem` | read the problem while a **small example** acts out what it asks; work out the example's answer by hand (list every case, or try each route) | reading without showing; comparing three of eight cases and calling one "the shortest" |
| `naive` | the method most people think of first, **named** (enumerate everything, depth-first search, two nested loops …), and **why it fails** under the limits, with numbers computed by a program | "it is too slow" without naming the method or saying how slow; "it doubles", "exponential" said from feeling |
| `derive` | back to the small example, step by step; before each step say why we take it, then take it; at the end compare with the answer found in `problem` | skipped steps; a round done only partly; conclusions with no reason |
| `mistake` | one error a beginner really makes: say the wrong idea, show what it computes on the example, say where it goes wrong | an error nobody makes; "don't do this" with no demonstration |
| `rule` | write the derivation as a general rule or formula; right after naming something say what it means; one sentence per term; say why the method is always right | a formula dropped in without explanation; "obviously" as the only reason |
| `code` | build the program part by part; one sentence per part says what it does, why it is written that way, and which step of the derivation it is; every new variable or array is explained when it appears | an array (say, a "done" flag) never explained; the words say one thing and the code does another |
| `test` | run the example, then one edge case (smallest, special, unreachable); the output matches the derivation | only one run |

If a section really does not apply (a pure simulation has no "naive" method), give the reason in `skip`.

## 3. Each sentence

- **One sentence per step**, at most 26 words; split long ones at a comma. Around 12–16 words reads best; never cut words that are needed.
- **Spoken style**: like explaining to a friend next to you. Use "we". A light word ("friend", "folks") two or three times in the whole lesson is enough.
- **Say it in full**:
  - results with their unit and subject: "the nearest we know for village C is 3 metres", not "C is 3";
  - conditions in full: "from A through C to B is 1 plus 2, 3 metres", not "the detour is 3";
  - a concrete name rather than "it" / "this one" when it could be unclear.
- **Concrete numbers**: say "3 plus 2 is 5", not "add the two".
- **Two quantities that are easy to mix up get two different words** and keep them: "roads" (how many) and "metres" (how far); "steps" and "cost". Never say "fewer roads means shorter" as if they were one thing.
- **Words match what really happens** on screen and in the code:
  - "again", "back", "as before" only for things that really happened;
  - "above", "left" match the picture;
  - say "we stop at the target" only if the code stops there.
- **Names**: before first using a name (`f[i]`, `dist`, "in-degree") say what it means; the sentence right after naming it gives one concrete value from the example.
- **What the picture already shows** (an arrow from cell 1 to node A) need not be read out one by one.
- **Questions**: ask when the viewer should stop and think; a question you answer in the very next words becomes a plain statement.
- **Never**:
  - arrows (→);
  - "Label: explanation" sentences;
  - filler ("it's worth noting", "in conclusion", "obviously", "essentially", "let's dive in");
  - unexplained jargon.
- Say each idea once: no plain-words repeat after a formula; no "we will need this later" previews.
- Vary the linking words ("next", "now look at", "then"): not "then … then … then".

## 4. Reasoning: every "so" must hold

A wrong explanation is far worse than a clumsy one. `check_script.py` checks the sources of each of these:

- **Every number has a source**: the problem, the `trace` program, the `claims` program, an earlier sentence, or the sentence's own arithmetic ("2 plus 3 is 5"). Never a number from memory.
- **Every conclusion has a source**: sentences with "so, because, must, never, shortest, in total, all, every" carry a source tag at the end (`references/files.md` section 3).
- **How fast something grows** ("doubles", "exponential", "many more") needs a `claim`: a program counts it on small inputs, and you say what it counted, e.g. "with 4 villages there are 5 routes, with 8 there are 1957".
- **Before "this is the smallest", compare every case**: if the example has 8 routes, compute all 8 (the picture may go through them quickly), never 3 of them.
- **Say why the method is right**, and write it as a `claim` a program checks:
  - first concretely: "C is 1 metre away; any other route first walks 4 metres to B, already farther than 1, so it can never come back shorter";
  - then generally: "every road is longer than 0, so walking on only adds";
  - the condition the reason needs ("every length is positive") must be in the problem; if the problem does not say it, ask the user while confirming the problem.
- **Words and code agree**: if the derivation says "pick the smallest" or "until the end", the code does exactly that; otherwise change the words.
- Another method the viewer may think of ("why not take the route with the fewest roads?"): say why it fails, and compute it on the example.

## 5. Walking through the example

- **Small example**: small enough to show every step, big enough to show the pattern and the common mistake. Every number comes from `trace`.
- **Weighted graphs**: name the nodes with letters (A, B, C …) and keep numbers for lengths, so the two never get confused. The problem and the code use numbers; say "A is node 1" when the code or the test starts.
- **Cell by cell, in order**: a table in the order it is filled, one cell per sentence; never jump to the cell that changes. Cells that do not change get a sentence on why.
- **Every round complete**: the work of a round (e.g. "pick the smallest among the undecided") happens in every round; the first round slowly, later rounds may say "same as before" and go faster, but the picture still does all of it.
- **Repeated rounds**: after one full round, rounds that are exactly the same may show only what changes; say so.
- **One sentence pattern per step**: where we are, what we do, what comes out. A short linking phrase when moving on ("next", "now look at"), varied.
- **Using an earlier result**: "we already found it, it is 5", not walking the route again; the second reminder is shorter.
- At the end **check the answer** against the one found in `problem` and the sample output.

## 6. Indices

- Default: start at 1, and say why the first time an array appears (item 1 sits in cell 1, the way we count).
- Start at 0 where that is more natural, and say why: characters of a string, numbering that starts at 0 in the problem, modulo and circular indices, lists in Python/Go/Java/JS/TS.
- Whatever you choose, the picture (`base`) and the code agree.

## 7. The code section

- Before each part say what it does and why, then the code; the code grows part by part.
- Give the reason for each decision: array size ("at most 1000 villages, so 1010 cells"), where a loop starts, why an initial value ("not known yet, so a very large number").
- Every new variable or array: say what it holds when it first appears.
- After initialising, show the viewer what it looks like.
- When a part matches a step of the derivation, say which one (that cell lights up on the left at the same time).

## 8. What programs cannot check: answer each after writing the script

1. Could a newcomer say what the problem asks after `problem`? Was the example's answer found by comparing every case?
2. Did `naive` name the method, and give real numbers (counted by a program) for why it fails?
3. Could the viewer predict each next step? Any jumps? Is the work of every round done in every round?
4. For each "so": was the reason given before it? Is the condition it relies on in the problem?
5. Every new name or variable explained before use?
6. Is the mistake one a beginner really makes? Was its wrong result shown?
7. Does each part of the code have its sentence? Do the words and the code agree exactly?
8. Any sentence that only reads out what is on screen, with nothing new?
9. Two quantities easy to confuse: two different words?
