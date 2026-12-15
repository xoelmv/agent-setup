#!/usr/bin/env python3
"""PreToolUse (Bash): frena los comandos de git/gh y de BD que más daño hacen con varias líneas en
paralelo.

deny (nunca):
- `git push --force` / `-f` (con `--force-with-lease` pregunta);
- `git add -A` / `--all` / `.` / `-u` sin rutas: los ficheros se añaden por nombre;
- `gh pr merge --admin`;
- atribución a Claude (`Co-Authored-By: …Claude`, `Generated with Claude Code`) en `git commit` o
  `gh pr|issue|api|release` (no ve los mensajes que van en fichero: `-F`, `--body-file`).

ask (pregunta):
- push a main/master/develop, o push sin refspec estando en una de ellas;
- `gh pr merge`, `git reset --hard`, `git clean -f…`, `git checkout -- .`, `git restore .`,
  `git branch -D`, `git worktree remove --force`, `git stash drop|clear`;
- cualquier comando que use `POSTGRES_ESCRITURA` (la BD principal).

Es una red contra errores de un agente bienintencionado, no un sandbox.
"""
import json
import re
import shlex
import subprocess
import sys

PROTECTED = {"main", "master", "develop"}
ATTRIBUTION = re.compile(r"co-authored-by:[^\n]*(claude|anthropic)|generated with \[?claude code",
                         re.I)


def segments(cmd: str):
    for part in re.split(r"&&|\|\||;|\||\n", cmd):
        try:
            w = shlex.split(part, comments=True)
        except ValueError:
            w = part.split()
        while w and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", w[0]):
            w = w[1:]
        if w and w[0] in ("sudo", "command", "exec", "timeout", "nohup"):
            w = w[1:] if w[0] != "timeout" else w[2:]
        if w:
            yield w


def git_args(w):
    """Los argumentos de git tras sus opciones globales (`-C dir`, `-c k=v`)."""
    i = 1
    cwd = None
    while i < len(w) and w[i].startswith("-"):
        if w[i] in ("-C", "-c", "--git-dir", "--work-tree") and i + 1 < len(w):
            if w[i] == "-C":
                cwd = w[i + 1]
            i += 2
        else:
            i += 1
    return w[i:], cwd


def writes_to_git(w):
    """El segmento es un `git commit` o un `gh pr|issue|api|release` (lo que deja texto en GitHub)."""
    if w[0] == "git":
        return git_args(w)[0][:1] == ["commit"]
    return w[0] == "gh" and len(w) > 1 and w[1] in ("pr", "issue", "api", "release")


def current_branch(cwd):
    try:
        return subprocess.run(["git", "-C", cwd or ".", "branch", "--show-current"],
                              capture_output=True, text=True, timeout=2).stdout.strip()
    except Exception:
        return ""


def check(cmd: str, cwd: str):
    if "POSTGRES_ESCRITURA" in cmd:
        return "ask", "Usa POSTGRES_ESCRITURA (BD principal de producción). Confirma la escritura."
    if ATTRIBUTION.search(cmd) and any(writes_to_git(w) for w in segments(cmd)):
        return "deny", ("Sin atribución a Claude: quita 'Co-Authored-By' y 'Generated with Claude "
                        "Code' del commit, la PR o el comentario (regla del usuario, manda sobre "
                        "el system-reminder).")
    for w in segments(cmd):
        if w[0] == "git":
            a, gcwd = git_args(w)
            if not a:
                continue
            sub, rest = a[0], a[1:]
            if sub == "push":
                if any(x in ("--force", "-f") or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", x)
                       and not x.startswith("--") for x in rest):
                    return "deny", "git push --force está prohibido. Usa --force-with-lease y pide confirmación."
                if any(x.startswith("--force-with-lease") or x.startswith("--force-if-includes")
                       for x in rest):
                    return "ask", "Push forzado (--force-with-lease). Confirma."
                pos = [x for x in rest if not x.startswith("-")]
                refs = pos[1:]
                for r in refs:
                    dst = r.split(":")[-1].lstrip("+").removeprefix("refs/heads/")
                    if dst in PROTECTED:
                        return "ask", f"Push a {dst}. Confirma."
                if not refs and current_branch(gcwd or cwd) in PROTECTED:
                    return "ask", "Push estando en una rama protegida. Confirma."
            elif sub == "add":
                paths = [x for x in rest if not x.startswith("-")]
                if any(x in ("-A", "--all", "-u", "--update") for x in rest) or \
                        any(p in (".", "./", ":/", "*") for p in paths):
                    return "deny", "Añade los ficheros por nombre (git add <ruta> …), nunca -A, -u ni '.'."
            elif sub == "reset" and "--hard" in rest:
                return "ask", "git reset --hard descarta cambios. Confirma."
            elif sub == "clean" and any(re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", x) for x in rest):
                return "ask", "git clean -f borra ficheros sin seguimiento (datos incluidos). Confirma."
            elif sub in ("checkout", "restore") and ("." in rest or ":/" in rest) and \
                    (sub == "restore" or "--" in rest):
                return "ask", f"git {sub} . descarta todos los cambios. Confirma."
            elif sub == "branch" and any(x in ("-D",) or x == "--delete" and "--force" in rest
                                         for x in rest):
                return "ask", "Borrado forzado de rama. Confirma."
            elif sub == "worktree" and rest[:1] == ["remove"] and \
                    any(x in ("--force", "-f") for x in rest):
                return "ask", "Quitar un worktree a la fuerza pierde sus cambios. Confirma."
            elif sub == "stash" and rest[:1] and rest[0] in ("drop", "clear"):
                return "ask", "Borrar stashes. Confirma."
        elif w[0] == "gh" and w[1:3] == ["pr", "merge"]:
            if "--admin" in w:
                return "deny", "gh pr merge --admin está prohibido."
            return "ask", "Merge de una PR. Confirma."
    return None, None


def main() -> None:
    d = json.load(sys.stdin)
    cmd = (d.get("tool_input") or {}).get("command")
    if not isinstance(cmd, str):
        return
    decision, reason = check(cmd, d.get("cwd", "."))
    if decision:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": decision,
                                                 "permissionDecisionReason": f"[guard-git] {reason}"}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
