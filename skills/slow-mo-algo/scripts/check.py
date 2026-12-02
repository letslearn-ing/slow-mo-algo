"""Strong checks for a lesson JSON. Nothing is built until this passes.

    python check.py lesson.json

ERROR  must be fixed.
WARN   fix it, or explain in your reply to the user why it is right.
Standard library only.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lesson as L  # noqa: E402
import run as R  # noqa: E402

# Generic filler that makes explanations sound machine-written.
FILLER_ZH = ["值得注意的是", "众所周知", "综上所述", "总而言之", "不难发现", "显而易见", "让我们一起",
             "接下来让我们", "本质上", "核心在于", "至关重要", "深入理解", "首先我们需要", "希望对你有帮助",
             "非常重要的是", "简而言之"]
FILLER_EN = ["let's dive", "dive into", "delve", "it's worth noting", "it is worth noting", "in conclusion",
             "needless to say", "as we all know", "obviously", "crucial", "in summary", "essentially",
             "hope this helps", "without further ado"]
LIGHT_ZH = ["哈", "朋友"]
LIGHT_EN = ["friend", "friends", "folks"]
ZH_MAX = 42      # characters in one subtitle (code in backticks counts by visible length)
EN_MAX = 26      # words in one subtitle


class Report:
    def __init__(self):
        self.errors, self.warns, self.notes = [], [], []

    def err(self, m):
        self.errors.append(m)

    def warn(self, m):
        self.warns.append(m)

    def note(self, m):
        self.notes.append(m)


# ---------------- subtitles ----------------

def zh_len(s):
    s = re.sub(r"`([^`]*)`", r"\1", s)
    return len(re.sub(r"\s", "", s))


def check_say(lesson, rep):
    lang = lesson["lang"]
    steps = lesson["steps"]
    light = 0
    yixia = 0
    for i, st in enumerate(steps, 1):
        say = st.get("say")
        if not isinstance(say, str) or not say.strip():
            rep.err(f"第 {i} 步没有字幕 / step {i}: empty say")
            continue
        plain = re.sub(r"`[^`]*`", "", say)
        if "\n" in say:
            rep.err(f"第 {i} 步：字幕里有换行，一步只说一句 / step {i}: one sentence per step")
        if "→" in plain or "->" in plain or "=>" in plain:
            rep.err(f"第 {i} 步：字幕里不用箭头，用话说出来 / step {i}: no arrows in subtitles")
        if lang == "zh":
            n = zh_len(say)
            if n > ZH_MAX:
                rep.err(f"第 {i} 步：字幕 {n} 个字，超过 {ZH_MAX}，拆成两步 / step {i}: too long")
            if len(re.findall(r"[。！？]", plain.rstrip("。！？"))) > 0:
                rep.err(f"第 {i} 步：一步里有两句话，拆开 / step {i}: two sentences")
            m = re.match(r"^[^，。！？：]{1,8}：", plain)
            if m:
                rep.warn(f"第 {i} 步：句首「{m.group(0)}」像标签，改成一句完整的话 / step {i}: label-style colon")
            for w in FILLER_ZH:
                if w in plain:
                    rep.err(f"第 {i} 步：「{w}」是套话，删掉或换成具体的话 / step {i}: filler")
            light += sum(plain.count(w) for w in LIGHT_ZH)
            yixia += plain.count("一下")
        else:
            words = len(plain.split())
            if words > EN_MAX:
                rep.err(f"step {i}: {words} words, over {EN_MAX}; split it")
            if re.search(r"[.!?]\s+[A-Z]", plain):
                rep.err(f"step {i}: two sentences in one step; split it")
            low = plain.lower()
            for w in FILLER_EN:
                if w in low:
                    rep.err(f"step {i}: filler phrase '{w}'")
            light += sum(len(re.findall(r"\b%s\b" % w, low)) for w in LIGHT_EN)
    n = len(steps)
    cap = max(2, n // 25)
    if light > cap:
        rep.warn(f"轻松的说法（{'、'.join(LIGHT_ZH if lang == 'zh' else LIGHT_EN)}）用了 {light} 次，{n} 步里最多 {cap} 次 / casual words too frequent")
    if lang == "zh" and yixia > max(2, n // 20):
        rep.warn(f"「一下」用了 {yixia} 次，偏多 / '一下' used {yixia} times")


# ---------------- structure ----------------

def check_sections(lesson, rep):
    seen = []
    for i, st in enumerate(lesson["steps"], 1):
        s = st.get("section")
        if s not in L.SECTIONS:
            rep.err(f"第 {i} 步的 section 不对：{s!r}（可用 / allowed：{', '.join(L.SECTIONS)}）")
            continue
        if not seen or seen[-1] != s:
            if s in seen:
                rep.err(f"第 {i} 步：段落 {s} 前面已经出现过，同一段要连在一起 / section {s} is split")
            seen.append(s)
    skip = lesson.get("skip", {})
    for s in L.SECTIONS:
        if s not in seen and s not in skip:
            rep.err(f"少了 {s} 这一段；确实不需要就在 skip 里写理由 / section {s} missing (or give a reason in skip)")
    order = [s for s in L.SECTIONS if s in seen]
    if seen != order:
        rep.err(f"段落顺序要是 {' → '.join(order)}，现在是 {' → '.join(seen)} / sections out of order")
    if seen and seen[0] != "problem":
        rep.err("第一段要是 problem / first section must be problem")


CALC_ZH = re.compile(r"(\d+|\])\s*(加上|加|减去|减|乘以|乘|除以)\s*(-?\d+|[A-Za-z_]+\s*\[)")
CALC_EN = re.compile(r"(\d+|\])\s+(plus|minus|times|divided by)\s+(-?\d+|[A-Za-z_]+\s*\[)", re.I)
PATH_ZH = re.compile(r"这样走|走一遍|绕|路线|这条路|一条路|那条路")
PATH_EN = re.compile(r"\b(route|path|walk|walks|go around)\b", re.I)
SHOWS_CALC = {"compute", "fill", "relax", "write", "move"}
SHOWS_PATH = {"draw", "walk", "relax"}


def _ids_in(item, out):
    if isinstance(item, list):
        for x in item:
            _ids_in(x, out)
    elif isinstance(item, dict):
        for k, v in item.items():
            if k in ("id", "graph") and isinstance(v, str):
                out.add(v)
            elif isinstance(v, (dict, list)):
                _ids_in(v, out)


def _op_names(step):
    names = []
    for a in step.get("do", []):
        if isinstance(a, list):
            names += [x.get("op") for x in a if isinstance(x, dict)]
        elif isinstance(a, dict):
            names.append(a.get("op"))
    return names


def _common(a, b):
    """longest piece of a that also appears in b (spaces ignored at the ends)"""
    best = ""
    for i in range(len(a)):
        for j in range(i + len(best) + 1, len(a) + 1):
            if a[i:j] in b:
                if len(a[i:j].strip()) > len(best):
                    best = a[i:j].strip()
            else:
                break
    return best


def check_frames(lesson, init, frames, rep):
    lang = lesson["lang"]
    run_len = {}
    problem_text = " ".join(str(c.get("text", "")) + " " + str(c.get("title", ""))
                            for c in lesson["components"].values() if c.get("type") == "card")
    problem_text += " " + json.dumps(lesson.get("problem", ""), ensure_ascii=False)
    has_graph = any(c.get("type") in ("graph", "tree") for c in lesson["components"].values())
    said = ""
    total = 0.0
    nbeats = 0
    for i, fr in enumerate(frames, 1):
        step = lesson["steps"][i - 1]
        st = fr["state"]
        # pink: at most one at every moment
        worst = []
        for b in fr["beats"]:
            pk = L.pink_items(b["state"])
            if len(pk) > len(worst):
                worst = pk
            total += b["dur"]
        nbeats += len(fr["beats"])
        if len(worst) > 1:
            rep.err(f"第 {i} 步：同时有 {len(worst)} 处粉色 {worst}，粉色只给正在说的那一个 / step {i}: more than one pink")
        pinks = L.pink_items(st)
        for p in pinks:
            run_len[p] = run_len.get(p, 0) + 1
            if run_len[p] == 6:
                rep.warn(f"第 {i} 步：{p} 已经粉了 6 步，说完它就该退 / step {i}: {p} pink for 6 steps")
        for p in list(run_len):
            if p not in pinks:
                del run_len[p]
        if not any(not c["hidden"] for cid, c in st.items() if not cid.startswith("_")):
            rep.warn(f"第 {i} 步：画面上什么都没有 / step {i}: empty stage")
        say = step.get("say", "")
        plain = re.sub(r"`([^`]*)`", r"\1", say)
        ops = set(_op_names(step))
        sec = step.get("section")
        # the process must be animated, not just the result
        if not step.get("do") and i > 1:
            if sec == "derive":
                rep.warn(f"第 {i} 步：推导里这一句画面不动；每一句说的事都要在画面上演出来 / step {i}: nothing moves")
            else:
                rep.note(f"第 {i} 步没有画面动作 / step {i} has no action")
        calc_re = CALC_ZH if lang == "zh" else CALC_EN
        if sec in ("problem", "derive", "mistake", "test") and calc_re.search(plain) and not (ops & SHOWS_CALC):
            rep.err(f"第 {i} 步：字幕在算（{calc_re.search(plain).group(0)}），画面却没有演算的过程；"
                    f"用 compute / fill（数从格子飞进算式、算出结果、再飞回去），见 references/animations.md / "
                    f"step {i}: a calculation is said but not animated")
        path_re = PATH_ZH if lang == "zh" else PATH_EN
        if has_graph and sec in ("problem", "derive", "mistake") and path_re.search(plain) and not (ops & SHOWS_PATH) \
                and not any(p for b in fr["beats"] for c in b["state"].values() for p in c.get("paths", [])):
            rep.warn(f"第 {i} 步：字幕说到走路线（{path_re.search(plain).group(0)}），画面上没有画线；"
                     f"用 draw / walk / relax / step {i}: a route is said but not drawn")
        # reading the problem: underline the words in the problem card
        if sec == "problem":
            cards = {cid: c for cid, c in st.items() if c.get("type") == "card" and not c["hidden"]}
            marked = any(isinstance(x, dict) and x.get("id") in cards and isinstance(x.get("at"), (str, list)) and x.get("at") not in ("*",)
                         for x in _actions(step))
            hit = next((m for c in cards.values() for m in [_common(plain, str(c.get("text", "")))] if len(m.replace(" ", "")) >= (6 if lang == "zh" else 14)), None)
            if hit and not marked:
                rep.warn(f"第 {i} 步：这一句在读题（「{hit}」），在题目卡片上把这段字画出来：white 加 at 写卡片里的原文 / "
                         f"step {i}: reading the problem: underline these words in the card (white with at = the exact text)")
        for a in step.get("do", []):
            if isinstance(a, list):
                n = sum(1 for x in a if isinstance(x, dict) and x.get("op") in ("set", "move", "push", "append"))
                if n >= 3:
                    rep.warn(f"第 {i} 步：[ ] 里同时改了 {n} 处，观众看不清；拆开一个接一个做 / step {i}: {n} changes at once")
        # numbers in the subtitle should be visible (at some moment of this step) or in the problem
        visible = "\n".join(L.visible_text(b["state"]) for b in fr["beats"])
        for num in set(re.findall(r"(?<![A-Za-z_])\d+(?:\.\d+)?", say)):
            if num in visible or num in problem_text or num in said:
                continue
            if len(num) == 1:
                rep.note(f"第 {i} 步：字幕里的 {num} 画面上没有 / step {i}: {num} not on screen")
                continue
            rep.warn(f"第 {i} 步：字幕里的 {num} 画面上看不到，也不在题目里 / step {i}: {num} not visible")
        said += " " + say
    used = set()
    for s in lesson["steps"]:
        _ids_in(s.get("do", []), used)
    for cid in lesson["components"]:
        if cid not in used:
            rep.warn(f"部件 {cid} 从来没用过 / component {cid} never used")
    rep.note(f"共 {nbeats} 个小动作，平均每句 {nbeats / max(len(frames), 1):.1f} 个；全部播完约 {total / 60:.1f} 分钟（不算读字幕） / "
             f"{nbeats} beats, {total / 60:.1f} min of animation")


# ---------------- code ----------------

def _read(base, rel):
    p = os.path.join(base, rel)
    with open(p, encoding="utf-8") as f:
        return p, f.read()


def check_code(lesson, init, frames, base, rep):
    v = lesson.get("verify")
    if not v:
        rep.err("缺少 verify（参考代码和测试）/ missing verify")
        return
    final = frames[-1]["state"]
    code_id = v.get("codeId", "code")
    if code_id not in final or final[code_id]["type"] != "code":
        rep.err(f"verify.codeId 指的 {code_id} 不是代码部件 / not a code component")
        return
    try:
        sol_path, sol = _read(base, v["solution"])
    except (KeyError, OSError) as e:
        rep.err(f"读不到参考代码 verify.solution / cannot read solution: {e}")
        return
    shown = L.code_text(final[code_id])
    if [l.rstrip() for l in shown.strip("\n").split("\n")] != [l.rstrip() for l in sol.strip("\n").split("\n")]:
        rep.err("最后画面上的代码和 verify.solution 文件不一致，要逐字相同 / final code on screen differs from solution file")
    # every code step must be a coherent partial program: lines only from the final code or later replaced
    lang = final[code_id]["lang"]
    unverified = []
    try:
        cmd = R.prepare(sol_path, lang)
    except R.ToolMissing as e:
        unverified.append(str(e))
        cmd = None
    except RuntimeError as e:
        rep.err(f"参考代码编译不过 / solution does not compile:\n{e}")
        return
    if cmd:
        tests = v.get("tests", [])
        if not tests:
            rep.err("verify.tests 至少要有题目里的样例 / need at least the sample tests")
        for k, t in enumerate(tests, 1):
            try:
                code, out, err = R.run(cmd, t["in"])
            except subprocess.TimeoutExpired:
                rep.err(f"测试 {k} 超时 / test {k} timed out")
                continue
            if code != 0:
                rep.err(f"测试 {k} 运行出错（返回 {code}）/ test {k} crashed: {err[-500:]}")
            elif not R.same_output(out, t["out"]):
                rep.err(f"测试 {k} 输出不对 / test {k} wrong\n  期望 / expected: {t['out']!r}\n  实际 / got: {out!r}")
        check_terms(final, cmd, rep)
        check_stress(v, base, cmd, rep, unverified)
    check_trace(lesson, v, base, frames, rep, unverified)
    check_format(sol_path, lang, v, rep)
    if unverified:
        if lesson.get("unverified"):
            rep.note("没有运行验证（unverified: true），网页上会标「未经运行验证」/ page will be marked unverified")
        else:
            rep.err("有的检查跑不了：" + "；".join(unverified) +
                    "。先照 INSTALL.md 装环境；装不了就在 lesson 里写 \"unverified\": true / cannot run checks")


def check_terms(final, cmd, rep):
    """Output shown in a term component must be what the solution really prints."""
    for cid, c in final.items():
        if c["type"] != "term" or not c["lines"]:
            continue
        blocks, cur_in, cur_out = [], [], []
        for ln in c["lines"]:
            if ln["kind"] == "in":
                if cur_out:
                    blocks.append((cur_in, cur_out))
                    cur_in, cur_out = [], []
                cur_in.append(ln["text"])
            else:
                cur_out.append(ln["text"])
        if cur_in or cur_out:
            blocks.append((cur_in, cur_out))
        for inp, out in blocks:
            code, got, err = R.run(cmd, "\n".join(inp) + "\n")
            if not R.same_output(got, "\n".join(out)):
                rep.err(f"{cid} 里显示的输出和代码真正的输出不一样 / {cid} shows output the code does not print\n"
                        f"  输入 / input: {inp}\n  画面 / shown: {out}\n  实际 / real: {got!r}")


def check_stress(v, base, cmd, rep, unverified):
    s = v.get("stress")
    if not s:
        rep.warn("没有对拍（verify.stress）。数据范围大的题一定要有暴力解法对拍 / no stress test")
        return
    try:
        gen = R.prepare(os.path.join(base, s["gen"]))
        brute = R.prepare(os.path.join(base, s["brute"]))
    except R.ToolMissing as e:
        unverified.append(str(e))
        return
    except (RuntimeError, KeyError) as e:
        rep.err(f"对拍程序有问题 / stress setup failed: {e}")
        return
    rounds = int(s.get("rounds", 300))
    for seed in range(1, rounds + 1):
        _, data, gerr = R.run(gen + [str(seed)], "")
        if not data.strip():
            rep.err(f"生成器没有输出（种子 {seed}）/ generator printed nothing: {gerr[-300:]}")
            return
        _, a, _ = R.run(cmd, data)
        _, b, _ = R.run(brute, data)
        if not R.same_output(a, b):
            rep.err(f"对拍不一致（种子 {seed}）/ stress mismatch at seed {seed}\n  输入 / input:\n{data[:600]}\n"
                    f"  解法 / solution: {a[:300]!r}\n  暴力 / brute: {b[:300]!r}")
            return
    rep.note(f"对拍 {rounds} 组全部一致 / stress: {rounds} rounds agree")


def _comp_value(c):
    t = c["type"]
    if t in ("array", "string", "grid"):
        return c["values"]
    if t == "vars":
        return {n: v for n, v in c["items"]}
    if t == "list":
        return {r["head"]: r["items"] for r in c["rows"]}
    if t in ("graph", "tree"):
        return c["notes"]
    return None


def _norm(x):
    if isinstance(x, list):
        return [_norm(y) for y in x]
    if isinstance(x, dict):
        return {str(k): _norm(y) for k, y in x.items()}
    return None if x is None else str(x)


def check_trace(lesson, v, base, frames, rep, unverified):
    """Numbers drawn during the walkthrough must come from a program, not from memory."""
    tr = v.get("trace")
    labels = {st["label"]: i for i, st in enumerate(lesson["steps"]) if st.get("label")}
    if not tr:
        rep.err("没有 verify.trace：推导里画的数要由程序算出来再核对 / missing trace")
        return
    try:
        cmd = R.prepare(os.path.join(base, tr["program"]))
    except R.ToolMissing as e:
        unverified.append(str(e))
        return
    except (RuntimeError, KeyError) as e:
        rep.err(f"trace 程序有问题 / trace program failed: {e}")
        return
    code, out, err = R.run(cmd, tr.get("input", ""))
    try:
        expect = json.loads(out)
    except json.JSONDecodeError:
        rep.err(f"trace 程序要输出 JSON / trace must print JSON: {out[:300]!r} {err[-300:]}")
        return
    if not expect:
        rep.err("trace 输出是空的 / trace printed nothing to compare")
        return
    checked = 0
    for label, comps in expect.items():
        if label not in labels:
            rep.err(f"trace 里的 {label} 在 steps 里找不到 label / no step with label {label}")
            continue
        st = frames[labels[label]]["state"]
        for cid, want in comps.items():
            if cid not in st:
                rep.err(f"trace 的 {label} 里的部件 {cid} 不存在 / no component {cid}")
                continue
            got = _comp_value(st[cid])
            if isinstance(want, dict) and isinstance(got, dict):
                bad = {k: (got.get(str(k)), w) for k, w in want.items() if _norm(got.get(str(k))) != _norm(w)}
            else:
                bad = None if _norm(got) == _norm(want) else {"*": (got, want)}
            if bad:
                rep.err(f"第 {labels[label] + 1} 步（{label}）{cid} 画的和程序算的不一样 / drawn values differ from trace: "
                        f"{json.dumps(bad, ensure_ascii=False)[:400]}（画面, 程序 / drawn, computed）")
            checked += 1
    labelled = len(labels)
    if checked:
        rep.note(f"trace 核对了 {checked} 处 / trace checked {checked} snapshots")
    if labelled and len(expect) < labelled:
        rep.warn(f"有 {labelled} 个 label，trace 只核对了 {len(expect)} 个 / some labels are not checked")


def check_format(path, lang, v, rep):
    if v.get("style") == "user":
        rep.note("用户指定了代码风格，没有做排版检查 / user style: format check skipped")
        return
    if lang == "cpp":
        cf = shutil.which("clang-format")
        if not cf:
            rep.note("没有 clang-format，C++ 排版没检查 / clang-format missing")
            return
        style = os.path.join(os.path.dirname(HERE), "assets", "google.clang-format")
        r = subprocess.run([cf, f"--style=file:{style}", path], capture_output=True, text=True)
        if r.returncode != 0:  # very old clang-format without file:<path>
            r = subprocess.run([cf, "--style={BasedOnStyle: Google, SortIncludes: false}", path],
                               capture_output=True, text=True)
        with open(path, encoding="utf-8") as f:
            src = f.read()
        if r.returncode == 0 and r.stdout != src:
            rep.err("C++ 代码排版不对（用 assets/google.clang-format 排一遍会变）/ not Google formatted: run clang-format --style=file:assets/google.clang-format -i FILE")
    elif lang == "go":
        g = shutil.which("gofmt")
        if not g:
            rep.note("没有 gofmt / gofmt missing")
            return
        r = subprocess.run([g, "-l", path], capture_output=True, text=True)
        if r.stdout.strip():
            rep.err("Go 代码没有用 gofmt 排过 / not gofmt formatted")
    else:
        rep.note(f"{lang} 没有自动排版检查，照 references/code-style.md 自查 / no formatter check for {lang}")


# ---------------- code steps ----------------

def check_code_steps(lesson, frames, rep):
    """Each code step must say something about the code being shown."""
    for i, st in enumerate(lesson["steps"], 1):
        flat = []
        for a in st.get("do", []):
            flat += a if isinstance(a, list) else [a]
        for a in flat:
            if isinstance(a, dict) and a.get("op") == "code":
                txt = a.get("text", "")
                if "\t" in txt:
                    rep.err(f"第 {i} 步：代码里有 Tab，用空格 / step {i}: tab in code")
                if st.get("section") not in ("code", "mistake", "naive", "test"):
                    rep.warn(f"第 {i} 步：在 {st.get('section')} 段里出代码 / code shown in section {st.get('section')}")


def _actions(step):
    for a in step.get("do", []):
        for x in (a if isinstance(a, list) else [a]):
            if isinstance(x, dict):
                yield x


def check_presses(lesson, frames, rep):
    """One Space = one action. Each action names the words of the subtitle it acts out."""
    for i, st in enumerate(lesson["steps"], 1):
        for a in _actions(st):
            w = a.get("words")
            if w is not None and (not isinstance(w, str) or not w.strip()):
                rep.err(f"第 {i} 步 / step {i}: words 要是字幕里的一段字 / words must be a non-empty piece of the subtitle")
    prs = L.presses(frames)
    spans, problems = L.word_spans(lesson, prs)
    for i, w, kind in problems:
        if kind == "missing":
            rep.err(f"第 {i + 1} 步：words「{w}」在字幕里找不到，要逐字照抄字幕里的一段 / step {i + 1}: words not found in the subtitle")
        else:
            rep.warn(f"第 {i + 1} 步：words「{w}」比前一个动作的字还靠前；动作要按字幕说的先后排 / step {i + 1}: words out of order")
    per, lacking = {}, []
    for p, sp in zip(prs, spans):
        per.setdefault(p["step"], []).append(sp)
    for i, sps in sorted(per.items()):
        if len(sps) > 1 and any(sp is None for sp in sps):
            lacking.append(i + 1)
        if len(sps) > 8:
            rep.warn(f"第 {i + 1} 步要按 {len(sps)} 下空格；一个一个数、一格一格看过去的，给 scan / count 加 \"auto\": true，或者把这句拆开 / "
                     f"step {i + 1} takes {len(sps)} presses: use \"auto\": true on scan/count, or split the sentence")
    if lacking:
        more = "……" if len(lacking) > 10 else ""
        rep.warn(f"这些步要按好几下，但有的动作没写 words（字幕里对应的字不会亮）：第 {', '.join(map(str, lacking[:10]))}{more} 步 / "
                 f"steps with several presses where some action has no words: {lacking[:10]}")
    rep.note(f"按空格共 {len(prs)} 下（{len(lesson['steps'])} 句），一句最多 {max(len(v) for v in per.values())} 下 / "
             f"{len(prs)} presses for {len(lesson['steps'])} sentences")



# ---------------- the plan: script.md and storyboard.md ----------------

IDLE_STEPS = 8


def check_plan(lesson, frames, base, rep):
    """The lesson must follow the script word for word and the storyboard element by element."""
    import check_script as CS
    import check_storyboard as SB
    sp, bp = os.path.join(base, "script.md"), os.path.join(base, "storyboard.md")
    if not os.path.exists(sp) or not os.path.exists(bp):
        rep.err("lesson.json 旁边要有 script.md 和 storyboard.md（先写逐句稿、再写分镜，见 SKILL.md）/ script.md and storyboard.md must be next to lesson.json")
        return
    sub = Report()
    sb, sents = SB.check(bp, sub)
    if sub.errors:
        rep.err(f"分镜还没通过（{len(sub.errors)} 个错误），先跑 check_storyboard.py 改好 / storyboard does not pass check_storyboard.py")
    if sb is None:
        return
    steps = lesson["steps"]
    if len(sents) != len(steps):
        rep.err(f"逐句稿有 {len(sents)} 句，lesson 有 {len(steps)} 步；要一句对一步 / script has {len(sents)} sentences, lesson {len(steps)} steps")
    for i, (s, st) in enumerate(zip(sents, steps), 1):
        if s["say"] != st.get("say"):
            rep.err(f"第 {i} 步的字幕和逐句稿 S{i} 不一样；改稿要先改 script.md 再重新检查 / step {i} differs from script S{i}")
        if s["section"] != st.get("section"):
            rep.err(f"第 {i} 步的 section 和逐句稿不一样 / step {i}: section differs from the script")
    els, looks = sb["elements"], sb["looks"]
    comps = lesson["components"]
    for cid in comps:
        if cid not in els:
            rep.err(f"部件 {cid} 不在分镜的元素表里 / component {cid} is not in the storyboard")
    for cid in els:
        if cid not in comps:
            rep.err(f"分镜的元素 {cid} 在 lesson 里没有声明 / element {cid} not declared")
    # appear and leave when the storyboard says
    for cid, e in els.items():
        if cid not in comps or not e.get("fr"):
            continue
        first = next((i for i, fr in enumerate(frames, 1) if any(not b["state"][cid]["hidden"] for b in fr["beats"])), None)
        if first is None:
            rep.err(f"{cid} 从来没出现过 / {cid} never shown")
        elif first != e["fr"]:
            rep.err(f"{cid} 在第 {first} 步出现，分镜写的是 S{e['fr']} / {cid} appears at step {first}, storyboard says S{e['fr']}")
        if e["tt"] < len(frames):
            gone = e["tt"] + 1
            if not frames[gone - 1]["state"][cid]["hidden"]:
                rep.err(f"{cid} 分镜写用到 S{e['tt']}，第 {gone} 步结束时还在画面上；在第 {gone} 步 hide / hide {cid} in step {gone}")
    # pink only on what the storyboard says
    for i, fr in enumerate(frames, 1):
        b = sb["sents"].get(i, {})
        allowed = SB.pink_list(b.get("pink", ""))
        seen = set()
        for bt in fr["beats"]:
            seen |= set(L.pink_items(bt["state"]))
        for p in sorted(seen):
            cid = re.split(r"[\[:]", p)[0]
            if p.startswith("arrow "):
                continue
            ok = any(p == a or (("[" not in a) and (p.startswith(a + "[") or p.startswith(a + ":"))) for a in allowed)
            if not ok:
                rep.err(f"第 {i} 步：{p} 是粉色，分镜 S{i} 的 pink 没写它（写的是：{', '.join(allowed) or 'none'}）。"
                        f"粉色只给这一句正在说的那一个 / step {i}: {p} is pink but the storyboard does not say so")
    # one look per meaning
    for i, st in enumerate(steps, 1):
        used = {}
        for a in _actions(st):
            op = a.get("op")
            m = a.get("means")
            if op in ("green", "dim") and m is None:
                rep.err(f"第 {i} 步：{op} 要写 means（分镜画法表里的意思，比如 \"settled\"）/ step {i}: {op} needs means")
                continue
            if m is None:
                continue
            lk = looks.get(m)
            if lk is None:
                rep.err(f"第 {i} 步：means「{m}」不在分镜的画法表里 / step {i}: means {m!r} not in the looks table")
                continue
            if op != lk["op"]:
                rep.err(f"第 {i} 步：「{m}」的画法是 {lk['op']}，这里用了 {op} / step {i}: {m} must look like {lk['op']}")
            if a.get("id") not in lk["ids"]:
                rep.err(f"第 {i} 步：「{m}」只画在 {', '.join(lk['ids'])} 上，这里画在 {a.get('id')} / step {i}: {m} drawn on the wrong element")
            used.setdefault(m, set()).add(a.get("id"))
        for m, ids in used.items():
            missing = [x for x in looks[m]["ids"] if x not in ids and x in comps]
            if missing and m in looks and looks[m]["op"] in ("green", "dim"):
                rep.err(f"第 {i} 步：「{m}」要同时画在 {', '.join(looks[m]['ids'])} 上，少了 {', '.join(missing)} / step {i}: {m} also on {missing}")


def check_idle(lesson, frames, rep, kept=None):
    """Nothing stays on the stage for long without being used (unless the storyboard keeps it on purpose)."""
    idle = {}
    kept = kept or {}
    for i, (st, fr) in enumerate(zip(lesson["steps"], frames), 1):
        touched = set(kept.get(i, ()))
        _ids_in(st.get("do", []), touched)
        for a in _actions(st):
            for k in ("from", "to", "var", "into"):
                if isinstance(a.get(k), dict) and isinstance(a[k].get("id"), str):
                    touched.add(a[k]["id"])
        for cid, c in fr["state"].items():
            if cid.startswith("_") or c["hidden"] or c.get("type") in ("code", "card"):
                idle.pop(cid, None)
                continue
            idle[cid] = 0 if cid in touched else idle.get(cid, 0) + 1
            if idle[cid] == IDLE_STEPS:
                rep.warn(f"{cid} 已经连着 {IDLE_STEPS} 步没用到，还留在画面上（到第 {i} 步）；用完就 hide / {cid} unused for {IDLE_STEPS} steps")


def check_counts(lesson, rep):
    """'There are N of them' must be counted on screen."""
    import check_script as CS
    rx = CS.COUNT_ZH if lesson["lang"] == "zh" else CS.COUNT_EN
    steps = lesson["steps"]
    for i, st in enumerate(steps, 1):
        if st.get("section") not in ("problem", "naive", "derive", "mistake"):
            continue
        m = rx.search(re.sub(r"`([^`]*)`", r"\1", st.get("say", "")))
        if not m or int(re.findall(r"\d+", m.group(0))[0]) > 30:
            continue
        near = [steps[j] for j in range(max(0, i - 2), i)]
        if not any(a.get("op") == "count" for s in near for a in _actions(s)):
            rep.warn(f"第 {i} 步说「{m.group(0)}」，画面上要用 count 一个一个数出来 / step {i}: count them on screen")


def run_checks(path):
    rep = Report()
    base = os.path.dirname(os.path.abspath(path))
    try:
        lesson = L.load(path)
        init, frames = L.play(lesson)
    except L.LessonError as e:
        rep.err(str(e))
        return rep, None
    if len(lesson["steps"]) < 20:
        rep.warn(f"只有 {len(lesson['steps'])} 步，讲得可能太粗；每一步推导都要有一步 / very few steps")
    check_sections(lesson, rep)
    check_say(lesson, rep)
    check_frames(lesson, init, frames, rep)
    check_presses(lesson, frames, rep)
    check_code_steps(lesson, frames, rep)
    kept = {}
    bp = os.path.join(base, "storyboard.md")
    if os.path.exists(bp):
        import check_storyboard as SB
        kept = SB.keeps(SB.parse(bp, Report()))
    check_idle(lesson, frames, rep, kept)
    check_counts(lesson, rep)
    if not os.environ.get("SMA_NO_PLAN"):
        check_plan(lesson, frames, base, rep)
    check_code(lesson, init, frames, base, rep)
    return rep, lesson


def run(path, quiet=False):
    rep, _ = run_checks(path)
    if not quiet or rep.errors:
        for m in rep.errors:
            print("ERROR", m)
        for m in rep.warns:
            print("WARN ", m)
    if not quiet:
        for m in rep.notes:
            print("note ", m)
        print(f"\n{len(rep.errors)} 个错误 / errors, {len(rep.warns)} 个警告 / warnings")
        print("通过 / PASS" if not rep.errors else "没通过 / FAIL")
    return not rep.errors


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    return 0 if run(sys.argv[1]) else 1


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        try:
            _s.reconfigure(errors="replace")
        except AttributeError:
            pass
    sys.exit(main())
