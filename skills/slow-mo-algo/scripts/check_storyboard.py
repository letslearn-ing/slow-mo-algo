"""Checks the storyboard: every sentence planned, one look per meaning, nothing left on stage unused.

    python check_storyboard.py WORK/storyboard.md

Needs WORK/script.md next to it. Format: references/files.md section 4.
ERROR  must be fixed.   WARN  fix it, or be able to say why it is right.
Standard library only.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lesson as L  # noqa: E402
import check as C  # noqa: E402
import check_script as CS  # noqa: E402

FIELDS = ["means", "eye", "pink", "acts", "hide"]
LOOK_OPS = {"green", "dim", "white", "pink"}
IDLE = 6   # sentences an element may sit on stage untouched


def _cells(line):
    return [x.strip() for x in line.strip().strip("|").split("|")]


def parse(path, rep):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        rep.err(f"读不到 storyboard.md / cannot read: {e}")
        return None
    sb = {"elements": {}, "looks": {}, "sents": {}}
    part, cur = None, None
    for no, line in enumerate(text.splitlines(), 1):
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            name = h.group(1).lower()
            part = "elements" if name.startswith("element") else "looks" if name.startswith("look") else \
                "sents" if name.startswith("sentence") else None
            cur = None
            continue
        if part in ("elements", "looks") and line.strip().startswith("|"):
            cells = _cells(line)
            if not cells or set(cells[0]) <= set("-: ") or cells[0].lower() in ("id", "meaning"):
                continue
            if part == "elements":
                if len(cells) < 6:
                    rep.err(f"storyboard 第 {no} 行：元素表每行要 6 列 | id | type | slot | from | to | shows |")
                    continue
                cid, typ, slot, fr, to, shows = cells[:6]
                if cid in sb["elements"]:
                    rep.err(f"元素 {cid} 写了两次 / element {cid} twice")
                sb["elements"][cid] = {"type": typ, "slot": slot, "from": fr, "to": to, "shows": shows, "line": no}
            else:
                if len(cells) < 3:
                    rep.err(f"storyboard 第 {no} 行：画法表每行要 3 列 | meaning | op | elements |")
                    continue
                mean, op, ids = cells[:3]
                if mean in sb["looks"]:
                    rep.err(f"「{mean}」写了两种画法；一种意思只能有一种画法 / meaning {mean} has two looks")
                sb["looks"][mean] = {"op": op, "ids": [x.strip() for x in re.split(r"[,，、\s]+", ids) if x.strip()], "line": no}
            continue
        if part == "sents":
            m = re.match(r"^###\s+S(\d+)\b", line)
            if m:
                cur = int(m.group(1))
                sb["sents"][cur] = {"line": no}
                continue
            m = re.match(r"^\s*-?\s*(means|eye|pink|acts|hide|keep)\s*:\s*(.*)$", line)
            if m and cur is not None:
                sb["sents"][cur][m.group(1)] = m.group(2).strip()
    return sb


def sid(v):
    m = re.fullmatch(r"S(\d+)", v.strip())
    return int(m.group(1)) if m else None


def ids_in(text, known):
    return {t for t in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text) if t in known}


def pink_list(v):
    v = v.strip()
    if not v or v.lower() in ("none", "-", "无"):
        return []
    return [x.strip() for x in re.split(r"[;；]", v) if x.strip()]


def check(path, rep):
    work = os.path.dirname(os.path.abspath(path))
    sents = CS.parse_script(os.path.join(work, "script.md"), rep)
    sb = parse(path, rep)
    if sb is None or not sents:
        return None, sents
    n = len(sents)
    els, looks = sb["elements"], sb["looks"]
    if not els:
        rep.err("没有元素表（## Elements）/ no element table")
    if not looks:
        rep.warn("没有画法表（## Looks）：讲到已访问、已定下、候选这类状态时，每种只能有一种画法，写在表里 / no looks table")
    for cid, e in els.items():
        if e["type"] not in L.TYPES:
            rep.err(f"元素 {cid} 的 type {e['type']} 不对（可用：{', '.join(L.TYPES)}）")
        if e["slot"] not in L.SLOTS:
            rep.err(f"元素 {cid} 的 slot {e['slot']} 不对（可用：{', '.join(L.SLOTS)}）")
        fr, to = sid(e["from"]), sid(e["to"])
        if fr is None or to is None or not (1 <= fr <= to <= n):
            rep.err(f"元素 {cid} 的 from / to 要是 S1…S{n} 里的句子，而且 from ≤ to / element {cid}: bad from/to")
            e["fr"] = e["tt"] = None
            continue
        e["fr"], e["tt"] = fr, to
    seen_ops = {}
    for mean, lk in looks.items():
        if lk["op"] not in LOOK_OPS:
            rep.err(f"画法「{mean}」的 op 只能是 {', '.join(sorted(LOOK_OPS))} / bad op")
        for cid in lk["ids"]:
            if cid not in els:
                rep.err(f"画法「{mean}」里的 {cid} 不在元素表里 / {cid} not an element")
        key = (lk["op"], tuple(sorted(lk["ids"])))
        if key in seen_ops and lk["op"] in ("green", "dim"):
            rep.warn(f"「{mean}」和「{seen_ops[key]}」画得一样（{lk['op']}），观众分不出来 / two meanings look the same")
        seen_ops[key] = mean
    # every sentence planned
    for s in sents:
        b = sb["sents"].get(s["n"])
        if b is None:
            rep.err(f"S{s['n']} 没有分镜（### S{s['n']}）/ S{s['n']} has no storyboard block")
            continue
        for f in FIELDS:
            if f not in b:
                rep.err(f"S{s['n']} 少了 {f}: / S{s['n']} misses '{f}:'")
        if not b.get("means", "").strip():
            rep.err(f"S{s['n']}：means 要写这句在上下文里真正要说的意思 / S{s['n']}: write what the sentence really means")
        if s["section"] in ("derive", "mistake") and b.get("acts", "").strip().lower() in ("", "-", "none", "无"):
            rep.err(f"S{s['n']}：推导里的句子要有动作 / S{s['n']}: a derive sentence needs an action")
        for p in pink_list(b.get("pink", "")):
            if p.split("[")[0].split(":")[0] not in els:
                rep.err(f"S{s['n']}：pink 里的 {p} 不是元素表里的东西 / pink target not an element")
        leaving = ids_in(b.get("hide", ""), els)
        for cid in (ids_in(b.get("eye", ""), els) | ids_in(b.get("acts", ""), els)) - leaving:
            e = els[cid]
            if e.get("fr") and not (e["fr"] <= s["n"] <= e["tt"]):
                rep.err(f"S{s['n']} 用到了 {cid}，可元素表写它只在 S{e['fr']}–S{e['tt']} / S{s['n']} uses {cid} outside its from–to")
    for k in sb["sents"]:
        if k > n:
            rep.err(f"分镜里有 S{k}，逐句稿只有 {n} 句 / extra block S{k}")
    # what leaves at the end of its life is hidden in the next sentence
    for cid, e in els.items():
        if not e.get("tt") or e["tt"] >= n:
            continue
        b = sb["sents"].get(e["tt"] + 1, {})
        if cid not in ids_in(b.get("hide", ""), els):
            rep.err(f"元素 {cid} 用到 S{e['tt']} 为止，S{e['tt'] + 1} 的 hide 要写它 / hide {cid} in S{e['tt'] + 1}")
    # look ahead: nothing sits on stage untouched for long
    for cid, e in els.items():
        if not e.get("fr") or e["type"] in ("card", "code", "term"):
            continue
        idle = 0
        for k in range(e["fr"], e["tt"] + 1):
            b = sb["sents"].get(k, {})
            used = cid in ids_in(" ".join(b.get(f, "") for f in ("eye", "pink", "acts", "keep")), els)
            idle = 0 if used else idle + 1
            if idle == IDLE:
                rep.warn(f"元素 {cid} 从 S{k - IDLE + 1} 起连着 {IDLE} 句没用到，还留在画面上：提前收起（改 to），或者在这几句写 keep: {cid}（后面哪一句还要用）/ "
                         f"{cid} sits unused for {IDLE} sentences")
    rep.note(f"{len(els)} 个元素，{len(looks)} 种画法，{len(sb['sents'])} 句分镜")
    return sb, sents


def keeps(sb):
    """{sentence: ids the storyboard keeps on stage on purpose}"""
    out = {}
    if sb:
        for k, b in sb["sents"].items():
            out[k] = ids_in(b.get("keep", ""), sb["elements"])
    return out


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    rep = C.Report()
    check(sys.argv[1], rep)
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

