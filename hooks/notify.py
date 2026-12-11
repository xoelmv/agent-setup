#!/usr/bin/env python3
"""Avisos de escritorio (notify-send) para no vigilar sesiones.

- UserPromptSubmit: apunta cuándo empezó el turno.
- Stop: si el turno duró más de NOTIFY_MIN_S (60 s), avisa con el repo, la rama y el principio
  de la última respuesta.
- Notification: Claude necesita algo (permiso, lleva rato esperando): avisa siempre.

Nunca bloquea ni falla: cualquier error se ignora.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

STATE = Path(os.path.expanduser("~/.claude/state/notify"))
MIN_S = int(os.environ.get("NOTIFY_MIN_S", "60"))


def where(cwd: str) -> str:
    try:
        top = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=2).stdout.strip()
        br = subprocess.run(["git", "-C", cwd, "branch", "--show-current"],
                            capture_output=True, text=True, timeout=2).stdout.strip()
        if top:
            return f"{Path(top).name} · {br}" if br else Path(top).name
    except Exception:
        pass
    return Path(cwd).name or cwd


def last_text(d: dict) -> str:
    if d.get("last_assistant_message"):
        return str(d["last_assistant_message"])
    p = d.get("transcript_path")
    if not p or not os.path.exists(p):
        return ""
    with open(p, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 300_000))
        lines = f.read().decode("utf-8", "ignore").splitlines()
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("type") != "assistant":
            continue
        for c in reversed(e.get("message", {}).get("content") or []):
            if isinstance(c, dict) and c.get("type") == "text" and c.get("text", "").strip():
                return c["text"]
    return ""


def send(title: str, body: str, urgent: bool = False) -> None:
    if not shutil.which("notify-send"):
        return
    body = " ".join(body.split())
    if len(body) > 220:
        body = body[:217] + "…"
    subprocess.run(["notify-send", "-a", "Claude Code", "-u", "critical" if urgent else "normal",
                    title, body], timeout=3)


def main() -> None:
    d = json.load(sys.stdin)
    ev = d.get("hook_event_name")
    sid = d.get("session_id", "x")
    STATE.mkdir(parents=True, exist_ok=True)
    stamp = STATE / f"{sid}.start"
    if ev == "UserPromptSubmit":
        stamp.write_text(str(time.time()))
    elif ev == "Stop":
        if d.get("stop_hook_active"):
            return
        try:
            t0 = float(stamp.read_text())
        except Exception:
            return
        dur = time.time() - t0
        if dur >= MIN_S:
            send(f"✅ {where(d.get('cwd', '.'))} ({int(dur // 60)} min)", last_text(d))
        stamp.unlink(missing_ok=True)
    elif ev == "Notification":
        send(f"⏳ {where(d.get('cwd', '.'))}", d.get("message", "Claude necesita tu atención"), True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
