#!/usr/bin/env python3
"""UserPromptSubmit: si el contexto de la sesión pasa de CONTEXT_WARN_K (150k tokens), se lo dice a
Claude para que proponga `/handoff` y una sesión nueva.

Avisa una vez por cada tramo de 50k (150k, 200k, 250k…) para no repetirse en cada prompt. El
tamaño sale del `usage` de la última respuesta en el transcript (la entrada del hook no lo trae).
Nunca bloquea.
"""
import json
import os
import sys
from pathlib import Path

STATE = Path(os.path.expanduser("~/.claude/state/context-guard"))
WARN = int(os.environ.get("CONTEXT_WARN_K", "150")) * 1000
STEP = 50_000


def context_tokens(path: str) -> int:
    if not path or not os.path.exists(path):
        return 0
    with open(path, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 2_000_000))
        lines = f.read().decode("utf-8", "ignore").splitlines()
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("type") == "system" and e.get("subtype") == "compact_boundary":
            return 0
        if e.get("type") != "assistant" or e.get("isSidechain"):
            continue
        u = e.get("message", {}).get("usage") or {}
        n = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens",
                                        "cache_creation_input_tokens"))
        if n:
            return n
    return 0


def main() -> None:
    d = json.load(sys.stdin)
    n = context_tokens(d.get("transcript_path", ""))
    if n < WARN:
        return
    band = (n - WARN) // STEP
    STATE.mkdir(parents=True, exist_ok=True)
    f = STATE / f"{d.get('session_id', 'x')}.band"
    try:
        if int(f.read_text()) >= band:
            return
    except Exception:
        pass
    f.write_text(str(band))
    msg = (f"[context-guard] Esta sesión ya lleva ~{n // 1000}k tokens de contexto. Con tanto "
           "contexto razonas peor y cada turno es más lento. Al terminar lo que pide este mensaje, "
           "díselo al usuario en una línea y propón ejecutar /handoff y seguir en una sesión nueva "
           "con /retomar. Si el mensaje es de otro tema, propónlo antes de empezar.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": msg}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
