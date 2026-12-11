"""Fusiona settings/settings.json del repo en ~/.claude/settings.json.

- Claves de primer nivel distintas de `hooks`: las del repo mandan (dicts, fusión recursiva).
- `hooks`: en cada evento se quitan los grupos que ya llaman a un hook de este repo
  (~/.claude/hooks/<fichero de hooks/>) y se añaden los del repo. Los demás hooks se conservan.

python3 merge.py <repo-settings> <destino> [--dry-run]
"""
import json
import os
import sys

src, dst = sys.argv[1], sys.argv[2]
dry = "--dry-run" in sys.argv
ours = set(os.listdir(os.path.join(os.path.dirname(os.path.abspath(src)), "..", "hooks")))

new = json.load(open(src))
cur = json.load(open(dst)) if os.path.exists(dst) else {}


def deep(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            deep(a[k], v)
        else:
            a[k] = v


def is_ours(group):
    return any(any(f"/.claude/hooks/{h}" in (x.get("command") or "") for h in ours)
               for x in group.get("hooks", []))


out = json.loads(json.dumps(cur))
deep(out, {k: v for k, v in new.items() if k != "hooks"})
hooks = out.setdefault("hooks", {})
for ev, groups in new.get("hooks", {}).items():
    hooks[ev] = [g for g in hooks.get(ev, []) if not is_ours(g)] + groups

text = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
if dry:
    print(text)
else:
    with open(dst, "w") as f:
        f.write(text)
    print(f"  fusionado en {dst}")
