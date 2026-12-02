# Lesson file, components and actions

The lesson is one JSON file. It **encodes** two files you wrote before it: the subtitles are the sentences of `script.md`, word for word; the components, their life on stage, the pink marks and the looks follow `storyboard.md` (`files.md`). `check.py` compares them. The bundled player draws and animates everything; never write HTML, CSS or JavaScript.

Complete, passing examples (each with problem, script, review, storyboard, lesson and programs): `references/example/` (climbing stairs, dynamic programming) and `references/example-graph/` (shortest distances, weighted graph).

## 1. Top level

```json
{
  "format": "slow-mo-algo/2",
  "title": "Two Sum",
  "lang": "zh",
  "codeLang": "cpp",
  "problem": "the confirmed problem text",
  "components": { "id": { ... }, ... },
  "verify": { ... },
  "steps": [ ... ],
  "skip": { "naive": "reason (only if this section really does not apply)" },
  "unverified": false
}
```

| field | meaning |
|---|---|
| `lang` | `"zh"` or `"en"`: the language of the subtitles |
| `codeLang` | `cpp`, `python`, `go`, `java`, `js`, `ts`, `php` |
| `problem` | the problem text the user confirmed (numbers in it count as "on screen" for the checker) |
| `calcSlot` | optional: where the working-out box of `compute` appears (`main` by default) |
| `unverified` | set `true` **only** when a toolchain could not be installed; the page then shows "未经运行验证 / Not verified by running" |

## 2. Steps: one sentence; one press of Space = one action

A step is one subtitle sentence and its actions. The viewer presses Space **once per action**: the sentence stays on screen while its actions are played one press at a time, each one animated (things glide, values roll, lines type in, paths draw, numbers fly). Dots under the subtitle show how many actions the sentence has; P plays the rest of the sentence by itself; ← goes back one action.

```json
{"section": "derive", "label": "f3", "say": "所以 f[3] 是 f[2] 与 f[1] 相加，2 加 1 等于 3。",
 "do": [{"op": "fill", "id": "f", "at": 3, "sources": [{"id": "f", "at": 2}, {"id": "f", "at": 1}], "expr": "{0} + {1}", "words": "2 加 1 等于 3"}]}
```

How actions become presses (the player does this; you only order the actions):
- Each action is one press. An animation component is several presses: `compute`/`fill`: box opens (target turns pink) → each value flies in → result is written → compared with the old value (only with `keep`) → result flies back; `relax`: the route is drawn first, then the same; `scan`: one cell per press; `count`: one thing per press.
- Clean-up actions (`plain`, `clearPink`, `unarrow`, `erase`, `hide`, `lines: null`) do not take a press: they happen at the start of the next one.
- `show`/`place` and the action right after it on the same component (filling the new list, typing into the new code box) are one press. `code` and the `lines` right after it are one press.
- A list `[ ... ]` is one press.
- `"auto": true` on an action: it plays right after the previous one, with no press. Use it when stopping would not help the viewer: the 2nd, 3rd … step of one walk, counting quickly, the remaining input lines. On `scan`/`count` it walks through all cells in one press.

`words` (on every action of a sentence that takes more than one press): the piece of the subtitle this action acts out, copied **exactly** from `say`. While the action plays, these words light up and the rest of the sentence dims, so the viewer knows which part is being shown. Actions follow the order of the words. One-press sentences do not need `words`.

- `section`: one of `problem`, `naive`, `derive`, `mistake`, `rule`, `code`, `test`, in this order, each one continuous.
- `say`: exactly the sentence of `script.md` with the same number (without its source tags).
- `label`: optional name of this moment, used by the trace check (section 6).
- `do`: the actions, **played in order**, one press each (see above). Put the actions in the order the sentence says things. Everything you change **stays** until you change it back.
- Several actions that must happen **at the same moment**: wrap them in a list, e.g. `[{"op": "pointer", ...}, {"op": "append", ...}]`. Do this only for things that really belong together (a pointer moves while a value appears). Never put more than two value changes in one list: the viewer cannot follow them. Put `words` / `auto` on the first action of the list.
- Keep a sentence to about 8 presses or fewer (the checker warns above that): use `auto` for walks and counts that need no stop, or split the sentence.

## 3. Components

Declare every component once in `components`. All start hidden; `show` them when the sentence first needs them.
Common fields: `type`, `slot` (`top` = full width above, `main` = left column, `side` = right column), `label` (small caption above).

Layout is automatic. When both columns are used, the column where more happens in that scene (more actions on its components) gets the larger golden-ratio share (1.618 : 1) and its content may be enlarged to fill it; the other column gets the smaller share. Each component keeps one size for the whole lesson, so nothing shifts while a scene plays. Put the thing the sentences act on most in its own column; you do not set sizes.

