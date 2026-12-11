#!/usr/bin/env bash
# Instala agent-setup en ~/.claude con enlaces simbólicos. Idempotente.
#   ./install.sh --dry-run   # qué haría
#   ./install.sh
# Lo que reemplaza va a ~/.claude/backup-<fecha>/. settings.json no se enlaza: se fusiona
# (settings/settings.json manda en model, modelSettings y en los hooks de este repo; el resto de
# claves y otros hooks se conservan).
set -euo pipefail

REPO="$(cd "$(dirname "$0")" && pwd)"
CL="${CLAUDE_HOME:-$HOME/.claude}"
BK="$CL/backup-$(date +%Y%m%d-%H%M%S)"
DRY=0; [[ "${1:-}" == "--dry-run" ]] && DRY=1

run() { if ((DRY)); then echo "  [dry] $*"; else "$@"; fi; }

link() {  # link <origen> <destino>
  local src="$1" dst="$2"
  if [[ -L "$dst" && "$(readlink "$dst")" == "$src" ]]; then return; fi
  if [[ -e "$dst" || -L "$dst" ]]; then
    run mkdir -p "$BK/$(dirname "${dst#$CL/}")"
    run mv "$dst" "$BK/${dst#$CL/}"
    echo "  respaldo: $dst"
  fi
  run mkdir -p "$(dirname "$dst")"
  run ln -s "$src" "$dst"
  echo "  enlace: $dst -> $src"
}

echo "agent-setup: $REPO -> $CL"
link "$REPO" "$CL/agent-setup"
link "$REPO/claude/CLAUDE.md" "$CL/CLAUDE.md"
for d in "$REPO"/skills/*/; do link "${d%/}" "$CL/skills/$(basename "$d")"; done
for f in "$REPO"/hooks/*.py; do link "$f" "$CL/hooks/$(basename "$f")"; done
for f in "$REPO"/bin/*; do
  link "$f" "$CL/bin/$(basename "$f")"
  link "$f" "$HOME/.local/bin/$(basename "$f")"
done

echo "settings.json:"
if ((DRY)); then
  python3 -I "$REPO/settings/merge.py" "$REPO/settings/settings.json" "$CL/settings.json" --dry-run
else
  if [[ -f "$CL/settings.json" ]]; then mkdir -p "$BK"; cp "$CL/settings.json" "$BK/settings.json"; fi
  python3 -I "$REPO/settings/merge.py" "$REPO/settings/settings.json" "$CL/settings.json"
fi
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "OJO: añade ~/.local/bin al PATH para usar 'linea'";; esac
echo "Listo."
