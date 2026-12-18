#!/usr/bin/env python3
"""PreToolUse (Bash y pull_request_create): no deja hacer `git push`, `gh pr create` ni crear una PR
desde T3 si el lint de CI va a fallar.

Solo actúa en repos cuyo workflow usa `Innogando/github-workflows/python-linter` (isort --profile
black y black --check sobre `src_paths`). Pasa lo mismo sobre los .py versionados del repo con
un venv propio (`~/.cache/agent-setup/linters`, se crea la primera vez con las versiones más
recientes, como CI). Si falla, bloquea (exit 2) y dice cómo arreglarlo.
"""
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

VENV = Path.home() / ".cache/agent-setup/linters"


def segments(cmd):
    for part in re.split(r"&&|\|\||;|\||\n", cmd):
        try:
            w = shlex.split(part, comments=True)
        except ValueError:
            w = part.split()
        while w and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", w[0]):
            w = w[1:]
        yield w


def target_dir(cmd, cwd):
    """Directorio del primer `git push` o `gh pr create|ready` del comando, o None."""
    here = cwd
    for w in segments(cmd):
        if not w:
            continue
        if w[0] == "cd" and len(w) > 1:
            here = str(Path(here, w[1]).expanduser())
            continue
        if w[0] == "git":
            i, d = 1, here
            while i < len(w) and w[i].startswith("-"):
                if w[i] == "-C" and i + 1 < len(w):
                    d = str(Path(here, w[i + 1]).expanduser())
                i += 2 if w[i] in ("-C", "-c") else 1
            if w[i:i + 1] == ["push"]:
                return d
        if w[0] == "gh" and w[1:3] in (["pr", "create"], ["pr", "ready"]):
            return here
    return None


def src_paths(root):
    for wf in (root / ".github/workflows").glob("*.y*ml"):
        text = wf.read_text(errors="ignore")
        if "github-workflows/python-linter" in text:
            m = re.search(r"src_paths:\s*['\"]?([^'\"\n]+)", text)
            return (m.group(1) if m else "./src").split()
    return None


def tool(name):
    if not (VENV / "bin" / name).exists():
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True, capture_output=True)
        subprocess.run([str(VENV / "bin/pip"), "install", "-q", "isort", "black"], check=True,
                       capture_output=True)
    return str(VENV / "bin" / name)


def main():
    data = json.load(sys.stdin)
    cwd = data.get("cwd") or "."
    if data.get("tool_name") == "Bash":
        d = target_dir(data.get("tool_input", {}).get("command", ""), cwd)
        if d is None:
            return 0
    else:
        d = cwd
    r = subprocess.run(["git", "-C", d, "rev-parse", "--show-toplevel"], capture_output=True,
                       text=True)
    if r.returncode:
        return 0
    root = Path(r.stdout.strip())
    paths = src_paths(root)
    if not paths:
        return 0
    files = subprocess.run(["git", "-C", str(root), "ls-files", "--", *paths], capture_output=True,
                           text=True).stdout.split()
    files = [f for f in files if f.endswith((".py", ".pyi")) and (root / f).exists()]
    if not files:
        return 0
    bad = []
    r = subprocess.run([tool("isort"), "--check", "--profile", "black", *files], cwd=root,
                       capture_output=True, text=True)
    if r.returncode:
        bad.append("isort:\n" + (r.stderr + r.stdout).strip())
    r = subprocess.run([tool("black"), "--check", *files], cwd=root, capture_output=True,
                       text=True)
    if r.returncode:
        bad.append("black:\n" + "\n".join(l for l in r.stderr.splitlines()
                                          if l.startswith("would reformat")))
    if not bad:
        return 0
    print(f"El lint de CI (python-linter) va a fallar en {root}:\n" + "\n".join(bad) +
          f"\nArréglalo en la raíz del repo con `{VENV}/bin/isort --profile black <ficheros>` y "
          f"`{VENV}/bin/black <ficheros>`, revisa el diff, haz un commit `style:` y vuelve a "
          "intentarlo.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # el hook nunca debe romper la sesión
        print(f"lint-pr: {e}", file=sys.stderr)
        sys.exit(0)
