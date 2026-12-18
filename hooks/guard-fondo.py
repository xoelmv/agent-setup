#!/usr/bin/env python3
"""PreToolUse (Bash): los procesos que tienen que sobrevivir al hilo van con `largo`.

T3 Code mata el cgroup de la sesión del agente al cerrar un hilo (handoff), y con él todo lo que
lanzó: `run_in_background`, `nohup`, `setsid`, `disown` o `&` no lo salvan. Pasó varias veces
con entrenamientos (kpis-anteayer, 18-12-2026: tres procesos muertos a las 18:44 sin escribir en
sus logs).

deny:
- Bash con `run_in_background: true` cuyo comando no empieza por `largo`;
- `nohup`, `setsid`, `disown` o un `&` que manda algo a segundo plano, en cualquier comando.

Pasan: `largo …` (también `largo espera` en segundo plano, que es como se espera), `systemd-run`,
`&&`, `&>`, `2>&1`, `|&`. Es una red contra errores de un agente bienintencionado, no un sandbox.
"""
import json
import re
import sys

LARGO = re.compile(r"^\s*(cd\s+\S+\s*&&\s*)?([A-Za-z_][A-Za-z0-9_]*=\S*\s+)*(largo|systemd-run)\b")
DETACH = re.compile(r"(^|[\s;&|(])(nohup|setsid|disown)\b")
AMP = re.compile(r"(?<![&>|<\d])&(?![&>\d])")

MSG = ("Un proceso lanzado desde el hilo muere cuando el hilo se cierra (handoff): T3 mata su cgroup, "
       "aunque uses run_in_background, nohup, setsid o &. Lánzalo con "
       "`largo lanza <nombre> [--log FICHERO] -- <comando>` (systemd de usuario, sobrevive al hilo) "
       "y espera con `largo espera <nombre>` en segundo plano. Ayuda: `largo --help`.")


def quitar_cadenas(cmd: str) -> str:
    """Quita el contenido de las comillas y los heredocs, para no ver `&` o `nohup` en textos."""
    cmd = re.sub(r"<<-?\s*'?\"?(\w+)'?\"?.*?\n\1\b", "", cmd, flags=re.S)
    return re.sub(r"'[^']*'|\"(\\.|[^\"\\])*\"", "''", cmd)


def main():
    try:
        p = json.load(sys.stdin)
    except Exception:
        return
    if p.get("tool_name") != "Bash":
        return
    ti = p.get("tool_input") or {}
    cmd = ti.get("command") or ""
    if LARGO.search(cmd):
        return
    limpio = quitar_cadenas(cmd)
    motivo = None
    if ti.get("run_in_background"):
        motivo = "run_in_background sin `largo`"
    elif DETACH.search(limpio):
        motivo = "nohup/setsid/disown"
    elif AMP.search(limpio):
        motivo = "`&` (segundo plano)"
    if motivo:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": f"guard-fondo ({motivo}): {MSG}"}}))


if __name__ == "__main__":
    main()
