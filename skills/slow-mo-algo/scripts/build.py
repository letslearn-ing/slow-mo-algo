"""Build the web page from a lesson JSON.

    python build.py lesson.json [-o OUTPUT.html] [--no-check]

Runs check.py first (unless --no-check) and refuses to build when it fails.
The page is one self-contained HTML file: fonts, script and styles inlined,
works offline. Standard library only.
"""
import argparse
import base64
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lesson as L  # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), "assets")
FONTS = [
    ("Smiley Sans", "SmileySans-Oblique.ttf.woff2", "woff2"),
    ("Noto Sans SC", "NotoSansSC.ttf", "truetype"),
    ("Instrument Sans", "InstrumentSans.ttf", "truetype"),
    ("JetBrains Mono", "JetBrainsMono.ttf", "truetype"),
]


def font_css():
    out = []
    for family, fname, fmt in FONTS:
        path = os.path.join(ASSETS, "fonts", fname)
        if not os.path.exists(path):
            print(f"[警告 / warning] 缺字体文件 / missing font: {fname}")
            continue
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        mime = "font/woff2" if fmt == "woff2" else "font/ttf"
        weight = "100 900" if fmt == "truetype" else "400"
        out.append(
            f'@font-face{{font-family:"{family}";src:url(data:{mime};base64,{b64}) format("{fmt}");'
            f"font-weight:{weight};font-display:block;}}"
        )
    return "\n".join(out)


def safe_name(title):
    name = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", title).strip().strip(".")
    return (name or "lesson")[:80]


def page_data(lesson):
    """One entry per press (one Space = one action). Beats are stored as the components
    that changed, to keep the page small."""
    init, steps = L.play(lesson)
    prs = L.presses(steps)
    spans, _ = L.word_spans(lesson, prs)
    prev = init
    out = []
    for p, span in zip(prs, spans):
        beats = []
        for b in p["beats"]:
            beats.append({"diff": L.diff_state(prev, b["state"]), "fx": b["effects"], "dur": b["dur"]})
            prev = b["state"]
        out.append({"step": p["step"], "beats": beats, "span": span})
    return {
        "title": lesson["title"],
        "lang": lesson["lang"],
        "unverified": bool(lesson.get("unverified")),
        "order": list(init.keys()),
        "init": init,
        "presses": out,
        "steps": [{"say": s.get("say", ""), "section": s.get("section", "")} for s in lesson["steps"]],
    }


def build(lesson, out_path):
    data = page_data(lesson)
    with open(os.path.join(ASSETS, "player.html"), encoding="utf-8") as f:
        html = f.read()
    with open(os.path.join(ASSETS, "player.css"), encoding="utf-8") as f:
        css = f.read()
    with open(os.path.join(ASSETS, "player.js"), encoding="utf-8") as f:
        js = f.read()
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = lesson["title"].replace("&", "&amp;").replace("<", "&lt;")
    html = (html.replace("{{LANG}}", "zh-CN" if lesson["lang"] == "zh" else "en")
                .replace("{{TITLE}}", title)
                .replace("{{CSS}}", css)
                .replace("{{JS}}", js)
                .replace("{{DATA}}", blob)
                .replace("{{FONTS}}", font_css()))
    tmp = out_path + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(html)
    os.replace(tmp, out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson")
    ap.add_argument("-o", "--output")
    ap.add_argument("--no-check", action="store_true", help="跳过检查（只在调试播放器时用）/ skip checks (debug only)")
    a = ap.parse_args()
    try:
        lesson = L.load(a.lesson)
        L.normalize(lesson)
    except L.LessonError as e:
        print(f"[错误 / error] {e}")
        return 1
    if not a.no_check:
        import check
        ok = check.run(a.lesson, quiet=True)
        if not ok:
            print("检查没通过，没有生成网页。先运行 check.py 看详情。/ Checks failed; page not built. Run check.py for details.")
            return 1
    out = a.output or os.path.join(os.getcwd(), safe_name(lesson["title"]) + ".html")
    try:
        build(lesson, out)
    except L.LessonError as e:
        print(f"[错误 / error] {e}")
        return 1
    size = os.path.getsize(out) / 1024 / 1024
    print(f"已生成 / built: {out}  ({size:.1f} MB)")
    return 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        try:
            _s.reconfigure(errors="replace")
        except AttributeError:
            pass
    sys.exit(main())
