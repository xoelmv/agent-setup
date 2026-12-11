"""linea nueva → lista → cerrar sobre un repo de prueba."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LINEA = Path(__file__).resolve().parent.parent / "bin" / "linea"


class Linea(unittest.TestCase):
    def test_ciclo(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            repo = t / "repos" / "demo"
            (repo / "data" / "cache").mkdir(parents=True)
            (repo / ".claude").mkdir()
            env = {**os.environ, "HOME": str(t / "home"), "LINEAS_REPOS": str(t / "repos")}
            sh = lambda *a, cwd=repo: subprocess.run(a, cwd=cwd, env=env, check=True,
                                                     capture_output=True, text=True).stdout
            sh("git", "init", "-q", "-b", "main")
            (repo / ".gitignore").write_text(".env\ndata/cache\ndata/*.csv\n")
            (repo / ".claude" / "worktree-links").write_text(".env\ndata/cache\ndata/*.csv\nREADME.md\n")
            (repo / ".env").write_text("X=1\n")
            (repo / "data" / "cache" / "x").write_text("a")
            (repo / "data" / "w.csv").write_text("b")
            (repo / "README.md").write_text("r")
            sh("git", "add", ".gitignore", ".claude/worktree-links", "README.md")
            sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init")
            out = sh(sys.executable, str(LINEA), "nueva", "uno", "-o", "objetivo X")
            wt = t / "lineas" / "demo-uno"
            self.assertIn("enlaces:  .env, data/cache, data/w.csv", out)
            self.assertIn("T3 Code", out)
            self.assertTrue((wt / "data" / "cache").is_symlink())
            self.assertFalse((wt / "README.md").is_symlink())  # tracked: no se enlaza
            self.assertEqual(sh(sys.executable, str(LINEA), "ruta", cwd=wt).strip(),
                             str(t / "home/.claude/lineas/demo/uno.md"))
            self.assertIn("siguiente: objetivo X", sh(sys.executable, str(LINEA), "lista"))
            (wt / "nuevo.txt").write_text("z")
            r = subprocess.run([sys.executable, str(LINEA), "cerrar", "uno"], cwd=repo, env=env,
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            (wt / "nuevo.txt").unlink()
            sh(sys.executable, str(LINEA), "cerrar", "uno")
            self.assertFalse(wt.exists())
            self.assertEqual((repo / "data" / "cache" / "x").read_text(), "a")
            self.assertTrue((repo / ".env").exists())


if __name__ == "__main__":
    unittest.main()
