# agent-setup

Mi setup para trabajar con agentes de Claude Code: instrucciones globales, hooks, skills y un
comando para llevar varias líneas de trabajo en paralelo. Inspirado en
[alvaro-freire/agent-framework](https://github.com/alvaro-freire/agent-framework) y adaptado a
cómo trabajo yo: análisis de datos y ML iterativo (calving-detection, heats-detection, airflow).

## Ideas

1. **Un hilo de T3 Code = una línea de trabajo**, con su worktree, su rama y su handoff. Contexto pequeño y de
   un solo tema; nada de sesiones de una semana que se compactan diez veces.
   → [docs/lineas-en-paralelo.md](docs/lineas-en-paralelo.md)
2. **No vigilo sesiones.** Lo largo corre en segundo plano y un aviso de escritorio me dice cuándo
   una sesión acabó o necesita algo.
3. **El contexto del proyecto vive en el repo** (`CLAUDE.md`, skills del repo), no en mis prompts.
   Una corrección que doy dos veces se convierte en regla (`/harden`).
4. **Autonomía en lo reversible**, freno en lo que no lo es: hooks contra force-push, `git add -A`,
   push a ramas protegidas, merges y escrituras en la BD principal.
5. **Medir**: `/revisar-uso` compara cada dos semanas con la línea base.

## Qué hay

| Ruta | Qué |
|---|---|
| `claude/CLAUDE.md` | instrucciones globales (→ `~/.claude/CLAUDE.md`) |
| `settings/settings.json` | modelo, esfuerzo `high` y registro de hooks; se fusiona en `~/.claude/settings.json` |
| `hooks/notify.py` | aviso de escritorio (`notify-send`) al acabar un turno de más de 60 s o cuando Claude necesita algo |
| `hooks/context-guard.py` | a partir de 150k tokens de contexto, le pide a Claude que proponga `/handoff` y una sesión nueva (una vez por cada 50k) |
| `hooks/guard-git.py` | deny: `push --force`, `git add -A/./-u`, `gh pr merge --admin`; ask: push a main/master/develop, merges, `reset --hard`, `clean -f`, `branch -D`, `POSTGRES_ESCRITURA` |
| `hooks/worktree-links.py` | SessionStart: en un worktree que no es el principal, enlaza los datos ignorados que lista `<repo>/.claude/worktree-links` |
| `bin/linea` | `linea lista/ruta/enlazar`: estado de las líneas (worktrees), ruta del handoff y enlazar datos a mano |
| `skills/handoff` | `/handoff`: guarda el estado en `~/.claude/lineas/<repo>/<linea>.md` |
| `skills/retomar` | `/retomar`: sesión nueva desde el handoff, comprobando el estado real |
| `skills/harden` | convierte una corrección repetida en una regla duradera |
| `skills/revisar-uso` | métricas de los transcripts frente a la línea base |
| `skills/limpiar-hilos` | `/limpiar-hilos`: settle de los hilos que no son dueños de ninguna línea; el orquestador la pasa al retomar |
| `skills/orquestar` | `/orquestar`: reparte una tarea en partes paralelas (hilo y worktree cada una), con el OK al reparto y PR sin merge |
| `templates/CLAUDE.proyecto.md` | esqueleto del `CLAUDE.md` de un repo |

Las skills y el `CLAUDE.md` de cada proyecto (p. ej. `informe-telemetria` en calving-detection)
viven en su repo, en `.claude/`, para que las use cualquiera del equipo.

## Instalar

```bash
git clone git@github.com:xoelmv/agent-setup.git ~/agent-setup
cd ~/agent-setup
./install.sh --dry-run
./install.sh
```

Enlaza `claude/CLAUDE.md`, `skills/*`, `hooks/*` y `bin/*` en `~/.claude` (y `linea` en
`~/.local/bin`), y fusiona `settings/settings.json` en `~/.claude/settings.json`. Lo que reemplaza va
a `~/.claude/backup-<fecha>/`. Es idempotente. Necesita `python3`, `git`, `gh` y `notify-send`
(GNOME/KDE; sin él, los avisos se omiten).

Como lo instalado son enlaces, un cambio aquí vale al momento. Commit y push para no perderlo.

Variables:
- `LINEAS_REPOS` (por defecto `~/Desktop/innogando/projects`): los repos que recorre `linea lista`.
- `NOTIFY_MIN_S` (60) y `CONTEXT_WARN_K` (150).

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Para probar un hook a mano:

```bash
echo '{"tool_name":"Bash","tool_input":{"command":"git add -A"},"cwd":"."}' | python3 hooks/guard-git.py
```

## Créditos

Basado en ideas y en el extractor de métricas de
[alvaro-freire/agent-framework](https://github.com/alvaro-freire/agent-framework) (MIT). Licencia: [MIT](LICENSE).
