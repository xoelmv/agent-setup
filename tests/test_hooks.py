"""python3 -m unittest discover -s tests -v"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / "hooks"


def run(hook, payload, env=None):
    r = subprocess.run([sys.executable, "-I", str(HOOKS / hook)], input=json.dumps(payload),
                       capture_output=True, text=True, env={**os.environ, **(env or {})})
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else None


def decision(cmd, cwd="/tmp"):
    out = run("guard-git.py", {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": cwd})
    return out and out["hookSpecificOutput"]["permissionDecision"]


class GuardGit(unittest.TestCase):
    def test_deny(self):
        for c in ["git push --force origin feat/x", "git push -f", "cd repo && git add -A",
                  "git add .", "git -C /x add --all", "gh pr merge 3 --admin --squash",
                  "git add -u"]:
            self.assertEqual(decision(c), "deny", c)

    def test_ask(self):
        for c in ["git push origin main", "git push origin HEAD:develop",
                  "git push --force-with-lease origin main", "gh pr merge 12 --squash",
                  "git reset --hard HEAD~1", "git clean -fdx", "git checkout -- .",
                  "git restore .", "git branch -D feat/x", "git worktree remove --force ../x",
                  "git stash drop", "psql \"$POSTGRES_ESCRITURA\" -c 'delete from x'"]:
            self.assertEqual(decision(c), "ask", c)

    def test_deny_claude_attribution(self):
        # El commit de kpis-anteayer del 2026-12-15.
        for c in ['git add utils/colab.py && git commit -q -m "feat: datasets v1gps y v1vecinas\n\n'
                  'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin feat/x',
                  'gh pr create --title x --body "Refs #1\n\n🤖 Generated with [Claude Code]'
                  '(https://claude.com/claude-code)"']:
            self.assertEqual(decision(c), "deny", c)
        for c in ["git commit -m 'feat: x'", "echo 'Co-Authored-By: Claude' > notas.txt",
                  # Falso positivo del 2026-12-15: un handoff que cita el hook y la regla.
                  "python3 - <<'EOF'\n- hook en guard-git.py (commit a8e8158): deny si llevan "
                  "`Co-Authored-By: Claude`\nEOF"]:
            self.assertIsNone(decision(c), c)

    def test_allow(self):
        for c in ["git push origin feat/x", "git push -u origin feat/x",
                  "git push --force-with-lease=feat/x:abc123 origin feat/x", "git add utils/x.py README.md",
                  "git status", "git commit -m 'feat: x'", "git reset HEAD~1", "ls -la",
                  "git log --oneline -5", "echo 'git add -A' > notas.txt",
                  "python -m utils.dataset_v1"]:
            self.assertIsNone(decision(c), c)

    def test_push_on_protected_branch(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
            self.assertEqual(decision("git push", d), "ask")
            subprocess.run(["git", "-C", d, "checkout", "-q", "-b", "feat/y"], check=True)
            self.assertIsNone(decision("git push", d))


class GuardFondo(unittest.TestCase):
    """Caso real: kpis-anteayer (18-12-2026) lanzó entrenamientos con run_in_background y luego
    con setsid; murieron al cerrarse su hilo (T3 mata el cgroup de la sesión)."""

    def dec(self, cmd, bg=False):
        ti = {"command": cmd, **({"run_in_background": True} if bg else {})}
        out = run("guard-fondo.py", {"tool_name": "Bash", "tool_input": ti})
        return out and out["hookSpecificOutput"]["permissionDecision"]

    def test_deny(self):
        self.assertEqual(self.dec("python entrenar_colab.py v1gps > log 2>&1", bg=True), "deny")
        for c in ["cd ~/.cache/kpis-anteayer && setsid bash cadena2.sh > cadena2.log 2>&1 < /dev/null &",
                  "nohup python train.py > log &", "python train.py > log 2>&1 &",
                  "sleep 5 & wait", "bash x.sh & disown"]:
            self.assertEqual(self.dec(c), "deny", c)

    def test_allow(self):
        for c, bg in [("largo lanza kpis -- bash cadena2.sh", False),
                      ("largo espera kpis", True),
                      ("cd /x && largo lanza a --log /x/a.log -- python t.py", True),
                      ("systemd-run --user --unit=x bash a.sh", False),
                      ("a && b || c", False), ("cmd &> log", False), ("cmd > log 2>&1", False),
                      ("cmd |& tee log", False), ("echo 'a & b'", False),
                      ("git commit -m \"fix: nohup & setsid\"", False),
                      ("python - <<'EOF'\nprint('x &')\nEOF", False), ("pytest -q", False)]:
            self.assertIsNone(self.dec(c, bg), c)


class ContextGuard(unittest.TestCase):
    def transcript(self, d, tokens):
        p = Path(d) / "t.jsonl"
        p.write_text(json.dumps({"type": "assistant", "message": {"usage": {
            "input_tokens": 10, "cache_read_input_tokens": tokens,
            "cache_creation_input_tokens": 0}, "content": []}}) + "\n")
        return str(p)

    def test_warns_once_per_band(self):
        with tempfile.TemporaryDirectory() as d:
            env = {"HOME": d}
            t = self.transcript(d, 160_000)
            p = {"hook_event_name": "UserPromptSubmit", "session_id": "s1", "transcript_path": t}
            out = run("context-guard.py", p, env)
            self.assertIn("160k", out["hookSpecificOutput"]["additionalContext"])
            self.assertIsNone(run("context-guard.py", p, env))
            t = self.transcript(d, 210_000)
            self.assertIsNotNone(run("context-guard.py", {**p, "transcript_path": t}, env))

    def test_quiet_below(self):
        with tempfile.TemporaryDirectory() as d:
            t = self.transcript(d, 90_000)
            self.assertIsNone(run("context-guard.py", {"session_id": "s", "transcript_path": t},
                                  {"HOME": d}))


class Notify(unittest.TestCase):
    def test_never_fails(self):
        with tempfile.TemporaryDirectory() as d:
            env = {"HOME": d, "PATH": "/nonexistent"}
            for ev in ("UserPromptSubmit", "Stop", "Notification"):
                self.assertIsNone(run("notify.py", {"hook_event_name": ev, "session_id": "s",
                                                    "cwd": d}, env))


if __name__ == "__main__":
    unittest.main()
