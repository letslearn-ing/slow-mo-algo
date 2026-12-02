"""Compile and run one source file in any supported language.

    python run.py FILE [--lang cpp] < input.txt

Used by check.py; also handy on its own. Standard library only.
"""
import os
import shutil
import subprocess
import sys
import tempfile

EXT = {".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp", ".py": "python", ".go": "go",
       ".java": "java", ".js": "js", ".mjs": "js", ".ts": "ts", ".php": "php"}
WIN = os.name == "nt"


class ToolMissing(Exception):
    pass


def lang_of(path, lang=None):
    if lang:
        return lang
    ext = os.path.splitext(path)[1].lower()
    if ext not in EXT:
        raise ToolMissing(f"不认识的扩展名 / unknown extension: {ext}")
    return EXT[ext]


def python_cmd():
    return sys.executable or shutil.which("python3") or shutil.which("python")


def tool(*names):
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    return None


def prepare(path, lang=None, workdir=None):
    """Return the command list that runs `path` (compiling first when needed)."""
    lang = lang_of(path, lang)
    path = os.path.abspath(path)
    workdir = workdir or tempfile.mkdtemp(prefix="sma-")
    if lang == "cpp":
        cxx = tool("g++", "clang++", "c++")
        if not cxx:
            raise ToolMissing("没有 C++ 编译器（g++ 或 clang++）/ no C++ compiler")
        exe = os.path.join(workdir, "a.exe" if WIN else "a.out")
        r = subprocess.run([cxx, "-std=c++17", "-O2", "-o", exe, path], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("编译失败 / compile error:\n" + r.stderr[-3000:])
        return [exe]
    if lang == "python":
        return [python_cmd(), "-I", path]
    if lang == "go":
        go = tool("go")
        if not go:
            raise ToolMissing("没有 Go / no Go toolchain")
        exe = os.path.join(workdir, "a.exe" if WIN else "a.out")
        r = subprocess.run([go, "build", "-o", exe, path], capture_output=True, text=True, cwd=workdir)
        if r.returncode != 0:
            raise RuntimeError("编译失败 / compile error:\n" + r.stderr[-3000:])
        return [exe]
    if lang == "java":
        java = tool("java")
        if not java:
            raise ToolMissing("没有 Java / no Java")
        return [java, path]  # single-file source launch, JDK 11+
    if lang in ("js", "ts"):
        node = tool("node")
        if not node:
            raise ToolMissing("没有 Node.js / no Node.js")
        return [node, path]  # .ts runs on Node with type stripping (see INSTALL.md)
    if lang == "php":
        php = tool("php")
        if not php:
            raise ToolMissing("没有 PHP / no PHP")
        return [php, path]
    raise ToolMissing(f"不支持的语言 / unsupported language: {lang}")


def run(cmd, stdin_text, timeout=10):
    r = subprocess.run(cmd, input=stdin_text, capture_output=True, text=True, timeout=timeout,
                       encoding="utf-8", errors="replace")
    return r.returncode, r.stdout, r.stderr


def same_output(a, b):
    return a.split() == b.split()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    lang = None
    if "--lang" in sys.argv:
        lang = sys.argv[sys.argv.index("--lang") + 1]
    try:
        cmd = prepare(sys.argv[1], lang)
    except (ToolMissing, RuntimeError) as e:
        print(e, file=sys.stderr)
        return 1
    code, out, err = run(cmd, sys.stdin.read())
    sys.stdout.write(out)
    sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main())
