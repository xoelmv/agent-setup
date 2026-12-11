#!/usr/bin/env python3
"""SessionStart: en un worktree de git que no es el checkout principal, enlaza los datos ignorados.

Lee `<checkout principal>/.claude/worktree-links` (una ruta o glob por línea, `#` comenta) y crea
en el worktree un enlace simbólico a cada ruta que exista en el principal, falte en el worktree y
esté ignorada por git (lo versionado ya viene con la rama). Así un worktree nuevo de T3 Code trae
`.env`, `.venv`, la caché y los datasets sin copiarlos.

Idempotente, rápido y nunca falla (exit 0). Si enlaza algo, se lo dice a Claude con
`additionalContext`. `linea enlazar` usa la misma función `enlazar()`.
"""
import json
import subprocess
import sys
from pathlib import Path

CFG = ".claude/worktree-links"


def git(*a, cwd):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, timeout=5)
    return r.stdout.strip() if r.returncode == 0 else ""


def checkouts(path) -> tuple:
    """(raíz del worktree de `path`, checkout principal), o (None, None) si no es un repo."""
    top = git("rev-parse", "--show-toplevel", cwd=path)
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=path)
    if not top or not common:
        return None, None
    return Path(top).resolve(), Path(common).resolve().parent


def enlazar(repo: Path, wt: Path) -> list:
    """Enlaza en `wt` las rutas ignoradas de <repo>/.claude/worktree-links que aún no estén."""
    cfg = repo / CFG
    if not cfg.exists():
        return []
    rels = []
    for rel in (l.strip() for l in cfg.read_text().splitlines()):
        if not rel or rel.startswith("#"):
            continue
        if any(ch in rel for ch in "*?["):
            rels += sorted(str(p.relative_to(repo)) for p in repo.glob(rel))
        else:
            rels.append(rel.rstrip("/"))
    hechos = []
    for rel in rels:
        src, dst = repo / rel, wt / rel
        if not src.exists() or dst.exists() or dst.is_symlink():
            continue
        if subprocess.run(["git", "check-ignore", "-q", rel], cwd=repo, timeout=5).returncode:
            print(f"  ! {rel} no está ignorado por git: no lo enlazo", file=sys.stderr)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.symlink_to(src)
        hechos.append(rel)
    return hechos


def main():
    try:
        cwd = json.load(sys.stdin).get("cwd") or "."
        wt, repo = checkouts(cwd)
        if not wt or wt == repo:
            return
        hechos = enlazar(repo, wt)
        if hechos:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": f"worktree-links: enlazados desde {repo} (compartidos con el "
                                     f"checkout principal): {', '.join(hechos)}"}}))
    except Exception:
        pass


if __name__ == "__main__":
    main()
