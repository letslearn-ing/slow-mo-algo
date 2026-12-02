"""Check which toolchains are present and print the commands to install the missing ones.

    python env_check.py [LANG ...]        e.g.  python env_check.py cpp python

It installs nothing itself: you (the agent) show the commands to the user and run
them with the user's permission. Exit code 0 = everything needed is present.
Standard library only.
"""
import os
import platform
import shutil
import subprocess
import sys

ALL = ["cpp", "python", "go", "java", "js", "ts", "php"]
TOOLS = {  # what must be on PATH
    "cpp": [["g++", "clang++", "c++"]],
    "python": [],  # this script itself runs on Python
    "go": [["go"]],
    "java": [["java"]],
    "js": [["node"]],
    "ts": [["node"]],
    "php": [["php"]],
}
OPTIONAL = {"cpp": ["clang-format"], "go": ["gofmt"]}

INSTALL = {
    "mac": {
        "cpp": "xcode-select --install",
        "python": "xcode-select --install   (or: brew install python)",
        "go": "brew install go",
        "java": "brew install --cask temurin",
        "js": "brew install node",
        "ts": "brew install node",
        "php": "brew install php",
        "clang-format": "brew install clang-format",
        "_pm": "Homebrew: https://brew.sh (if `brew` is missing, ask the user to install it first)",
    },
    "apt": {
        "cpp": "sudo apt-get install -y g++", "python": "sudo apt-get install -y python3",
        "go": "sudo apt-get install -y golang-go", "java": "sudo apt-get install -y default-jdk-headless",
        "js": "sudo apt-get install -y nodejs", "ts": "sudo apt-get install -y nodejs",
        "php": "sudo apt-get install -y php-cli", "clang-format": "sudo apt-get install -y clang-format",
    },
    "dnf": {
        "cpp": "sudo dnf install -y gcc-c++", "python": "sudo dnf install -y python3",
        "go": "sudo dnf install -y golang", "java": "sudo dnf install -y java-latest-openjdk-devel",
        "js": "sudo dnf install -y nodejs", "ts": "sudo dnf install -y nodejs",
        "php": "sudo dnf install -y php-cli", "clang-format": "sudo dnf install -y clang-tools-extra",
    },
    "pacman": {
        "cpp": "sudo pacman -S --needed gcc", "python": "sudo pacman -S --needed python",
        "go": "sudo pacman -S --needed go", "java": "sudo pacman -S --needed jdk-openjdk",
        "js": "sudo pacman -S --needed nodejs", "ts": "sudo pacman -S --needed nodejs",
        "php": "sudo pacman -S --needed php", "clang-format": "sudo pacman -S --needed clang",
    },
    "windows": {
        "cpp": "winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT",
        "python": "winget install -e --id Python.Python.3.12",
        "go": "winget install -e --id GoLang.Go",
        "java": "winget install -e --id EclipseAdoptium.Temurin.21.JDK",
        "js": "winget install -e --id OpenJS.NodeJS.LTS",
        "ts": "winget install -e --id OpenJS.NodeJS.LTS",
        "php": "winget install -e --id PHP.PHP.8.4",
        "clang-format": "winget install -e --id LLVM.LLVM",
        "_pm": "After installing, open a NEW terminal so PATH is refreshed.",
    },
}


def system():
    s = platform.system()
    if s == "Darwin":
        return "mac"
    if s == "Windows":
        return "windows"
    for pm in ("apt-get", "dnf", "pacman"):
        if shutil.which(pm):
            return "apt" if pm == "apt-get" else pm
    return "linux-unknown"


def node_version():
    n = shutil.which("node")
    if not n:
        return None
    try:
        out = subprocess.run([n, "--version"], capture_output=True, text=True, timeout=10).stdout.strip()
        return tuple(int(x) for x in out.lstrip("v").split(".")[:2])
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def ts_ok(v):
    # Type stripping is on by default from Node 22.18 (LTS) and 23.6.
    return v is not None and (v >= (23, 6) or (v[0] == 22 and v >= (22, 18)))


def main():
    langs = [a for a in sys.argv[1:] if a in ALL] or ["cpp"]
    sysname = system()
    table = INSTALL.get(sysname, {})
    print(f"system: {sysname} ({platform.platform()}), python {platform.python_version()}")
    missing = []
    for lang in langs:
        ok = all(any(shutil.which(t) for t in group) for group in TOOLS[lang])
        if lang == "ts" and ok and not ts_ok(node_version()):
            ok = False
            print("ts: node is too old for .ts files (need 22.18+ or 23.6+)")
        print(f"{lang}: {'OK' if ok else 'MISSING'}")
        if not ok:
            missing.append(lang)
        for opt in OPTIONAL.get(lang, []):
            have = shutil.which(opt) is not None
            print(f"  {opt} (formatter, optional): {'OK' if have else 'missing'}")
            if not have and opt in table:
                print(f"    install: {table[opt]}")
    if missing:
        print("\nTo install (show these to the user and run them with permission):")
        for lang in missing:
            print(f"  {lang}: {table.get(lang, 'no known command for this system: ask the user to install it')}")
        if "_pm" in table:
            print("  note:", table["_pm"])
        print("If installing fails, tell the user what is missing; the lesson can still be built with "
              '"unverified": true and will be marked as not verified by running.')
        return 1
    print("\nAll needed toolchains are present.")
    return 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        try:
            _s.reconfigure(errors="replace")
        except AttributeError:
            pass
    sys.exit(main())
