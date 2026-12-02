# Installing slow-mo-algo (instructions for an agent)

The user handed you this skill (a folder or a zip) to install. Do these steps, telling the user what you do.

## 1. Put the folder where your agent looks for skills

The folder must be named `slow-mo-algo` and contain `SKILL.md` directly (not `slow-mo-algo/slow-mo-algo/SKILL.md`).

| agent | user-level (all projects) | project-level |
|---|---|---|
| Claude Code | `~/.claude/skills/slow-mo-algo/` | `.claude/skills/slow-mo-algo/` |
| OpenAI Codex | `~/.agents/skills/slow-mo-algo/` (older versions: `~/.codex/skills/`) | `.agents/skills/slow-mo-algo/` |
| GitHub Copilot (VS Code) | `~/.copilot/skills/slow-mo-algo/` | `.github/skills/slow-mo-algo/` |
| other agents | check your agent's documentation; many read `~/.agents/skills/` | `.agents/skills/` |

Ask the user which one they want if it is not obvious; default to user-level. On Windows `~` is `%USERPROFILE%`.

## 2. Install the toolchains

1. Python 3.8+ is required for the scripts. Check `python3 --version` (Windows: `python --version`). If it is missing:
   macOS `xcode-select --install`; Debian/Ubuntu `sudo apt-get install -y python3`; Fedora `sudo dnf install -y python3`; Arch `sudo pacman -S python`; Windows `winget install -e --id Python.Python.3.12`.
2. Ask the user which code languages they will use (default: C++). Run
   `python3 <skill>/scripts/env_check.py cpp python` (list the languages) and show the user the commands it prints for anything missing.
3. Run those commands **with the user's permission**. Commands with `sudo` need the user's password: let the user type it, never ask for it in chat. On Windows, open a new terminal afterwards so PATH is updated.
4. Run `env_check.py` again. If something still fails, tell the user exactly what is missing. The skill still works; lessons in that language are marked "not verified by running".

Notes:
- TypeScript runs with Node's built-in type stripping: Node 22.18+ or 23.6+.
- `clang-format` (C++) and `gofmt` (Go) are optional: they check code layout.

## 3. Test

Run these four; each must end with PASS:
`python3 <skill>/scripts/check_script.py <skill>/references/example-graph/problem.md`,
`python3 <skill>/scripts/check_script.py <skill>/references/example-graph/script.md`,
`python3 <skill>/scripts/check_storyboard.py <skill>/references/example-graph/storyboard.md`,
`python3 <skill>/scripts/check.py <skill>/references/example-graph/lesson.json`.
Then `python3 <skill>/scripts/build.py <skill>/references/example-graph/lesson.json -o slow-mo-algo-example.html` and tell the user they can open that file to see what a lesson looks like (it can be deleted afterwards).

If the user did not hand the skill to you but simply copied the folder, the same environment check happens the first time the skill runs (step 1 of SKILL.md).
