"""Lesson model shared by build.py and check.py.

A lesson is a JSON file (see references/components.md and references/animations.md).
This module validates it and plays it. Every step (one subtitle sentence) becomes a
sequence of beats; a beat is one small animated change with a duration, and the
player shows the beats of a step one after another, automatically. Animation
components (compute, fill, relax, scan, count) expand into many beats, so every
agent gets the same, complete animation. What check.py inspects is exactly what
the viewer sees. Standard library only.
"""
import ast
import copy
import json
import operator
import re

FORMAT = "slow-mo-algo/2"
SECTIONS = ["problem", "naive", "derive", "mistake", "rule", "code", "test"]
SLOTS = ["top", "main", "side"]
MARKS = ["pink", "green", "dim", "white"]
TYPES = ["card", "formula", "array", "string", "grid", "graph", "tree",
         "vars", "list", "code", "term"]
PRIMITIVES = ["show", "hide", "place", "set", "pink", "green", "dim", "white", "plain",
              "clearPink", "blink", "move", "pointer", "push", "pop", "shift", "swap",
              "append", "write", "code", "lines", "fade", "print", "clear",
              "draw", "erase", "walk", "arrow", "unarrow", "wait"]
RECIPES = ["compute", "fill", "relax", "scan", "count", "pick"]
# Actions that only clean up (nothing new for the viewer): they join the next press.
SILENT = {"plain", "clearPink", "unarrow", "erase", "hide"}
OPS = PRIMITIVES + RECIPES
CALC = "_calc"
OVER = "_overlay"

# seconds per beat (the player waits this long before the next beat)
DUR = {"show": 0.55, "hide": 0.45, "place": 0.8, "set": 0.6, "mark": 0.4, "blink": 1.6,
       "move": 0.9, "pointer": 0.5, "push": 0.55, "pop": 0.5, "shift": 0.55, "append": 0.5,
       "write": 0.45, "lines": 0.4, "fade": 0.4, "print": 0.5, "clear": 0.4, "swap": 0.8,
       "draw_seg": 0.6, "walk_seg": 0.55, "arrow": 0.65, "erase": 0.4, "unarrow": 0.35,
       "code_char": 0.022, "code_max": 4.0}
GAP = 0.15  # stillness after every beat


class LessonError(Exception):
    pass


def load(path):
    with open(path, encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise LessonError(f"JSON 格式错误 / invalid JSON: {e}")


# ---------------- small helpers ----------------

def _int(v, what):
    if isinstance(v, bool) or not isinstance(v, int):
        raise LessonError(f"{what} 要是整数 / must be an integer: {v!r}")
    return v


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, float):
        if v == float("inf"):
            return "∞"
        if v == float("-inf"):
            return "-∞"
        if v.is_integer():
            return str(int(v))
        return f"{v:.6g}"
    return str(v)


