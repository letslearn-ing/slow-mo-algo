# Storyboard rules: planning the picture before writing the lesson

The script says **what** is said. The storyboard (`storyboard.md`, format in `files.md` §4) decides, sentence by sentence, **what the viewer sees**. Write it after `script.md` passes, before `lesson.json`. The lesson then only encodes the storyboard; `check.py` compares the two.

Read `animations.md` (meaning → animation) while you write. The worked examples (`references/example*/storyboard.md`) show the level of detail expected.

## 1. Before the sentences: elements and looks

**Elements.** List every thing that will be on stage: the problem card, the example (graph, array, table …), helper boxes (variables, counters), formula, code, terminal. For each: type, slot, the first sentence that needs it and the last.
- One element carries through several scenes where it can (the example graph stays while distances are filled in, then moves aside for the code), rather than new copies.
- Things appear when first mentioned, and leave (`hide`) right after the last sentence that needs them. A box of numbers that nothing refers to any more is noise: hide it.
- Use what the player has; do not plan pictures it cannot draw (`components.md`).

**Looks.** Every lasting state gets **one** look for the whole lesson, written in the table:
- typical meanings: visited / decided (green), candidate / being compared (white), the one being talked about (pink, never a lasting state), out of the game (dim);
- if a state shows on two elements (the graph node and its cell in the array), the look names both, and both change in the same sentence;
- never two looks for one meaning (decided = green in one round and dim in the next), never one look for two meanings.

Pink is not a state: it is "the thing this sentence is about" and leaves when the sentence moves on.

## 2. Each sentence: answer these eight questions

1. **What does it really mean here?** Not the words, the point in context: "C is final because every other way starts with 4 metres" rather than "C is decided". Write it in `means`.
2. **What is the most direct picture of that?** Look it up in `animations.md`. Act it out with the things of the example themselves (the node, the cell, the route), not with text or symbols. A sentence describing a process (adding, comparing, walking, choosing, counting) shows the process, in the order of the words.
3. **Which words does each action belong to?** Every action is tied to the words it acts out (`words` in the lesson); they light up in the subtitle as it plays.
4. **Where is pink, and when does it leave?** Exactly the thing being talked about; one thing at a time; a small spot (a cell, a node, a few words), never most of the picture. If the sentence talks about "the smallest of the undecided", the pink goes to that one cell or node, not to a formula that happens to contain "min".
5. **Where is the viewer looking when the sentence starts?** If the action happens elsewhere, first draw the eye there (a mark or a blink on the place) before anything moves.
6. **Do the picture and the words state the same thing under the same condition?** Every number on screen is one this sentence (or the scene) talks about. "Among the undecided" means decided cells are skipped by the pointer, not looked at. "Count them" means each one is counted on screen.
7. **What did the previous sentences leave on stage, and is it still needed?** Look ahead a few sentences too: will the same animation repeat? Will an element be needed again soon (keep it, and write `keep:` with the sentence that needs it) or not for a long time (hide it, show it again later)?
8. **Is it big and clear enough?** What the viewer must notice: blink it, or do it twice, or dim the rest.

## 3. Rules that hold for every scene

- **One action per press.** A sentence may need several presses; each does one visible thing.
- **Show the process, never jump to the result.** A sum shows its numbers flying in; a route is drawn segment by segment; a choice among candidates looks at each candidate.
- **The same thing moves; it is not replaced.** A value travels to its new place; a component glides to a new slot.
- **Compare side by side**: keep both things on screen.
- **Reading the problem**: underline in the problem card the words being read, and act them out on the example as soon as the example is on screen.
- **A formula is written while it is said**, term by term, after the sentences that explain each term; when the example is put into it, the numbers fly in from the cells.
- **Code**: the code is the main thing; the picture on the other side (the table, the array) helps the viewer read it, and the cell matching the highlighted line lights up.
- **Every round of an algorithm is shown completely** in the picture (choose, then update every neighbour), even when the words of later rounds are shorter.

## 4. Checklist before `check_storyboard.py`

- [ ] Every sentence of the script has a block with `means`, `eye`, `pink`, `acts`, `hide`.
- [ ] Every element appears in its `from` sentence and is hidden right after its `to` sentence.
- [ ] Every lasting state has one row in Looks; none is drawn two ways.
- [ ] Every `pink` is the thing the words talk about, in that sentence.
- [ ] Every number on screen is one these words are about; "among the undecided" skips the decided; "there are N" is counted.
- [ ] No element sits on stage for six or more sentences without being used.
