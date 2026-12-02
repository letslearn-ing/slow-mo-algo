# Animation dictionary: what the sentence means → what the picture does

The viewer must **see the process**, not only the result. For every sentence, find what it means in the tables below and use that action. If a sentence describes something happening (adding, comparing, walking, moving, choosing, counting), the picture shows it happening, in the same order as the words. Use **only one row per meaning** in a lesson, and write lasting states into the Looks table of the storyboard.

Rules that apply to every sentence:
1. **One press, one action.** The viewer presses Space for each action (an animation component takes several presses). Write the actions in the order the sentence says things, and give each the `words` it acts out. Use `"auto": true` only where a stop would not help (the rest of one walk, quick counting, the remaining input lines).
2. **Never jump to the result.** "2 plus 1 is 3": the 2 and the 1 fly into a sum and the 3 comes out of it (`compute` / `fill`). A bare `set` of the result is not enough (the checker rejects it).
3. **The same thing moves, it is not replaced.** A value that goes somewhere: `move` (it flies). A component that needs another place: `place` (it glides). Never hide one copy and show another.
4. **Things appear when first mentioned, and leave when no longer needed** (`hide`, as the storyboard's element table says).
5. **Pink is the one thing being talked about.** `fill`, `compute`, `pick` handle pink for you. Lasting states use their look (green, white, dim) with `"means"`.
6. **Draw the viewer's eye first.** When the next thing happens elsewhere on the stage, start with a mark or a `blink` on that place.

## Reading the problem

| the sentence means | do this |
|---|---|
| it says again what the problem says ("each step climbs 1 or 2", "roads go both ways") | `white` on the problem card with `at` = those words **copied exactly from the card**: an underline is drawn under them (one action per phrase, in the order they are said). `plain` them at the start of the next sentence |
| "the key condition is …" (the one part that matters most) | `pink` on that phrase in the card |
| "for example, …" (the example appears) | `show` the example component; the next sentences act on it |

## Counting, listing, trying every case

| the sentence means | do this |
|---|---|
| "there are k of them" / "count them" | `count` over those things, with a `vars` counter showing 1, 2, 3 … |
| "there are k routes from A to E" | `count` with `paths` (each route is drawn in turn while the counter goes up; `"auto": true` after the first two when there are many) |
| "try every route and compare" / "the shortest of all of them" | for each route: `draw` it and `compute` its length into a `vars` item (`"auto": true` after the first two routes); then `pick` the smallest among those vars items |
| "this one is the smallest / largest" (after all were compared) | `pick` with `keep: "min"` / `"max"` among all candidates, then `blink` the winner when it is the answer |
| "look at each element in turn" | `scan` (a pointer walks over the cells; `"auto": true` when the viewer need not stop at each) |
| "this takes far too long" (numbers from a claim) | `set` the counts into a `vars` box one after another as they are said (each value comes from the claim) |

## Numbers and tables

| the sentence means | do this |
|---|---|
| "a plus b is c" / any calculation said aloud | `compute` with the cells that hold a and b as `sources`, `expr` written like the sentence (`"{0} + {1}"`). Add `into` when the result is written somewhere |
| "so this cell is …" (fill a table / array cell from earlier cells) | `fill` on that cell, with the earlier cells as `sources` |
| "take the smaller / larger of …" | `compute` (or `fill`) with `expr` `"min({0}, {1})"`, or with `keep: "min"` / `"max"` to compare with the value already there |
| "x is not smaller than y, so we keep y" (an update that does not happen) | `compute` with `into` and `keep`: the old value wins and blinks |
| "copy this value there" / "the same value is also …" | `move` from the cell that has it |
| "we already found it, it is 5" (using an earlier result) | `blink` the cell that holds it, then use it as a source |
| "the answer is …" / "remember this one" | `blink` on it (after it was filled) |
| "this cell starts as …" (initial values) | give the values in the component, or `set` them before `show`. If the sentence explains them, `set` them one after another in separate actions |
| "i points here" / "now i moves to …" | `pointer` (it glides) |
| "swap these two" | `swap` |
| "put it on the stack / in the queue", "take it out" | `push` / `pop` / `shift` (and `move` first when the value comes from another place) |
| "this belongs to that" / "cell 1 is for village A" | `arrow` from one to the other, then `unarrow` when the next sentence starts |
| "these cells are the same / both are 3" | `white` on both, together |
| "this one is wrong / not allowed" | `dim` with `"means"` (e.g. `"out"`), never crossed out |

## Graphs and trees

| the sentence means | do this |
|---|---|
| "go from A to B along …" / "this route" | `draw` (the route stays drawn while you talk about it; `erase` when done), or `walk` (a dot travels) when only the movement matters |
| "the length of this route is a + b" | `draw` the route, then `compute` with the edges as sources (edge weights are addresses like `"A-B"`) |
| "through u, the way to v is dist[u] + w" (update a distance) | `relax` with `path` = the real route ending in v, `sources` the cell of u and the edge u-v, `into` the cell of v |
| "that is not shorter, keep it" | the same `relax`; the old value wins and blinks |
| "start from A" / "now we stand at C" | `pink` on the node |
| "C's neighbours are …" | `white` on those edges, in the order said |
| "among the undecided, pick the smallest" | `pick` on the distance array with `among` = the cells **not yet decided** (decided ones are skipped, the pointer never stops on them) |
| "decided / visited / done" (a lasting state) | the look from the storyboard, usually `green` with `"means": "decided"` on the node **and** its cell, in the same sentence |
| "it is already decided, skip it" | `blink` on its node (it stays green) |
| "it can never get smaller" | `blink` on its cell |
| "the route we found" (at the end) | `draw` the whole route with `mark: "green"` |

## Formulas and rules

| the sentence means | do this |
|---|---|
| "we write the rule as …" | `show` a formula with only the left side, then `write` the right side term by term as each term is explained |
| "this term means …" | `pink` on that part |
| "put the numbers of the example into the rule" | `compute` with the table cells as sources and the same `expr` as the rule |
| "the mistake gives …" | `show` the wrong result in a `vars` box next to the right one, `pink` the wrong number |

## Code and running

| the sentence means | do this |
|---|---|
| "now the code" (start) | `hide` what is not needed, `place` the table/picture that the code follows to `main`, `show` the code in `side` |
| "first we write …" (each part of the program) | `code` with the whole program so far, then `lines` on the new part (it types in, and the box scrolls to it) |
| "this array holds …" (a new array or flag) | `lines` on its declaration while its picture (the array) is `white` on the left |
| "after this, the array looks like …" | the array on the left shows those values (`set` them, or it already does) while the lines are highlighted |
| "this line is the step where …" | `lines` on it while the matching cell or formula part is `white` / `pink` on the left |
| "let's run it with …" | `print` the input line by line (`kind: "in"`; the rest of the lines `"auto": true`), then `print` the output |

## Scene changes

| the sentence means | do this |
|---|---|
| a new part begins and the old picture is not needed | `hide` the old components first (they fade, the rest glides into the space), then `show` the new ones |
| the same thing is needed in another place | `place` (it glides), never hide and re-show |
| compare two things | keep both on screen side by side (`main` and `side`), do not replace one with the other |

## Not allowed

- A sentence about a process (adding, comparing, walking, choosing, counting) whose picture only changes colour or only shows the final value.
- Changing three or more values at the same moment (a list of actions inside `[ ]`): let them happen one after another.
- A sentence in `derive` with no action at all.
- Hiding a component and showing a copy of it somewhere else.
- Two looks for one meaning; `dim` used for "decided" in one place and `green` in another.
- Looking at decided cells when the sentence says "among the undecided".
- A box of numbers left on stage long after anything refers to it.