def numeric(v):
    """Number value of a cell, or None. "∞" / "inf" / "INF" count as infinity."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        s = v.strip()
        if s in ("∞", "+∞", "inf", "INF", "Infinity"):
            return float("inf")
        if s in ("-∞", "-inf", "-INF"):
            return float("-inf")
        try:
            return int(s)
        except ValueError:
            try:
                return float(s)
            except ValueError:
                return None
    return None


_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}


def safe_eval(expr):
    """Evaluate numbers, + - * / // %, parentheses, min(), max(), inf."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return n.value
        if isinstance(n, ast.Name) and n.id == "inf":
            return float("inf")
        if isinstance(n, ast.BinOp) and type(n.op) in _BIN:
            return _BIN[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("min", "max") and n.args:
            vals = [ev(a) for a in n.args]
            return min(vals) if n.func.id == "min" else max(vals)
        raise LessonError("expr 里只能有 {0} {1}…、数、+ - * / // %、括号、min()、max() / unsupported expr")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        raise LessonError(f"expr 写错了 / bad expr: {expr!r}")
    try:
        return ev(tree)
    except ZeroDivisionError:
        raise LessonError(f"expr 除以 0 / division by zero: {expr!r}")


def _norm_num(x):
    if isinstance(x, float) and x.is_integer() and abs(x) != float("inf"):
        return int(x)
    return x


# ---------------- keys ----------------

def key_of(comp, at):
    """Turn an `at` value into the mark key for this component."""
    t = comp["type"]
    if at is None or at == "*":
        return "*"
    if t in ("array", "string"):
        i = _int(at, "at") - comp.get("base", 0)
        if not 0 <= i < len(comp["values"]):
            raise LessonError(f"下标越界 / index out of range: {at}")
        return str(i)
    if t == "grid":
        if not (isinstance(at, list) and len(at) == 2):
            raise LessonError(f"grid 的 at 要写成 [行, 列] / grid at must be [row, col]: {at!r}")
        b = comp.get("base", 0)
        r, c = _int(at[0], "row") - b, _int(at[1], "col") - b
        if not (0 <= r < len(comp["values"]) and 0 <= c < len(comp["values"][0])):
            raise LessonError(f"格子越界 / cell out of range: {at}")
        return f"{r},{c}"
    if t in ("graph", "tree"):
        s = str(at)
        ids = {n["id"] for n in comp["nodes"]}
        if s in ids:
            return "n:" + s
        if "-" in s or ">" in s:
            a, b = s.replace(">", "-").split("-", 1)
            for e in comp["edges"]:
                ea, eb = e["from"], e["to"]
                if (ea, eb) == (a, b) or (not e.get("directed", comp.get("directed", False)) and (eb, ea) == (a, b)):
                    return f"e:{ea}-{eb}"
            raise LessonError(f"没有这条边 / no such edge: {s}")
        raise LessonError(f"没有这个顶点 / no such node: {s}")
    if t == "vars":
        names = [v[0] for v in comp["items"]]
        if at not in names:
            raise LessonError(f"没有这个变量 / no such variable: {at}")
        return str(at)
    if t == "formula":
        i = _int(at, "part")
        if not 0 <= i < len(comp["parts"]):
            raise LessonError(f"式子没有第 {i} 段 / formula has no part {i}")
        return str(i)
    if t == "list":
        heads = [r["head"] for r in comp["rows"]]
        if isinstance(at, list):
            h, k = str(at[0]), _int(at[1], "item")
            if h not in heads:
                raise LessonError(f"没有这一行 / no such row: {h}")
            row = comp["rows"][heads.index(h)]
            if not 0 <= k < len(row["items"]):
                raise LessonError(f"这一行没有第 {k} 个 / row {h} has no item {k}")
            return f"{h}#{k}"
        if str(at) not in heads:
            raise LessonError(f"没有这一行 / no such row: {at}")
        return f"{at}#h"
    if t == "code":
        n = _int(at, "line")
        if not 1 <= n <= len(comp["lines"]):
            raise LessonError(f"代码只有 {len(comp['lines'])} 行 / code has {len(comp['lines'])} lines")
        return f"L{n}"
    if t == "card":
        # a piece of the card text, copied exactly (to underline / mark while reading the problem)
        s = str(at)
        if s not in str(comp.get("text", "")):
            raise LessonError(f"题目卡片里没有这段字 / not in the card text: {s!r}（要逐字照抄卡片里的一段 / copy it exactly）")
        return "t:" + s
    if t == "term":
        return "*"
    raise LessonError(f"{t} 不支持 at / does not take at")


# ---------------- initial state ----------------

def _need(c, field, cid):
    if field not in c:
        raise LessonError(f"部件 {cid} 少了 {field} / component {cid} needs {field}")


def tree_layout(comp):
    """Lay out a rooted tree (nodes have `parent`) into graph coordinates 0..100."""
    nodes = comp["nodes"]
    kids = {str(n["id"]): [] for n in nodes}
    root = None
    for n in nodes:
        p = n.get("parent")
        if p is None:
            if root is not None:
                raise LessonError("树只能有一个根 / a tree has exactly one root")
            root = str(n["id"])
        else:
            if str(p) not in kids:
                raise LessonError(f"父节点不存在 / parent not found: {p}")
            kids[str(p)].append(str(n["id"]))
    if root is None:
        raise LessonError("树没有根 / tree has no root")
    pos, depth = {}, {}
    counter = [0]

    def walk(u, d):
        depth[u] = d
        if not kids[u]:
            pos[u] = counter[0]
            counter[0] += 1
        else:
            for v in kids[u]:
                walk(v, d + 1)
            pos[u] = (pos[kids[u][0]] + pos[kids[u][-1]]) / 2
    walk(root, 0)
    width = max(counter[0] - 1, 1)
    maxd = max(max(depth.values()), 1)
    for n in nodes:
        u = str(n["id"])
        n["x"] = 5 + 90 * pos[u] / width if counter[0] > 1 else 50
        n["y"] = 8 + 84 * depth[u] / maxd
    comp["edges"] = [{"from": str(n["parent"]), "to": str(n["id"])} for n in nodes if n.get("parent") is not None]
    comp["directed"] = False


class Ids:
    def __init__(self):
        self.n = 0

    def new(self, p):
        self.n += 1
        return f"{p}{self.n}"


def normalize(lesson):
    if lesson.get("format") != FORMAT:
        raise LessonError(f'要写 "format": "{FORMAT}" / format must be {FORMAT}')
    for f in ("title", "lang", "codeLang", "components", "steps"):
        if f not in lesson:
            raise LessonError(f"缺少 {f} / missing {f}")
    if lesson["lang"] not in ("zh", "en"):
        raise LessonError('lang 只能是 "zh" 或 "en"')
    comps = lesson["components"]
    if not isinstance(comps, dict) or not comps:
        raise LessonError("components 要是一个对象 / components must be an object")
    ids = Ids()
    out = {}
    for cid, c in comps.items():
        if cid.startswith("_"):
            raise LessonError(f"部件名不能以 _ 开头 / component ids cannot start with _: {cid}")
        c = copy.deepcopy(c)
        t = c.get("type")
        if t not in TYPES:
            raise LessonError(f"部件 {cid} 的 type 不对：{t}（可用：{', '.join(TYPES)}）")
        c.setdefault("slot", "main")
        if c["slot"] not in SLOTS:
            raise LessonError(f"部件 {cid} 的 slot 只能是 {SLOTS}")
        c["hidden"] = True
        c["marks"] = {}
        if t in ("array", "string"):
            if t == "string" and isinstance(c.get("values"), str):
                c["values"] = list(c["values"])
            _need(c, "values", cid)
            c.setdefault("base", 0)
            c["ids"] = [ids.new("c") for _ in c["values"]]
            c["pointers"] = {}
        elif t == "grid":
            _need(c, "values", cid)
            c.setdefault("base", 0)
            if not c["values"] or len({len(r) for r in c["values"]}) != 1:
                raise LessonError(f"表格 {cid} 每一行要一样长 / rows of {cid} differ in length")
        elif t in ("graph", "tree"):
            _need(c, "nodes", cid)
            if t == "tree":
                tree_layout(c)
            else:
                _need(c, "edges", cid)
                for n in c["nodes"]:
                    if "x" not in n or "y" not in n:
                        raise LessonError(f"图 {cid} 的顶点 {n.get('id')} 要有 x、y（0–100）")
            for n in c["nodes"]:
                n["id"] = str(n["id"])
                n.setdefault("label", n["id"])
            for e in c["edges"]:
                e["from"], e["to"] = str(e["from"]), str(e["to"])
            c["notes"] = {}
            c["paths"] = []
        elif t == "vars":
            _need(c, "items", cid)
            c["items"] = [list(x) for x in c["items"]]
        elif t == "formula":
            _need(c, "parts", cid)
            c["parts"] = [fmt(p) for p in c["parts"]]
        elif t == "list":
            _need(c, "rows", cid)
            for r in c["rows"]:
                r["head"] = str(r["head"])
                r.setdefault("items", [])
        elif t == "code":
            c.setdefault("lang", lesson["codeLang"])
            txt = c.pop("text", "")
            c["lines"] = [{"id": ids.new("l"), "text": x} for x in txt.split("\n")] if txt else []
            c["hl"] = None
            c["faded"] = None
        elif t == "card":
            c.setdefault("title", "")
            _need(c, "text", cid)
        elif t == "term":
            c["lines"] = []
        out[cid] = c
    out[CALC] = {"type": "formula", "slot": lesson.get("calcSlot", "main"), "hidden": True,
                 "marks": {}, "parts": [], "calc": True}
    out[OVER] = {"type": "overlay", "slot": "main", "hidden": False, "marks": {}, "arrows": []}
    return out, ids


# ---------------- reading and writing values ----------------

def value_at(comp, key):
    t = comp["type"]
    if t in ("array", "string"):
        return comp["values"][int(key)]
    if t == "grid":
        r, c = map(int, key.split(","))
        return comp["values"][r][c]
    if t == "vars":
        for n, v in comp["items"]:
            if n == key:
                return v
    if t == "list" and "#" in key:
        h, k = key.split("#")
        for r in comp["rows"]:
            if r["head"] == h and k != "h":
                return r["items"][int(k)]
    if t in ("graph", "tree") and key.startswith("n:"):
        return comp["notes"].get(key[2:])
    if t == "graph" and key.startswith("e:"):
        a, b = key[2:].split("-", 1)
        for e in comp["edges"]:
            if e["from"] == a and e["to"] == b:
                return e.get("w")
    if t == "formula":
        return comp["parts"][int(key)]
    return None


def set_at(comp, key, value):
    t = comp["type"]
    if t in ("array", "string"):
        comp["values"][int(key)] = value
    elif t == "grid":
        r, c = map(int, key.split(","))
        comp["values"][r][c] = value
    elif t == "vars":
        for item in comp["items"]:
            if item[0] == key:
                item[1] = value
    elif t == "list":
        h, k = key.split("#")
        for r in comp["rows"]:
            if r["head"] == h:
                if k == "h":
                    r["items"] = list(value) if isinstance(value, list) else [value]
                else:
                    r["items"][int(k)] = value
    elif t in ("graph", "tree"):
        if not key.startswith("n:"):
            raise LessonError("在图上 set 只能写在顶点旁边 / set on a graph takes a node")
        if value is None:
            comp["notes"].pop(key[2:], None)
        else:
            comp["notes"][key[2:]] = value
    elif t == "formula":
        comp["parts"][int(key)] = fmt(value)
    elif t == "card":
        comp["text"] = value
        for k in [k for k in comp["marks"] if k.startswith("t:") and k[2:] not in str(value)]:
            del comp["marks"][k]
    else:
        raise LessonError(f"{t} 不能 set / cannot set")


def ats(action):
    at = action.get("at")
    if isinstance(at, list) and at and isinstance(at[0], list):
        return at
    if isinstance(at, list) and action.get("many"):
        return at
    return [at]


def _lcs_map(old, new):
    """{index in new: index in old} for lines carried over (longest common subsequence)."""
    n, m = len(old), len(new)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            dp[i][j] = dp[i + 1][j + 1] + 1 if old[i] == new[j] else max(dp[i + 1][j], dp[i][j + 1])
    keep, i, j = {}, 0, 0
    while i < n and j < m:
        if old[i] == new[j]:
            keep[j] = i
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    return keep


# ---------------- the player model ----------------

class Player:
    def __init__(self, lesson):
        self.lesson = lesson
        self.state, self.ids = normalize(lesson)
        self.init = copy.deepcopy(self.state)
        self.beats = []
        self.ops = []  # (op, beats) per top-level action, for check.py
        self.words = None  # subtitle words of the action being played
        self.last = None   # previous action in this sentence (for joining presses)
        self.auto = False  # the action being played has "auto": true

    def beat(self, effects, dur, op=None, kind="cont"):
        """kind: "stop" = a new press starts here; "cont" = same press; "silent" = joins the next press.
        An action with "auto": true never starts a press: it plays right after the previous one."""
        if kind == "stop" and self.auto:
            kind = "cont"
        self.beats.append({"state": copy.deepcopy(self.state), "effects": effects,
                           "dur": round(max(dur, 0) + GAP, 3), "op": op, "kind": kind, "words": self.words})

    def comp(self, cid, op):
        if not isinstance(cid, str) or cid not in self.state or cid.startswith("_"):
            raise LessonError(f"没有部件 {cid} / no component {cid}")
        c = self.state[cid]
        if c["hidden"] and op not in ("show", "set", "code", "push", "append", "print", "clear",
                                      "hide", "lines", "fade", "place", "write"):
            raise LessonError(f"部件 {cid} 还没 show，就对它做 {op} / {cid} is hidden")
        return c

    def ref(self, r, what):
        if not isinstance(r, dict) or r.get("id") not in self.state or str(r.get("id")).startswith("_"):
            raise LessonError(f'{what} 要写成 {{"id": 部件, "at": 位置}} / {what} must be {{id, at}}: {r!r}')
        c = self.state[r["id"]]
        if c["hidden"]:
            raise LessonError(f"{what} 指的部件 {r['id']} 还没 show / {r['id']} is hidden")
        return r["id"], key_of(c, r.get("at"))

    def _count(self, c):
        t = c["type"]
        if t in ("array", "string"):
            return len(c["values"])
        if t == "grid":
            return len(c["values"]) * len(c["values"][0])
        if t in ("graph", "tree"):
            return len(c["nodes"]) + len(c["edges"])
        if t == "formula":
            return len(c["parts"])
        if t == "code":
            return len(c["lines"])
        if t == "list":
            return sum(1 + len(r["items"]) for r in c["rows"])
        if t == "vars":
            return len(c["items"])
        return 1

    # ---- primitives: change the state, return (effects, seconds) ----
    def apply(self, a):
        op = a.get("op")
        if op not in PRIMITIVES:
            raise LessonError(f"没有这个动作 / unknown op: {op}（可用：{', '.join(OPS)}）")
        st = self.state
        if op == "wait":
            return [], float(a.get("sec", 0.6))
        if op == "clearPink":
            for c in st.values():
                for k in [k for k, m in c["marks"].items() if m == "pink"]:
                    del c["marks"][k]
                for p in c.get("paths", []):
                    if p["mark"] == "pink":
                        p["mark"] = "white"
                for x in c.get("arrows", []):
                    if x["mark"] == "pink":
                        x["mark"] = "white"
            return [], DUR["mark"]
        if op in ("arrow", "unarrow"):
            over = st[OVER]
            if op == "unarrow":
                name = a.get("name")
                over["arrows"] = [x for x in over["arrows"] if name is not None and x["name"] != name]
                return [], DUR["unarrow"]
            f = self.ref(a.get("from"), "arrow 的 from")
            t = self.ref(a.get("to"), "arrow 的 to")
            name = str(a.get("name") or self.ids.new("a"))
            mark = a.get("mark", "white")
            if mark not in ("pink", "green", "white"):
                raise LessonError("arrow 的 mark 只能是 pink、green、white")
            over["arrows"] = [x for x in over["arrows"] if x["name"] != name]
            over["arrows"].append({"name": name, "from": list(f), "to": list(t),
                                   "label": fmt(a.get("label", "")), "mark": mark})
            return [{"kind": "arrow", "name": name}], DUR["arrow"]
        cid = a.get("id")
        c = self.comp(cid, op)
        t = c["type"]
        if op == "show":
            was = c["hidden"]
            c["hidden"] = False
            if not was:
                return [], 0
            n = self._count(c)
            per = 0.3 if t == "formula" else (0.12 if t in ("graph", "tree") else 0.05)
            return [{"kind": "enter", "id": cid, "per": per}], DUR["show"] + min(per * n, 3.0)
        if op == "hide":
            c["hidden"] = True
            c["marks"] = {}
            if "paths" in c:
                c["paths"] = []
            st[OVER]["arrows"] = [x for x in st[OVER]["arrows"] if cid not in (x["from"][0], x["to"][0])]
            return [], DUR["hide"]
        if op == "place":
            s = a.get("slot")
            if s not in SLOTS:
                raise LessonError(f"place 的 slot 只能是 {SLOTS}")
            c["slot"] = s
            return [], DUR["place"]
        if op in MARKS or op == "plain":
            for at in ats(a):
                k = key_of(c, at)
                if op == "plain":
                    c["marks"].pop(k, None)
                else:
                    c["marks"][k] = op
            return [], DUR["mark"]
        if op == "blink":
            return [{"kind": "blink", "id": cid, "key": key_of(c, at)} for at in ats(a)], DUR["blink"]
        if op == "set":
            if "value" not in a:
                raise LessonError("set 要有 value / set needs value")
            if t == "card":
                set_at(c, "*", a["value"])
                return [], DUR["set"]
            k = key_of(c, a.get("at"))
            if k == "*":
                raise LessonError("set 要写 at / set needs at")
            set_at(c, k, a["value"])
            return [], (DUR["set"] if not c["hidden"] else 0)
        if op == "move":
            sid, sk = self.ref(a.get("from"), "move 的 from")
            val = a["value"] if "value" in a else value_at(st[sid], sk)
            k = key_of(c, a.get("at"))
            if k == "*":
                raise LessonError("move 要写 at（飞到哪一格）/ move needs at")
            set_at(c, k, val)
            return [{"kind": "fly", "from": [sid, sk], "to": [cid, k], "value": fmt(val)}], DUR["move"]
        if op == "pointer":
            if t not in ("array", "string"):
                raise LessonError("pointer 只能用在 array、string 上")
            name = a.get("name")
            if not name:
                raise LessonError("pointer 要有 name")
            if a.get("at") is None:
                c["pointers"].pop(name, None)
            else:
                c["pointers"][name] = int(key_of(c, a["at"]))
            return [], DUR["pointer"]
        if op in ("push", "pop", "shift"):
            if t not in ("array", "string"):
                raise LessonError(f"{op} 只能用在 array、string 上")
            if op == "push":
                c["values"].append(a.get("value"))
                c["ids"].append(self.ids.new("c"))
                return [], (DUR["push"] if not c["hidden"] else 0)
            if not c["values"]:
                raise LessonError(f"{cid} 已经空了，不能 {op}")
            idx = len(c["values"]) - 1 if op == "pop" else 0
            c["values"].pop(idx)
            c["ids"].pop(idx)
            newm = {}
            for k, m in c["marks"].items():
                if k == "*":
                    newm[k] = m
                    continue
                i = int(k)
                if i != idx:
                    newm[str(i - 1 if (op == "shift" and i > idx) else i)] = m
            c["marks"] = newm
            for n, i in list(c["pointers"].items()):
                if i >= len(c["values"]) or (op == "shift" and i == 0):
                    c["pointers"].pop(n)
                elif op == "shift":
                    c["pointers"][n] = i - 1
            return [], DUR[op]
        if op == "swap":
            if t not in ("array", "string"):
                raise LessonError("swap 只能用在 array、string 上")
            p = a.get("at")
            if not (isinstance(p, list) and len(p) == 2):
                raise LessonError("swap 的 at 要写成 [i, j]")
            i, j = int(key_of(c, p[0])), int(key_of(c, p[1]))
            for arr in (c["values"], c["ids"]):
                arr[i], arr[j] = arr[j], arr[i]
            mi, mj = c["marks"].pop(str(i), None), c["marks"].pop(str(j), None)
            if mi:
                c["marks"][str(j)] = mi
            if mj:
                c["marks"][str(i)] = mj
            return [], DUR["swap"]
        if op == "append":
            if t != "list":
                raise LessonError("append 只能用在 list 上")
            h = str(a.get("row"))
            val = a.get("value")
            vals = val if isinstance(val, list) else [val]
            row = next((r for r in c["rows"] if r["head"] == h), None)
            if row is None:
                row = {"head": h, "items": []}
                c["rows"].append(row)
            row["items"].extend(vals)
            return [], (DUR["append"] + 0.1 * len(vals) if not c["hidden"] else 0)
        if op == "write":
            if t != "formula":
                raise LessonError("write 只能用在 formula 上")
            parts = a.get("parts")
            if not isinstance(parts, list) or not parts:
                raise LessonError("write 要有 parts（列表）")
            start = len(c["parts"])
            c["parts"] += [fmt(p) for p in parts]
            fx = [{"kind": "write", "id": cid, "keys": [str(start + k) for k in range(len(parts))], "per": 0.3}]
            return fx, (DUR["write"] + 0.3 * len(parts) if not c["hidden"] else 0)
        if op == "code":
            if t != "code":
                raise LessonError("code 只能用在 code 部件上")
            new = a.get("text", "")
            if not isinstance(new, str):
                raise LessonError("code 的 text 要是字符串")
            old = c["lines"]
            new_lines = new.rstrip("\n").split("\n") if new.strip() else []
            keep = _lcs_map([l["text"] for l in old], new_lines)
            lines, added, chars = [], [], 0
            for j, txt in enumerate(new_lines):
                if j in keep:
                    lines.append({"id": old[keep[j]]["id"], "text": txt})
                else:
                    lid = self.ids.new("l")
                    lines.append({"id": lid, "text": txt})
                    if txt.strip():
                        added.append(lid)
                        chars += len(txt.strip())
            c["lines"] = lines
            c["hl"] = None
            c["faded"] = None
            per = DUR["code_char"]
            if chars * per > DUR["code_max"]:
                per = DUR["code_max"] / chars
            dur = 0.5 + chars * per if not c["hidden"] else 0
            return [{"kind": "type", "id": cid, "lines": added, "per": round(per, 4)}], dur
        if op in ("lines", "fade"):
            if t != "code":
                raise LessonError(f"{op} 只能用在 code 部件上")
            rng = a.get("lines")
            if rng is not None:
                if not (isinstance(rng, list) and len(rng) == 2):
                    raise LessonError(f"{op} 的 lines 要写成 [第几行, 第几行] 或 null")
                n = len(c["lines"])
                if not (1 <= rng[0] <= rng[1] <= n):
                    raise LessonError(f"代码只有 {n} 行 / code has {n} lines: {rng}")
            c["hl" if op == "lines" else "faded"] = rng
            return [], DUR[op]
        if op == "print":
            if t != "term":
                raise LessonError("print 只能用在 term 部件上")
            text = str(a.get("text", ""))
            c["lines"].append({"kind": a.get("kind", "out"), "text": text})
            per = min(0.03, 1.5 / max(len(text), 1))
            return [{"kind": "typeterm", "id": cid, "per": per}], (DUR["print"] + per * len(text) if not c["hidden"] else 0)
        if op == "clear":
            if t == "term":
                c["lines"] = []
            elif t in ("array", "string"):
                c["values"], c["ids"], c["marks"], c["pointers"] = [], [], {}, {}
            elif t == "formula":
                c["parts"], c["marks"] = [], {}
            else:
                raise LessonError("clear 只能用在 term、array、string、formula 上")
            return [], DUR["clear"]
        if op in ("draw", "walk", "erase"):
            if t not in ("graph", "tree"):
                raise LessonError(f"{op} 只能用在 graph、tree 上")
            if op == "erase":
                name = a.get("name")
                c["paths"] = [p for p in c["paths"] if name is not None and p["name"] != str(name)]
                return [], DUR["erase"]
            path = [str(x) for x in a.get("path", [])]
            nodes = {n["id"] for n in c["nodes"]}
            if len(path) < 2 or any(x not in nodes for x in path):
                raise LessonError(f"{op} 的 path 要是至少两个存在的顶点 / path needs 2+ existing nodes: {path}")
            if op == "walk":
                return [{"kind": "walk", "id": cid, "path": path}], DUR["walk_seg"] * (len(path) - 1) + 0.3
            mark = a.get("mark", "white")
            if mark not in ("pink", "green", "white"):
                raise LessonError("draw 的 mark 只能是 pink、green、white")
            name = str(a.get("name") or self.ids.new("p"))
            c["paths"] = [p for p in c["paths"] if p["name"] != name]
            c["paths"].append({"name": name, "nodes": path, "mark": mark})
            return [{"kind": "draw", "id": cid, "name": name}], DUR["draw_seg"] * (len(path) - 1)
        raise LessonError(f"没有实现的动作 {op}")

    def run(self, item):
        """One entry of `do`: a primitive, a list of primitives (played together), or an animation component."""
        start = len(self.beats)
        self.words = None
        if isinstance(item, list):
            if not item:
                raise LessonError("do 里有空的 [ ]")
            effects, dur, names = [], 0.0, []
            self.auto = any(isinstance(a, dict) and a.get("auto") for a in item)
            for a in item:
                if isinstance(a, dict) and a.get("words") is not None:
                    self.words = a["words"]
            for a in item:
                if not isinstance(a, dict):
                    raise LessonError(f"[ ] 里的每一项要是动作对象 / bad item: {a!r}")
                if a.get("op") in RECIPES:
                    raise LessonError("动画组件（compute、fill、relax、scan、count）不能放在 [ ] 里同时播放")
                e, d = self.apply(a)
                effects += e
                dur = max(dur, d)
                names.append(a.get("op"))
            quiet = all(n in SILENT for n in names) or dur == 0
            last = self.last or {}
            follows = last.get("op") in ("show", "place") and any(isinstance(x, dict) and x.get("id") == last.get("id") for x in item)
            self.beat(effects, dur, "+".join(names), "silent" if quiet else ("cont" if follows else "stop"))
            self.last = {"op": "+".join(names)}
            self.ops.append(("+".join(names), self.beats[start:]))
            return
        if not isinstance(item, dict):
            raise LessonError(f"do 里的每一项要是对象或列表 / bad do item: {item!r}")
        op = item.get("op")
        self.words = item.get("words")
        self.auto = bool(item.get("auto"))
        if op in RECIPES:
            getattr(self, "r_" + op)(item)
            self.last = item
        else:
            e, d = self.apply(item)
            last = self.last or {}
            follows = (op == "wait"
                       # a thing appears and is filled / marked at once: one press
                       or (last.get("op") in ("show", "place") and (op in ("show", "place") or item.get("id") == last.get("id")))
                       # code types in and its lines light up: one press
                       or (op in ("lines", "fade") and last.get("op") == "code" and item.get("id") == last.get("id")))
            if op in SILENT or d == 0 or (op == "lines" and item.get("lines") is None):
                kind = "silent"
            else:
                kind = "cont" if follows else "stop"
            self.beat(e, d, op, kind)
        self.last = item if op not in SILENT else self.last
        self.auto = False
        self.ops.append((op, self.beats[start:]))

    # ---- animation components ----
    def r_compute(self, a, first="stop"):
        """Sources light up one by one, their values fly into a formula, the result appears,
        optionally compared with the target (keep min/max), then flies into the target."""
        st = self.state
        srcs = a.get("sources")
        expr = a.get("expr")
        if not isinstance(srcs, list) or not srcs or not isinstance(expr, str):
            raise LessonError('compute 要有 sources（列表）和 expr（如 "{0} + {1}"）')
        refs = [self.ref(s, "sources 里的每一项") for s in srcs]
        tokens = [x for x in re.split(r"(\{\d+\})", expr) if x != ""]
        slots, parts = {}, []
        for tok in tokens:
            m = re.fullmatch(r"\{(\d+)\}", tok)
            if m:
                k = int(m.group(1))
                if k >= len(refs):
                    raise LessonError(f"expr 里的 {{{k}}} 没有对应的 source")
                slots.setdefault(k, []).append(len(parts))
                parts.append("?")
            else:
                parts.append(tok.replace("*", "×"))
        if not slots:
            raise LessonError("expr 里要用 {0}、{1}… 引用 sources")
        vals = [value_at(st[cid], key) for cid, key in refs]
        calc = st[CALC]
        calc["slot"] = a.get("slot", calc["slot"])
        if calc["slot"] not in SLOTS:
            raise LessonError(f"compute 的 slot 只能是 {SLOTS}")
        calc["parts"], calc["marks"], calc["hidden"] = parts, {}, False
        calc["label"] = str(a.get("label", ""))
        self.beat([{"kind": "enter", "id": CALC, "per": 0.0}], DUR["show"], "compute", first)
        saved = []
        for k, (cid, key) in enumerate(refs):
            old = st[cid]["marks"].get(key)
            saved.append((cid, key, old))
            if old != "pink":
                st[cid]["marks"][key] = "white"
            fx = []
            for pi in slots.get(k, []):
                calc["parts"][pi] = fmt(vals[k])
                fx.append({"kind": "fly", "from": [cid, key], "to": [CALC, str(pi)], "value": fmt(vals[k])})
            self.beat(fx, DUR["move"] if fx else DUR["mark"], "compute", "stop")
        nums = [numeric(v) for v in vals]
        computed = None
        if all(n is not None for n in nums):
            filled = expr
            for k, n in enumerate(nums):
                filled = filled.replace("{%d}" % k, "(inf)" if n == float("inf") else
                                        "(-inf)" if n == float("-inf") else "(%r)" % n)
            computed = _norm_num(safe_eval(filled))
        if "result" in a:
            result = a["result"]
            if computed is not None and numeric(result) != computed:
                raise LessonError(f"compute 的 result 写的是 {result}，按 expr 算出来是 {fmt(computed)}")
        else:
            result = computed
        if result is None:
            raise LessonError("来源里有不是数的值，compute 要写 result / non-numeric sources need result")
        res_text = fmt(result)
        calc["parts"] += [" = ", res_text]
        res_part = len(calc["parts"]) - 1
        self.beat([{"kind": "write", "id": CALC, "keys": [str(res_part - 1), str(res_part)], "per": 0.25}],
                  DUR["set"] + 0.3, "compute", "stop")
        into = a.get("into")
        kept_old = False
        if into is not None:
            tid, tkey = self.ref(into, "into")
            if tkey == "*":
                raise LessonError("into 要写 at / into needs at")
            keep = a.get("keep")
            if keep is not None:
                if keep not in ("min", "max"):
                    raise LessonError('keep 只能是 "min" 或 "max"')
                old = value_at(st[tid], tkey)
                on, rn = numeric(old), numeric(result)
                if rn is None:
                    raise LessonError("keep 要求结果是数")
                if on is None:
                    if old not in (None, ""):
                        raise LessonError(f"keep 比较时目标里不是数：{old!r}")
                    on = float("inf") if keep == "min" else float("-inf")
                sym = "<" if rn < on else (">" if rn > on else "=")
                old_text = fmt(old) if old not in (None, "") else fmt(on)
                calc["parts"] += [f" {sym} ", old_text]
                old_part = len(calc["parts"]) - 1
                calc["marks"][str(res_part)] = "white"
                self.beat([{"kind": "fly", "from": [tid, tkey], "to": [CALC, str(old_part)], "value": old_text},
                           {"kind": "write", "id": CALC, "keys": [str(old_part - 1)], "per": 0.2}],
                          DUR["move"], "compute", "stop")
                better = (rn < on) if keep == "min" else (rn > on)
                calc["marks"] = {str(res_part if better else old_part): "green"}
                self.beat([], DUR["mark"] + 0.4, "compute")
                kept_old = not better
            if not kept_old:
                set_at(st[tid], tkey, result)
                self.beat([{"kind": "fly", "from": [CALC, str(res_part)], "to": [tid, tkey], "value": res_text}],
                          DUR["move"], "compute", "stop")
            else:
                self.beat([{"kind": "blink", "id": tid, "key": tkey}], DUR["blink"], "compute", "stop")
        for cid, key, m in saved:
            if st[cid]["marks"].get(key) == "white":
                if m:
                    st[cid]["marks"][key] = m
                else:
                    st[cid]["marks"].pop(key, None)
        tail = "cont" if into is not None else "silent"
        if not a.get("keepCalc"):
            calc["hidden"] = True
            calc["marks"] = {}
            self.beat([], DUR["hide"], "compute", tail)
        else:
            self.beat([], DUR["mark"], "compute", tail)
        return kept_old

    def r_fill(self, a):
        """Fill one cell from earlier cells: the cell turns pink, then compute into it."""
        cid = a.get("id")
        c = self.comp(cid, "fill")
        k = key_of(c, a.get("at"))
        if k == "*":
            raise LessonError("fill 要写 at")
        before = c["marks"].get(k)
        for cc in self.state.values():
            for kk in [kk for kk, m in cc["marks"].items() if m == "pink"]:
                del cc["marks"][kk]
        c["marks"][k] = "pink"
        self.beat([], DUR["mark"], "fill", "stop")
        b = dict(a)
        b["into"] = {"id": cid, "at": a.get("at")}
        self.r_compute(b, "cont")
        if before != "pink" and c["marks"].get(k) == "pink":  # the cell was not the topic before: let it go
            if before:
                c["marks"][k] = before
            else:
                del c["marks"][k]
            self.beat([], DUR["mark"], "fill")

    def r_relax(self, a):
        """Shortest paths: draw the route through the middle node(s), compute it, keep the smaller."""
        g = a.get("graph")
        path = a.get("path")
        if g not in self.state or self.state[g]["type"] not in ("graph", "tree"):
            raise LessonError("relax 的 graph 要是一个 graph 部件")
        if self.state[g]["hidden"]:
            raise LessonError(f"relax 的 graph {g} 还没 show")
        name = self.ids.new("p")
        e, d = self.apply({"op": "draw", "id": g, "path": path, "mark": "white", "name": name})
        self.beat(e, d, "relax", "stop")
        b = dict(a)
        b["keep"] = a.get("keep", "min")
        if "into" not in b:
            raise LessonError("relax 要有 into（要更新的那一格）")
        kept_old = self.r_compute(b, "cont")
        p = next(x for x in self.state[g]["paths"] if x["name"] == name)
        if not kept_old and a.get("keepPath"):
            p["mark"] = "green"
            self.beat([], DUR["mark"], "relax", "cont")
        else:
            e, d = self.apply({"op": "erase", "id": g, "name": name})
            self.beat(e, d, "relax", "silent")

    def r_scan(self, a):
        """A pointer walks over cells one by one (looking at each)."""
        cid = a.get("id")
        c = self.comp(cid, "scan")
        if c["type"] not in ("array", "string"):
            raise LessonError("scan 只能用在 array、string 上")
        name = a.get("name", "i")
        lo, hi = _int(a.get("from"), "from"), _int(a.get("to"), "to")
        step = 1 if hi >= lo else -1
        prev = None
        auto = bool(a.get("auto"))
        skip = a.get("skip", [])
        if not isinstance(skip, list):
            raise LessonError("scan 的 skip 要是一个列表（跳过的下标，比如已经定下的格子）")
        cells = [i for i in range(lo, hi + step, step) if i not in skip]
        if not cells:
            raise LessonError("scan 跳过以后一格都不剩")
        for i in cells:
            k = key_of(c, i)
            if prev is not None and c["marks"].get(prev) == "white":
                del c["marks"][prev]
            c["pointers"][name] = int(k)
            if c["marks"].get(k) is None:
                c["marks"][k] = "white"
            prev = k
            self.beat([], DUR["pointer"] + float(a.get("pause", 0.2)), "scan",
                      "cont" if (auto and i != cells[0]) else "stop")
        if prev is not None and c["marks"].get(prev) == "white":
            del c["marks"][prev]
        if not a.get("keepPointer"):
            c["pointers"].pop(name, None)
        self.beat([], DUR["mark"], "scan", "silent")

    def r_count(self, a):
        """Count things one by one: each lights up and a counter goes 1, 2, 3, ..."""
        cid = a.get("id")
        c = self.comp(cid, "count")
        items = a.get("at")
        if not a.get("paths") and (not isinstance(items, list) or not items):
            raise LessonError("count 的 at 要是一个列表（要数的那些东西）；数路线用 paths")
        var = a.get("var")
        if var is not None:
            vc, vk = self.ref(var, "count 的 var")
        auto = bool(a.get("auto"))
        if a.get("paths"):
            return self._count_paths(a, c, var and (vc, vk), auto)
        for n, at in enumerate(items, 1):
            k = key_of(c, at)
            c["marks"][k] = a.get("mark", "green")
            if var is not None:
                set_at(self.state[vc], vk, n)
            self.beat([{"kind": "pop", "id": cid, "key": k}], DUR["mark"] + float(a.get("pause", 0.25)), "count",
                      "cont" if (auto and n > 1) else "stop")


    def _count_paths(self, a, c, var, auto):
        """Count routes on a graph: each route is drawn, the counter goes up, the route is erased."""
        if c["type"] not in ("graph", "tree"):
            raise LessonError("count 的 paths 只能用在 graph、tree 上")
        paths = a["paths"]
        if not isinstance(paths, list) or not all(isinstance(p, list) and len(p) >= 2 for p in paths):
            raise LessonError("count 的 paths 要是路线的列表，每条是节点 id 的列表")
        prev = None
        for n, path in enumerate(paths, 1):
            if prev:
                e, d = self.apply({"op": "erase", "id": a["id"], "name": prev})
                self.beat(e, d, "count", "silent")
            prev = self.ids.new("c")
            e, d = self.apply({"op": "draw", "id": a["id"], "path": path, "mark": a.get("mark", "white"), "name": prev})
            if var:
                set_at(self.state[var[0]], var[1], n)
            self.beat(e, d + float(a.get("pause", 0.25)), "count", "cont" if (auto and n > 1) else "stop")
        e, d = self.apply({"op": "erase", "id": a["id"], "name": prev})
        self.beat(e, d, "count", "silent")

    def r_pick(self, a):
        """Choose the smallest (largest) among some cells: each candidate is looked at in turn
        (cells to skip, such as the ones already decided, are passed over), then the winner turns pink."""
        cid = a.get("id")
        c = self.comp(cid, "pick")
        if c["type"] not in ("array", "string", "vars"):
            raise LessonError("pick 只能用在 array、string、vars 上")
        among = a.get("among")
        if not isinstance(among, list) or not among:
            raise LessonError("pick 要有 among：候选的格子（已经定下的不放进来）")
        keep = a.get("keep", "min")
        if keep not in ("min", "max"):
            raise LessonError('pick 的 keep 只能是 "min" 或 "max"')
        keys = [key_of(c, x) for x in among]
        vals = [numeric(value_at(c, k)) for k in keys]
        if any(v is None for v in vals):
            raise LessonError("pick 的候选里有不是数的值")
        best = (min if keep == "min" else max)(range(len(keys)), key=lambda j: vals[j])
        if "result" in a and key_of(c, a["result"]) != keys[best]:
            raise LessonError(f"pick 的 result 写的是 {a['result']}，按值算出来是 {among[best]}")
        auto = bool(a.get("auto"))
        name = a.get("name", "i")
        prev = None
        for j, k in enumerate(keys):
            if prev is not None and c["marks"].get(prev) == "white":
                del c["marks"][prev]
            if c["type"] != "vars":
                c["pointers"][name] = int(k)
            if c["marks"].get(k) is None:
                c["marks"][k] = "white"
            prev = k
            self.beat([], DUR["pointer"] + float(a.get("pause", 0.2)), "pick", "cont" if (auto and j > 0) else "stop")
        if c["marks"].get(prev) == "white":
            del c["marks"][prev]
        if "pointers" in c:
            c["pointers"].pop(name, None)
        for cc in self.state.values():
            for kk in [kk for kk, m in cc["marks"].items() if m == "pink"]:
                del cc["marks"][kk]
        c["marks"][keys[best]] = a.get("mark", "pink")
        self.beat([{"kind": "pop", "id": cid, "key": keys[best]}], DUR["mark"] + 0.3, "pick", "stop")


def play(lesson):
    """Return (initial_state, steps, player); steps[i] = {"beats": [...], "state": final state, "ops": [...]}."""
    p = Player(lesson)
    steps = lesson["steps"]
    if not isinstance(steps, list) or not steps:
        raise LessonError("steps 不能是空的")
    out = []
    for i, st in enumerate(steps, 1):
        if not isinstance(st, dict):
            raise LessonError(f"第 {i} 步不是对象 / step {i} is not an object")
        acts = st.get("do", [])
        if not isinstance(acts, list):
            raise LessonError(f"第 {i} 步的 do 要是列表")
        start, ostart = len(p.beats), len(p.ops)
        p.last = None
        for a in acts:
            try:
                p.run(a)
            except LessonError as e:
                raise LessonError(f"第 {i} 步 / step {i}: {e}")
            except (KeyError, TypeError, ValueError, AttributeError, IndexError) as e:
                raise LessonError(f"第 {i} 步 / step {i}: 动作写错了 / malformed action {a!r}: {e}")
        if len(p.beats) == start:
            p.beat([], 0, None)
        beats = p.beats[start:]
        out.append({"beats": beats, "state": beats[-1]["state"], "ops": p.ops[ostart:]})
    return p.init, out


def presses(steps):
    """Group beats into presses (one Space = one press). Quiet cleanup beats join the next press;
    every sentence has at least one press. Returns [{"step": i, "beats": [...], "words": ...}]."""
    out, pending = [], []
    for i, st in enumerate(steps):
        mine = []
        for b in st["beats"]:
            k = b["kind"]
            if k == "silent":
                pending.append(b)
            elif k == "stop" or not mine:
                mine.append({"step": i, "beats": pending + [b], "words": b.get("words")})
                pending = []
            else:
                mine[-1]["beats"].append(b)
                if mine[-1]["words"] is None:
                    mine[-1]["words"] = b.get("words")
        if not mine:
            mine.append({"step": i, "beats": pending, "words": None})
            pending = []
        out += mine
    if pending:
        out[-1]["beats"] += pending
    return out


def word_spans(lesson, prs):
    """Where each press's `words` are in its subtitle: [start, end) in the raw `say`, or None.
    Presses of one action share the same words (same span). Returns (spans, problems)."""
    spans, problems = [], []
    last_step, cursor, last_words, last_span = None, 0, None, None
    for p in prs:
        i = p["step"]
        say = lesson["steps"][i].get("say", "")
        if i != last_step:
            last_step, cursor, last_words, last_span = i, 0, None, None
        w = p.get("words")
        if not w or not isinstance(w, str):
            spans.append(None)
            continue
        if w == last_words and last_span is not None:
            spans.append(last_span)
            continue
        k = say.find(w, cursor)
        if k < 0:
            k = say.find(w)
            if k >= 0:
                problems.append((i, w, "order"))
        if k < 0:
            problems.append((i, w, "missing"))
            spans.append(None)
            last_words, last_span = w, None
            continue
        last_span = [k, k + len(w)]
        cursor = k + len(w)
        last_words = w
        spans.append(last_span)
    return spans, problems


def pink_items(state):
    out = []
    for cid, c in state.items():
        if c["hidden"]:
            continue
        for k, m in c["marks"].items():
            if m == "pink":
                shown = k
                if c["type"] in ("array", "string") and k != "*":
                    shown = str(int(k) + c.get("base", 0))
                elif c["type"] == "grid" and k != "*":
                    b = c.get("base", 0)
                    shown = ",".join(str(int(x) + b) for x in k.split(","))
                out.append(f"{cid}[{shown}]")
        for p in c.get("paths", []):
            if p["mark"] == "pink":
                out.append(f"{cid}:path {'-'.join(p['nodes'])}")
        for x in c.get("arrows", []):
            if x["mark"] == "pink":
                out.append(f"arrow {x['name']}")
    return out


def visible_text(state):
    """Every string a viewer can read on screen in this state."""
    parts = []
    for c in state.values():
        if c["hidden"]:
            continue
        t = c["type"]
        if t in ("array", "string"):
            parts += [fmt(v) for v in c["values"]]
            parts += list(c["pointers"].keys())
            b = c.get("base", 0)
            if c.get("showIndex", True):
                parts += [str(i + b) for i in range(len(c["values"]))]
        elif t == "grid":
            for r in c["values"]:
                parts += [fmt(v) for v in r]
            parts += [str(h) for h in c.get("rowHeaders", []) + c.get("colHeaders", [])]
        elif t in ("graph", "tree"):
            parts += [str(n["label"]) for n in c["nodes"]]
            parts += [fmt(e.get("w", "")) for e in c["edges"]]
            parts += [fmt(v) for v in c["notes"].values()]
        elif t == "vars":
            parts += [f"{n} {fmt(v)}" for n, v in c["items"]]
        elif t == "formula":
            parts += c["parts"]
        elif t == "list":
            for r in c["rows"]:
                parts.append(r["head"])
                parts += [fmt(x) for x in r["items"]]
        elif t == "code":
            parts += [l["text"] for l in c["lines"]]
        elif t == "card":
            parts += [str(c.get("title", "")), str(c["text"])]
        elif t == "term":
            parts += [l["text"] for l in c["lines"]]
        elif t == "overlay":
            parts += [x["label"] for x in c["arrows"]]
        parts.append(str(c.get("label", "")))
    return "\n".join(parts)


def code_text(comp):
    return "\n".join(l["text"] for l in comp["lines"])


def diff_state(prev, cur):
    """Components that changed between two states (for a compact page)."""
    return {cid: c for cid, c in cur.items() if prev.get(cid) != c}
