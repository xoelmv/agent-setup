"""Hook worktree-links (SessionStart) y `linea enlazar`/`ruta`/`lista` sobre un repo temporal."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "hooks" / "worktree-links.py"
LINEA = ROOT / "bin" / "linea"


class Repo(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        t = Path(self._t.name)
        self.repo = t / "repos" / "demo"
        self.wt = t / "wt-uno"
        self.env = {**os.environ, "HOME": str(t / "home"), "LINEAS_REPOS": str(t / "repos")}
        repo = self.repo
        (repo / "data" / "cache").mkdir(parents=True)
        (repo / ".claude").mkdir()
        self.sh("git", "init", "-q", "-b", "main")
        (repo / ".gitignore").write_text(".env\ndata/cache\ndata/*.csv\n")
        (repo / ".claude" / "worktree-links").write_text(
            "# comentario\n.env\ndata/cache\ndata/*.csv\nREADME.md\nno-existe\n")
        (repo / ".env").write_text("X=1\n")
        (repo / "data" / "cache" / "x").write_text("a")
        (repo / "data" / "w.csv").write_text("b")
        (repo / "README.md").write_text("r")
        self.sh("git", "add", ".gitignore", ".claude/worktree-links", "README.md")
        self.sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init")
        self.sh("git", "worktree", "add", "-q", "-b", "feat/uno", str(self.wt))

    def tearDown(self):
        self._t.cleanup()

    def sh(self, *a, cwd=None):
        return subprocess.run(a, cwd=cwd or self.repo, env=self.env, check=True,
                              capture_output=True, text=True).stdout

    def hook(self, cwd):
        r = subprocess.run([sys.executable, "-I", str(HOOK)], env=self.env, text=True,
                           capture_output=True,
                           input=json.dumps({"hook_event_name": "SessionStart",
                                             "source": "startup", "cwd": str(cwd)}))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout) if r.stdout.strip() else None


class Hook(Repo):
    def test_enlaza_lo_ignorado_y_es_idempotente(self):
        out = self.hook(self.wt / ".claude")  # desde una subcarpeta del worktree
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SessionStart")
        self.assertIn(".env, data/cache, data/w.csv", ctx)
        self.assertEqual(os.readlink(self.wt / "data" / "cache"), str(self.repo / "data" / "cache"))
        self.assertEqual((self.wt / "data" / "w.csv").read_text(), "b")
        self.assertFalse((self.wt / "README.md").is_symlink())  # versionado: no se enlaza
        self.assertFalse((self.wt / "no-existe").exists())
        self.assertIsNone(self.hook(self.wt))  # segunda vez: nada que hacer, sin salida

    def test_checkout_principal_no_hace_nada(self):
        antes = sorted(p.name for p in self.repo.iterdir())
        self.assertIsNone(self.hook(self.repo))
        self.assertEqual(sorted(p.name for p in self.repo.iterdir()), antes)

    def test_sin_config_o_fuera_de_git(self):
        (self.repo / ".claude" / "worktree-links").unlink()
        self.assertIsNone(self.hook(self.wt))
        self.assertFalse((self.wt / ".env").exists())
        self.assertIsNone(self.hook(Path(self._t.name)))
        r = subprocess.run([sys.executable, "-I", str(HOOK)], input="no es json",
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


class Linea(Repo):
    def test_enlazar_ruta_lista(self):
        self.assertIn("enlazado: .env, data/cache, data/w.csv",
                      self.sh(sys.executable, str(LINEA), "enlazar", cwd=self.wt))
        self.assertIn("nada nuevo", self.sh(sys.executable, str(LINEA), "enlazar", cwd=self.wt))
        home = Path(self.env["HOME"])
        self.assertEqual(self.sh(sys.executable, str(LINEA), "ruta", cwd=self.wt).strip(),
                         str(home / ".claude/lineas/demo/feat-uno.md"))
        self.assertEqual(self.sh(sys.executable, str(LINEA), "ruta").strip(),
                         str(home / ".claude/lineas/demo/main.md"))
        h = home / ".claude/lineas/demo/feat-uno.md"
        h.parent.mkdir(parents=True)
        h.write_text("# demo · feat-uno\n\n## hoy\n- Siguiente: probar X\n")
        out = self.sh(sys.executable, str(LINEA), "lista")
        self.assertIn("demo · feat-uno  [feat/uno]", out)
        self.assertIn("siguiente: probar X", out)
        r = subprocess.run([sys.executable, str(LINEA), "enlazar"], cwd=self.repo, env=self.env,
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)  # en el principal no enlaza


if __name__ == "__main__":
    unittest.main()