| type | fields | `at` addresses |
|---|---|---|
| `card` | `title`, `text` (newlines allowed) | a piece of `text`, copied exactly (e.g. `"每次可以爬 1 级或者 2 级"`): `white` draws an underline under it, `pink` turns it pink, `plain` removes it. No `at` = the whole card |
| `formula` | `parts`: list of strings, shown in one line | part index from 0 |
| `array` | `values` (use `null` for an empty cell), `base` (index of the first cell, 0 or 1), `showIndex` (default true) | index (counting from `base`) |
| `string` | `values`: a string or a list of characters, `base` | index |
| `grid` | `values`: list of rows (use `"∞"` for infinity), `base`, `rowHeaders`, `colHeaders` | `[row, col]` |
| `graph` | `nodes`: `[{"id": "A", "x": 10, "y": 50}]` (x, y from 0 to 100), `edges`: `[{"from": "A", "to": "B", "w": 3}]`, `directed`, optional `width`, `height` | node id `"A"`, or edge `"A-B"` (its weight can be a `compute` source) |
| `tree` | `nodes`: `[{"id": "1"}, {"id": "2", "parent": "1"}]`, laid out automatically | node id, or edge `"1-2"` |
| `vars` | `items`: `[["n", 45], ["ans", 0]]` (use `""` for "not known yet") | variable name |
| `list` | `rows`: `[{"head": "1", "items": [2, 3]}]` (rows can also be created by `append`) | row head `"1"`, or item `["1", 0]` |
| `code` | `lang` (default `codeLang`), starts empty | line number from 1 |
| `term` | starts empty; shows program input and output. Put it in `main` (the `side` column already holds the code) | — |

Long code: while lines are highlighted (`lines`), the code box scrolls to them at full size. With no highlight, the whole program is shrunk to fit, so for code longer than about 25 lines `hide` the code in the `test` section and let `term` take the room.

Sizes: arrays up to about 20 cells, grids up to about 12×12, graphs up to about 12 nodes stay readable. For bigger data, show a small example and say the real size in words.

## 4. Animation components (use these first)

Each one is a whole, fixed animation made of many small moves. They look the same with every agent, so **always prefer them** to building the same thing from basic actions. `references/animations.md` says which one fits which sentence.

| op | fields | what the viewer sees |
|---|---|---|
| `compute` | `sources`: list of `{"id", "at"}`; `expr`: e.g. `"{0} + {1}"` (numbers, `+ - * / // %`, `min()`, `max()`); optional `into: {"id", "at"}`, `keep: "min"/"max"`, `result`, `label`, `slot`, `keepCalc` | a working-out box opens with `? + ?`; each source lights up and its value **flies** into its place; `= result` is written; with `into` the result flies into the target. With `keep`, the old target value flies in too, `<` / `>` is written, the winner turns green, and the target changes only if the new value wins (otherwise it blinks). The result is computed by the player and checked: if you give `result` and it is wrong, the check fails |
| `fill` | `id`, `at` (the cell to fill), `sources`, `expr`, optional `keep`, `result` | the target cell turns pink, then `compute` into it: the standard "fill one cell of the table from earlier cells" |
| `relax` | `graph`, `path` (node ids in order, e.g. `["1", "3", "2"]`), `sources`, `expr`, `into`, optional `keep` (default `"min"`), `keepPath` | shortest paths: the route is **drawn segment by segment** on the graph, then `compute` with `keep: "min"` updates the table, then the route is erased (or turns green with `keepPath` when it won) |
| `scan` | `id` (array/string), `from`, `to`, optional `skip` (indices passed over, e.g. decided cells), `name` (pointer name, default `i`), `pause`, `keepPointer`, `auto` | a pointer walks over the cells, each cell outlined while it is looked at; one cell per press, or all in one press with `"auto": true` |
| `count` | `id`, `at`: list of things to count, **or** `paths`: list of routes (node id lists) on a graph; optional `var: {"id", "at"}` (a vars item that shows 1, 2, 3 …), `mark`, `pause`, `auto` | things light up one by one (routes are drawn one by one) while the counter goes up; one per press, or all in one press with `"auto": true` |
| `pick` | `id` (array/string/vars), `among`: the candidate cells (leave out the decided ones), optional `keep` (`"min"` default / `"max"`), `result` (checked), `name`, `auto` | a pointer looks at each candidate in turn (decided cells are passed over), then the smallest (largest) turns pink: "among the undecided, the smallest is …" |

## 5. Basic actions (`op`)

