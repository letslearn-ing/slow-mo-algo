"""Build the release zip of the skill and its release notes.

    python3 tools/package.py [--tag vX.Y.Z]

- The version is metadata.version in skills/slow-mo-algo/SKILL.md (three numbers, X.Y.Z).
  With --tag (a release), the tag must be exactly vX.Y.Z.
- CHANGELOG.md must have a section "## X.Y.Z": it becomes the release notes.
- dist/slow-mo-algo-vX.Y.Z.zip holds the folder slow-mo-algo/ with SKILL.md directly
  inside (as INSTALL.md expects), made by `git archive` from HEAD: only committed files,
  nothing from the working tree.
- dist/notes.md: the release notes (the CHANGELOG section, how to install, SHA-256).
Standard library only (plus git).
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = "skills/slow-mo-algo"
NAME = "slow-mo-algo"


def fail(msg):
    print(f"[error] {msg}")
    sys.exit(1)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def skill_version():
    text = open(os.path.join(ROOT, SKILL_DIR, "SKILL.md"), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail("SKILL.md has no frontmatter")
    v = re.search(r'^\s+version:\s*"?([^"\s]+)"?\s*$', m.group(1), re.M)
    if not v or not re.fullmatch(r"\d+\.\d+\.\d+", v.group(1)):
        fail('SKILL.md needs metadata.version with three numbers, e.g. version: "0.6.0"')
    return v.group(1)


def changelog_section(version):
    text = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    m = re.search(rf"^## {re.escape(version)}\b.*?\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m or not m.group(1).strip():
        fail(f"CHANGELOG.md has no section '## {version}'")
    return m.group(1).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", help="the release tag; must be v + the version in SKILL.md")
    a = ap.parse_args()
    version = skill_version()
    if a.tag is not None and a.tag != f"v{version}":
        fail(f"tag {a.tag} does not match the version in SKILL.md ({version})")
    notes = changelog_section(version)
    if git("status", "--porcelain", "--", SKILL_DIR).strip():
        print(f"[warning] {SKILL_DIR} has uncommitted changes; the zip uses the committed files only")

    dist = os.path.join(ROOT, "dist")
    os.makedirs(dist, exist_ok=True)
    zip_name = f"{NAME}-v{version}.zip"
    zip_path = os.path.join(dist, zip_name)
    git("archive", "--format=zip", f"--prefix={NAME}/", "-o", zip_path, f"HEAD:{SKILL_DIR}")

    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
    if f"{NAME}/SKILL.md" not in names:
        fail(f"{NAME}/SKILL.md is not in the zip")
    junk = [n for n in names if "__pycache__" in n or n.endswith((".pyc", ".DS_Store"))]
    if junk:
        fail(f"junk files in the zip: {junk[:5]}")
    sha = hashlib.sha256(open(zip_path, "rb").read()).hexdigest()
    size = os.path.getsize(zip_path) / 1024 / 1024

    with open(os.path.join(dist, "notes.md"), "w", encoding="utf-8") as f:
        f.write(f"{notes}\n\n"
                f"**下载**：`{zip_name}`。交给你的 AI 助手（Claude Code、Codex、GitHub Copilot 等），"
                f"让它照包里的 `INSTALL.md` 安装；也可以自己解压，把 `{NAME}` 文件夹放进 skills 目录，"
                f"见 [README](https://github.com/letslearn-ing/slow-mo-algo#安装)。\n\n"
                f"SHA-256：`{sha}`\n")
    print(f"version {version}: {zip_path} ({size:.1f} MB, {len(names)} files)\nsha256 {sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
