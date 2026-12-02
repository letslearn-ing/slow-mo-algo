"""Checks the problem statement and the sentence-by-sentence script, before any picture is planned.

    python check_script.py WORK/problem.md          only the problem (run before asking the user to confirm it)
    python check_script.py WORK/script.md           the script, its sources, the claims and the review

The work folder holds these files with fixed names (see references/files.md):
    problem.md  script.md  claims.py  review.json  trace.<ext>  solution.<ext>

ERROR  must be fixed.
WARN   fix it, or be able to say why it is right.
Standard library only.
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lesson as L  # noqa: E402
import run as R  # noqa: E402
import check as C  # noqa: E402

SECTION_LINE = re.compile(r"^##\s+(\w+)\s*$")
SENT_LINE = re.compile(r"^S(\d+)\s+(.+?)\s*((?:\[[^\[\]]+\]\s*)*)$")
TAG = re.compile(r"\[([^\[\]]+)\]")
TAG_KINDS = {"card", "trace", "claim", "calc", "said", "code", "test"}

# sentences that argue, conclude or count need a source
REASON_ZH = re.compile(r"所以|因此|因为|一定|肯定|必然|不可能|不会再|不会更|只会|总是|永远|一共|总共|全部|所有|每次都|就是答案|最短的是|最小的是|最近的是|最大的是|最长的是|最少的是|最多的是")
REASON_EN = re.compile(r"\b(so|therefore|because|must|always|never|cannot|can't|in total|altogether|the (?:smallest|largest|shortest|longest|nearest) (?:is|one is))\b", re.I)
# statements about how fast something grows: only a claim (a program) can back them
GROWTH_ZH = re.compile(r"翻倍|倍|指数|平方|立方|次方|阶乘|越来越多|爆炸")
GROWTH_EN = re.compile(r"\b(double|doubles|times as|exponential|squared|factorial|explode|grows)\b", re.I)
COUNT_ZH = re.compile(r"(一共|总共|共有|有)\s*(\d+)\s*(个|条|种|次|步|格|段|组)")
COUNT_EN = re.compile(r"\b(\d+)\s+(ways|routes|paths|cells|steps|kinds|items)\b", re.I)

OPS_ZH = [("加上", "+"), ("减去", "-"), ("乘以", "*"), ("除以", "//"), ("加", "+"), ("减", "-"), ("乘", "*")]
OPS_EN = [("divided by", "//"), ("plus", "+"), ("minus", "-"), ("times", "*")]
NUM = r"-?\d+"
CALC_ZH = re.compile(rf"({NUM}(?:\s*(?:加上|减去|乘以|除以|加|减|乘)\s*{NUM})+)\s*(?:等于|得|是|就是)\s*({NUM})")
CALC_EN = re.compile(rf"({NUM}(?:\s+(?:plus|minus|times|divided by)\s+{NUM})+)\s+(?:is|equals|makes|gives)\s+({NUM})", re.I)
CMP_ZH = re.compile(rf"({NUM})\s*(?:米|公里|个|种|级|元|分钟|格|条)?\s*[，,]?\s*比\s*(?:记的|原来的|原来记的|刚才的|前面的)?\s*({NUM}(?:\s*(?:米|公里|个|种|级|元|分钟|格|条)?\s*(?:和|、|，|,)\s*{NUM})*)\s*(?:米|公里|个|种|级|元|分钟|格|条)?\s*(?:都|还|要)?\s*(小|大|少|多|短|长|近|远)")
CMP_EN = re.compile(rf"({NUM})\s+is\s+(smaller|less|shorter|larger|bigger|greater|longer|more)\s+than\s+({NUM}(?:\s*(?:,|and)\s*{NUM})*)", re.I)
LESS = {"小", "少", "短", "近", "smaller", "less", "shorter"}

PROBLEM_FIELDS = ["Description", "Input", "Output", "Limits", "Samples"]
EN_SMALL = {"a", "an", "of", "to", "is", "in", "on", "at", "by", "or", "if", "it", "be", "as", "no", "and", "the",
            "i", "we", "up", "so", "do", "s"}


def find(work, stem):
    hits = sorted(p for p in glob.glob(os.path.join(work, stem + ".*")) if not p.endswith((".md", ".json", ".txt")))
    return hits[0] if hits else None


# ---------------- problem.md ----------------

def read_problem(path, rep):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        rep.err(f"读不到题目 / cannot read problem.md: {e}")
        return "", {}
    parts, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m.group(1).strip()
            parts[cur] = ""
        elif cur:
            parts[cur] += line + "\n"
    return text, parts


def check_problem(path, rep):
    text, parts = read_problem(path, rep)
    if not text:
        return text
    for f in PROBLEM_FIELDS:
        if not parts.get(f, "").strip():
            rep.err(f"problem.md 少了「## {f}」这一节（题目没给就写清楚没给）/ problem.md: section ## {f} is missing or empty")
    inp = parts.get("Input", "")
    lim = parts.get("Limits", "") + "\n" + inp
    names = set(re.findall(r"(?<![A-Za-z0-9_\[])([A-Za-z][A-Za-z0-9_]{0,2})(?![A-Za-z0-9_\(])", inp))
    names = {n for n in names if n.lower() not in EN_SMALL}
    for n in sorted(names):
        ranged = re.search(rf"(≤|<=|<|≥|>=|>|between|在|范围|不超过|不小于|至少|至多|at most|at least)[^\n。；;]{{0,24}}(?<![A-Za-z0-9_]){re.escape(n)}(?![A-Za-z0-9_])"
                           rf"|(?<![A-Za-z0-9_]){re.escape(n)}(?![A-Za-z0-9_])[^\n。；;]{{0,24}}(≤|<=|<|≥|>=|>|between|在|不超过|不小于|至少|至多|at most|at least)", lim)
        if not ranged:
            rep.warn(f"题目输入里的 {n} 没有写范围。原题有就补上；原题没有，就在请用户确认题目时问清楚（例如：是不是正数、最大多少）/ "
                     f"no range given for {n}: copy it from the problem, or ask the user when confirming the problem")
    if not re.search(r"\d", parts.get("Samples", "")):
        rep.warn("样例里没有数据 / Samples look empty")
    return text


# ---------------- script.md ----------------

def parse_script(path, rep):
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError as e:
        rep.err(f"读不到 script.md / cannot read script.md: {e}")
        return []
    out, sec = [], None
    for no, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("# ") or line.startswith(">"):
            continue
        m = SECTION_LINE.match(line)
        if m:
            sec = m.group(1)
            continue
        m = SENT_LINE.match(line.strip())
        if not m:
            rep.err(f"script.md 第 {no} 行格式不对，要写成「S12 字幕 [出处]」/ line {no}: expected 'S12 sentence [source]': {line[:60]}")
            continue
        tags = TAG.findall(m.group(3) or "")
        out.append({"n": int(m.group(1)), "say": m.group(2).strip(), "section": sec, "tags": tags, "line": no})
    for k, s in enumerate(out, 1):
        if s["n"] != k:
            rep.err(f"句子编号要从 S1 连续往下（第 {k} 句写的是 S{s['n']}）/ sentence numbers must run S1, S2, …")
            break
    return out


def flatten(x, pool):
    if isinstance(x, dict):
        for k, v in x.items():
            pool.add(str(k))
            flatten(v, pool)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            flatten(v, pool)
        for i in range(len(x) + 1):
            pool.add(str(i))
    elif x is not None:
        for t in re.findall(r"-?\d+(?:\.\d+)?", str(x)):
            pool.add(t.lstrip("-"))
            pool.add(t)


def run_json(prog, what, rep):
    try:
        cmd = R.prepare(prog)
    except R.ToolMissing as e:
        rep.err(f"{what} 跑不了 / cannot run {what}: {e}")
        return None
    except RuntimeError as e:
        rep.err(f"{what} 编译不过 / {what} does not compile: {e}")
        return None
    try:
        code, out, err = R.run(cmd, "")
    except subprocess.TimeoutExpired:
        rep.err(f"{what} 超时 / {what} timed out")
        return None
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        rep.err(f"{what} 要输出 JSON / {what} must print JSON: {out[:200]!r} {err[-300:]}")
        return None


def eval_chain(text, ops):
    expr = text
    for w, o in ops:
        expr = expr.replace(w, f" {o} ")
    try:
        return L.safe_eval(expr)
    except Exception:
        return None


def check_sentence_math(s, lang, rep):
    """Arithmetic and comparisons said aloud must be right."""
    say = re.sub(r"`[^`]*`", " ", s["say"])
    calc_re, ops = (CALC_ZH, OPS_ZH) if lang == "zh" else (CALC_EN, OPS_EN)
    found = []
    for m in calc_re.finditer(say):
        got = eval_chain(m.group(1), ops)
        found.append(m.group(2))
        if got is None or int(got) != int(m.group(2)):
            rep.err(f"S{s['n']}：「{m.group(0)}」算错了（应该是 {got}）/ S{s['n']}: wrong arithmetic")
    if lang == "zh":
        for m in CMP_ZH.finditer(say):
            a = int(m.group(1))
            for b in map(int, re.findall(NUM, m.group(2))):
                ok = a < b if m.group(3) in LESS else a > b
                if not ok:
                    rep.err(f"S{s['n']}：「{m.group(0)}」大小说反了 / S{s['n']}: wrong comparison")
    else:
        for m in CMP_EN.finditer(say):
            a = int(m.group(1))
            for b in map(int, re.findall(NUM, m.group(3))):
                ok = a < b if m.group(2).lower() in LESS else a > b
                if not ok:
                    rep.err(f"S{s['n']}: '{m.group(0)}' is the wrong way round")
    return found


def check_script(path, rep):
    work = os.path.dirname(os.path.abspath(path))
    sents = parse_script(path, rep)
    if not sents:
        rep.err("script.md 里一句都没有 / no sentences")
        return
    prob_path = os.path.join(work, "problem.md")
    problem = check_problem(prob_path, rep) if os.path.exists(prob_path) else ""
    if not problem:
        rep.err("工作文件夹里要有 problem.md（用户确认过的题目）/ problem.md missing")
    lang = "zh" if sum(1 for s in sents for ch in s["say"] if "一" <= ch <= "鿿") > len(sents) else "en"

    # the same sentence rules as the lesson
    fake = {"lang": lang, "steps": [{"say": s["say"], "section": s["section"]} for s in sents], "skip": {}}
    C.check_say(fake, rep)
    C.check_sections(fake, rep)

    # sources
    pool = set()
    flatten(problem, pool)
    trace_out, claims_out = {}, {}
    tp = find(work, "trace")
    if tp:
        trace_out = run_json(tp, "trace", rep) or {}
        flatten(trace_out, pool)
    else:
        rep.err("工作文件夹里没有 trace 程序 / no trace program in the work folder")
    cp = find(work, "claims")
    if cp:
        claims_out = run_json(cp, "claims", rep) or {}
        if not isinstance(claims_out, dict):
            rep.err("claims 要输出 {编号: {ok, cases, says}} / claims must print {id: {ok, cases, says}}")
            claims_out = {}
        for cid, c in claims_out.items():
            if not isinstance(c, dict) or "ok" not in c:
                rep.err(f"claim {cid} 要写成 {{\"ok\": true/false, \"cases\": 检查了几组, \"says\": \"这条结论\"}}")
                continue
            if c["ok"] is not True:
                rep.err(f"结论 {cid} 不成立：{c.get('says', '')}；{c.get('detail', '')}。改讲解，不改检查 / claim {cid} is false: change the script, not the check")
            if int(c.get("cases", 0) or 0) < 10:
                rep.warn(f"结论 {cid} 只检查了 {c.get('cases', 0)} 种情况；在所有小数据上穷举，至少几十种 / claim {cid}: check more cases")
            flatten(c.get("says", ""), pool)
            flatten(c.get("values", {}), pool)
    for sp in [find(work, "solution")]:
        if sp:
            flatten(open(sp, encoding="utf-8").read(), pool)

    said, cited = set(), set()
    counts_need = []
    for s in sents:
        say, sec, tags = s["say"], s["section"], s["tags"]
        kinds = {}
        for t in tags:
            k, _, v = t.partition(":")
            k = k.strip()
            if k not in TAG_KINDS:
                rep.err(f"S{s['n']}：不认识的出处 [{t}]（可用：{', '.join(sorted(TAG_KINDS))}）/ unknown source tag")
                continue
            kinds.setdefault(k, []).append(v.strip())
        for v in kinds.get("trace", []):
            if v not in trace_out:
                rep.err(f"S{s['n']}：[trace:{v}] 在 trace 的输出里没有这个 label / no such trace label")
        for v in kinds.get("claim", []):
            cited.add(v)
            if v not in claims_out:
                rep.err(f"S{s['n']}：[claim:{v}] 在 claims 的输出里没有 / no such claim")
        for v in kinds.get("said", []):
            m = re.fullmatch(r"S(\d+)", v)
            if not m or int(m.group(1)) >= s["n"]:
                rep.err(f"S{s['n']}：[said:{v}] 要指前面的一句，例如 [said:S3] / said must point to an earlier sentence")
        calc_results = check_sentence_math(s, lang, rep)
        if calc_results and "calc" not in kinds and sec not in ("code", "test"):
            rep.warn(f"S{s['n']}：这句在算数，出处加 [calc] / add [calc] to a sentence that calculates")
        plain = re.sub(r"`([^`]*)`", r"\1", say)
        # every number must come from somewhere
        for num in re.findall(r"(?<![A-Za-z_\d.])\d+(?:\.\d+)?", plain):
            if num in pool or num in said or num in calc_results:
                continue
            if len(num) == 1:
                rep.note(f"S{s['n']}：{num} 找不到出处 / S{s['n']}: no source for {num}")
            else:
                rep.err(f"S{s['n']}：{num} 这个数在题目、trace、claims、代码和前面的句子里都找不到；要由程序算出来 / "
                        f"S{s['n']}: {num} comes from nowhere: compute it in trace or claims")
        said |= set(re.findall(r"\d+(?:\.\d+)?", plain))
        if sec in ("naive", "derive", "mistake", "rule"):
            g = (GROWTH_ZH if lang == "zh" else GROWTH_EN).search(plain)
            if g and "claim" not in kinds:
                rep.err(f"S{s['n']}：说到增长有多快（「{g.group(0)}」），必须有 [claim:…]，由程序在小数据上数出来 / "
                        f"S{s['n']}: a statement about growth needs a [claim:…] checked by a program")
            r = (REASON_ZH if lang == "zh" else REASON_EN).search(plain)
            if r and not (kinds.keys() & {"claim", "trace", "calc", "card", "said"}):
                rep.err(f"S{s['n']}：这句在下结论（「{r.group(0)}」），要写出处：[claim:…]（程序检查过的结论）、[trace:…]、[calc]、[said:S…] / "
                        f"S{s['n']}: a conclusion needs a source tag")
            if re.search(r"所有|全部|都|每一|任何|总是|一定|不可能|all|every|any|always|never|must", plain, re.I) \
                    and re.search(r"所以|因此|因为|so|therefore|because", plain, re.I) \
                    and sec in ("derive", "rule") and "claim" not in kinds:
                rep.warn(f"S{s['n']}：这句在说一条对所有情况都成立的道理；最好写成 claim，让程序在小数据上检查 / "
                         f"S{s['n']}: a general argument: back it with a claim")
        cm = (COUNT_ZH if lang == "zh" else COUNT_EN).search(plain)
        if cm and sec in ("problem", "naive", "derive", "mistake") and int(re.findall(r"\d+", cm.group(0))[0]) <= 30:
            counts_need.append(s["n"])
        if cm and sec in ("problem", "naive", "derive", "mistake"):
            if not (kinds.keys() & {"claim", "trace", "card", "calc"}):
                rep.err(f"S{s['n']}：「{cm.group(0)}」是数出来的，要有 [trace:…] 或 [claim:…] / S{s['n']}: a count needs a source")
    for cid in claims_out:
        if cid not in cited:
            rep.warn(f"结论 {cid} 没有被任何一句引用 / claim {cid} is never cited")
    if counts_need:
        rep.note(f"这些句子在说一共有几个，画面上要一个一个数出来（count）：S{', S'.join(map(str, counts_need))}")
    check_review(work, sents, rep)
    rep.note(f"共 {len(sents)} 句 / {len(sents)} sentences")


def check_review(work, sents, rep):
    """A second reader (another agent if possible) checked every sentence against the problem."""
    p = os.path.join(work, "review.json")
    if not os.path.exists(p):
        rep.err("还没有 review.json：照 SKILL.md 第 6 步，另起一个只看题目和逐句稿的检查，逐句给出结论 / review.json missing")
        return
    try:
        rv = json.load(open(p, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        rep.err(f"review.json 读不了 / bad review.json: {e}")
        return
    if not isinstance(rv, dict) or not isinstance(rv.get("sentences"), list):
        rep.err('review.json 要写成 {"reviewer": "…", "sentences": [{"s": "S1", "say": "…", "verdict": "ok"}]}')
        return
    by = {x.get("s"): x for x in rv["sentences"] if isinstance(x, dict)}
    for s in sents:
        x = by.get(f"S{s['n']}")
        if not x:
            rep.err(f"review.json 里没有 S{s['n']} / S{s['n']} not reviewed")
            continue
        if x.get("say") != s["say"]:
            rep.err(f"S{s['n']} 在检查之后改过，要重新检查这一句 / S{s['n']} changed after the review: review it again")
            continue
        v = str(x.get("verdict", ""))
        if v.startswith("wrong") or v.startswith("unclear"):
            rep.err(f"S{s['n']} 检查的结论是「{v}」：改好这一句，再重新检查 / S{s['n']} was found {v}")
        elif v != "ok" and not v.startswith("fixed"):
            rep.err(f"S{s['n']} 的 verdict 只能是 ok、wrong: …、unclear: … / bad verdict {v!r}")
    if not rv.get("reviewer"):
        rep.warn("review.json 没写是谁检查的（另一个 agent，还是自己重新读的）/ say who reviewed")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    rep = C.Report()
    if os.path.basename(path) == "problem.md":
        check_problem(path, rep)
    else:
        check_script(path, rep)
    for m in rep.errors:
        print("ERROR", m)
    for m in rep.warns:
        print("WARN ", m)
    for m in rep.notes:
        print("note ", m)
    print(f"\n{len(rep.errors)} 个错误 / errors, {len(rep.warns)} 个警告 / warnings")
    print("通过 / PASS" if not rep.errors else "没通过 / FAIL")
    return 0 if not rep.errors else 1


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(errors="replace")
        except AttributeError:
            pass
    sys.exit(main())