| op | fields | animation |
|---|---|---|
| `show` / `hide` | `id` | appears piece by piece (cells one by one, a formula term by term, a graph node by node and then edge by edge) / fades away while the rest glides into the free space |
| `place` | `id`, `slot` | the component **glides** to another slot (magic move), e.g. the table moves to the left when the code appears |
| `set` | `id`, `at`, `value` | the old value rolls out, the new one rolls in (cell, variable, formula part, a note above a graph node; on a card: the text fades to the new text) |
| `pink` | `id`, `at` | **the one thing being talked about now**. At most one pink thing on screen at any moment |
| `green` | `id`, `at`, `means` | a lasting state (decided, visited, correct); may be several. `means` names its row in the storyboard's Looks table |
| `white` | `id`, `at` | lightly outline things being compared or looked at |
| `dim` | `id`, `at` (or no `at` = whole component), `means` | out of the game / not used any more; `means` names its row in the Looks table |
| `plain` | `id`, `at` | remove pink/green/white/dim from these |
| `clearPink` | — | remove every pink mark |
| `blink` | `id`, `at` | blinks slowly twice: "look here" |
| `move` | `id`, `at`, `from: {"id", "at"}`, optional `value` | a value **flies** from one place to another and lands there |
| `pointer` | `id`, `at`, `name` (`at: null` removes it) | a named pointer under an array/string cell; moving it makes it glide |
| `push` / `pop` / `shift` | `id`, `value` | a cell drops in at the end / leaves from the end / leaves from the front while the rest slide over (stacks and queues) |
| `swap` | `id`, `at: [i, j]` | the two cells change places with a glide |
| `append` | `id`, `row`, `value` (a value or a list) | items slide in at the end of a `list` row; creates the row if it does not exist |
| `write` | `id` (formula), `parts`: list | new terms are written onto the end of a formula one by one ("write the equation while saying it") |
| `code` | `id`, `text` | the whole program so far; lines kept from before stay, others glide apart, new lines **type in character by character**. Always send the **whole** program so far |
| `lines` | `id`, `lines`: `[from, to]` or `null` | highlight the lines being talked about (the box scrolls to them) |
| `fade` | `id`, `lines` | fade lines that are not the point right now |
| `print` | `id`, `text`, `kind`: `"in"` or `"out"` | a line types into a `term` |
| `clear` | `id` | empty a `term` / `array` / `string` / `formula` |
| `draw` | `id` (graph/tree), `path`: node ids, optional `mark` (`white`, `green`, `pink`), `name` | a thick line is drawn along the route, segment by segment; it stays until `erase` |
| `erase` | `id`, `name` | the drawn route fades away |
| `walk` | `id` (graph/tree), `path` | a dot travels along the route (nothing stays) |
| `arrow` | `from: {"id", "at"}`, `to: {"id", "at"}`, optional `label`, `mark`, `name` | a curved arrow is drawn from one thing to another, also across components ("this edge gives this cell", "f[i] belongs to step i"); cells in the same row get an arc over the top |
| `unarrow` | `name` (or none = all) | the arrow fades away |
| `wait` | `sec` | a pause (part of the previous press) |

Every action may also have `words` (the subtitle words it acts out) and `auto` (play without a press), see section 2. `green` and `dim` must have `means`; `white` and `pink` may have it when they show a row of the Looks table.

Several targets at once (marks only): give `at` a list of addresses. For `array`/`string`/`vars`/`graph` add `"many": true` (`"at": [1, 2], "many": true`); for `grid` and `list` items a list of pairs is enough (`"at": [[1, 2], [1, 3]]`).

## 6. `verify`: everything is computed, nothing from memory

```json
"verify": {
  "solution": "solution.cpp",
  "tests": [{"in": "4\n", "out": "5\n"}],
  "stress": {"gen": "gen.py", "brute": "brute.py", "rounds": 300},
  "trace": {"program": "trace.py", "input": ""}
}
```

Paths are relative to the lesson file. Put all of them in one folder.

- `solution`: the final program. The code shown on screen at the end must be **exactly** this file.
- `tests`: the samples from the problem plus your own edge cases (smallest, largest, special). Output is compared token by token.
- `stress`: `gen` prints one random input for the seed given as its first argument; `brute` is a slow, obviously correct solution. Both can be any supported language (Python is easiest).
- `trace`: a program that prints JSON `{label: {componentId: value}}`: the values the walkthrough draws, computed by code. The checker compares them with what the steps really draw at the end of those steps. Value shapes: array/string/grid → list (empty cells `null`, infinity `"∞"`); vars → `{"name": value}`; list → `{"head": [items]}`; graph/tree → `{"nodeId": note}`. Label every important moment of the walkthrough (each filled cell or each round), not just the end.
- `compute`/`fill`/`relax` results are calculated by the player from the values on screen, so a wrong table cell shows up as a wrong result and the trace check catches it.
- `term` contents are also run: the output you show after an input must be what the solution prints for it.
- `"style": "user"` skips the formatter check when the user asked for their own style.
