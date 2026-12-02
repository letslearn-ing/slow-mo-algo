"""Self-test of the skill: the checks of both worked examples, then their pages
(the same as step 3 of skills/slow-mo-algo/INSTALL.md).

    python3 tools/selftest.py

Exit code 0 = everything passed. The pages go to build/ (ignored by git).
Bytecode is not written and the temporary files of the checks are removed, so the
skill folder stays exactly as committed. Standard library only.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "slow-mo-algo")
EXAMPLES = ["example", "example-graph"]
CHECKS = [("check_script.py", "problem.md"), ("check_script.py", "script.md"),
          ("check_storyboard.py", "storyboard.md"), ("check.py", "lesson.json")]


def tool_version(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (r.stdout or r.stderr).strip().splitlines()[0]
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return "missing"


def run(args, tmp):
    # -I: ignore the environment and the current folder; -B: no __pycache__ in the skill folder
    env = dict(os.environ, TMPDIR=tmp, TEMP=tmp, TMP=tmp)
    r = subprocess.run([sys.executable, "-I", "-B"] + args, cwd=ROOT, env=env, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    print(f"python {sys.version.split()[0]} | {tool_version(['g++', '--version'])} | "
          f"{tool_version(['clang-format', '--version'])}")
    out_dir = os.path.join(ROOT, "build")
    os.makedirs(out_dir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="sma-selftest-")
    failed = 0
    try:
        for ex in EXAMPLES:
            folder = os.path.join(SKILL, "references", ex)
            for script, name in CHECKS:
                code, out = run([os.path.join(SKILL, "scripts", script), os.path.join(folder, name)], tmp)
                ok = code == 0 and out.splitlines()[-1:] == ["通过 / PASS"]
                print(f"{'PASS' if ok else 'FAIL'}  {ex}/{name}")
                if not ok:
                    failed += 1
                    print(out)
            page = os.path.join(out_dir, f"slow-mo-algo-{ex}.html")
            code, out = run([os.path.join(SKILL, "scripts", "build.py"), os.path.join(folder, "lesson.json"),
                             "-o", page], tmp)
            ok = code == 0 and os.path.exists(page)
            size = os.path.getsize(page) / 1024 / 1024 if ok else 0
            print(f"{'PASS' if ok else 'FAIL'}  {ex}: page built ({size:.1f} MB)")
            if not ok:
                failed += 1
                print(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{'all passed' if not failed else f'{failed} failed'}")
    return 1 if failed else 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(errors="replace")
        except AttributeError:
            pass
    sys.exit(main())
