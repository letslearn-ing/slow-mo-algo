"""Estimate usage (tokens) and time for a lesson before writing it.

    python estimate.py --steps 70 [--lang cpp] [--code-lines 30] [--image]

--steps       planned number of steps (one sentence each) from your outline
--code-lines  lines of the final program
--image       the problem came as an image

The numbers are rough ranges from the size of the files you will write and the
check-and-fix rounds; tell the user they are estimates.
Standard library only.
"""
import argparse
import os
import sys

# v0.6: five passes per sentence (script, review, storyboard, lesson, fixes). Measured on
# references/example-graph: per sentence about 30 tokens of script, 45 of review, 75 of storyboard,
# 240 of lesson JSON; x1.6 for the reasoning around them.
TOKENS_PER_STEP = 600
CLAIMS = 1200               # claims program + its runs
PROGRAMS_PER_LINE = 12      # solution, brute, gen, trace, roughly 3x the solution size
FIX_ROUNDS = (1, 4)         # check runs per pass; each round re-reads the report and patches a file
CONTEXT_PER_ROUND = 0.35    # share of the lesson re-sent per fix round
BYTES_PER_TOKEN = 3.2       # mixed Chinese / English / JSON
HERE = os.path.dirname(os.path.abspath(__file__))
READ_FILES = ["SKILL.md", "references/teaching-rules.zh.md", "references/files.md", "references/storyboard-rules.md",
              "references/animations.md", "references/components.md", "references/code-style.md",
              "references/example-graph/script.md", "references/example-graph/claims.py",
              "references/example-graph/storyboard.md", "references/example-graph/lesson.json"]


def read_skill():
    """tokens of everything the workflow tells the agent to read once"""
    total = 0
    for f in READ_FILES:
        try:
            total += os.path.getsize(os.path.join(HERE, "..", f))
        except OSError:
            pass
    return int(total / BYTES_PER_TOKEN)


OUTPUT_TOKENS_PER_MIN = (1500, 6000)  # slow/fast agents incl. tool calls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, required=True)
    ap.add_argument("--code-lines", type=int, default=30)
    ap.add_argument("--image", action="store_true")
    a = ap.parse_args()
    lesson = a.steps * TOKENS_PER_STEP
    programs = a.code_lines * PROGRAMS_PER_LINE * 3 + CLAIMS
    READ_SKILL = read_skill()
    out_lo = lesson + programs
    out_hi = int((lesson + programs) * 1.6)
    inp_lo = READ_SKILL + (1500 if a.image else 0) + int(lesson * CONTEXT_PER_ROUND * FIX_ROUNDS[0]) * 3
    inp_hi = READ_SKILL + (1500 if a.image else 0) + int(lesson * CONTEXT_PER_ROUND * FIX_ROUNDS[1]) * 6
    total_lo, total_hi = out_lo + inp_lo, out_hi + inp_hi
    t_lo = max(3, round(out_lo / OUTPUT_TOKENS_PER_MIN[1] + 2))
    t_hi = round(out_hi / OUTPUT_TOKENS_PER_MIN[0] + 8)

    def k(x):
        return f"{x / 1000:.0f}k"
    print(f"steps: {a.steps}")
    print(f"output tokens:  {k(out_lo)} - {k(out_hi)}")
    print(f"total tokens (input + output, not counting your agent's own context): {k(total_lo)} - {k(total_hi)}")
    print(f"time: about {t_lo} - {t_hi} minutes")


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        try:
            _s.reconfigure(errors="replace")
        except AttributeError:
            pass
    main()
