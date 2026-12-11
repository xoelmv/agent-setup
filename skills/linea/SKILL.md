---
name: linea
description: Abre, lista o cierra líneas de trabajo en paralelo (worktree + rama + sesión + handoff). Úsala con "/linea", "abre una línea para…", "nueva línea", "¿qué líneas tengo?", "estado de las líneas", "cierra la línea", "trabajar en paralelo".
argument-hint: "nueva <nombre> <objetivo> | lista | cerrar <nombre>"
---

Todo pasa por el comando `linea` (`~/.claude/bin/linea`, `linea -h`). Flujo y reglas:
`~/.claude/agent-setup/docs/lineas-en-paralelo.md`.

**nueva**
1. Antes de crearla, deja claro con el usuario en una frase el objetivo y el criterio de "hecho"
   (algo contable: "los 121 tramos de test repuntuados y la página regenerada", no "mejorar X").
   Si ya los dio, no preguntes.
2. `linea nueva <nombre> -o "<objetivo>"` desde el repo (o `-r <repo>`). La base por defecto es la
   rama actual del checkout principal; usa `-b` si el usuario dice otra.
3. Escribe en el handoff que imprime el "Hecho cuando" y, si hace falta, el contexto mínimo para
   empezar (ficheros, issue, datos).
4. Dile al usuario cómo abrirla (`code <worktree>` y `/retomar` en la sesión nueva). Tú no trabajas
   en ese worktree desde esta sesión.

**lista**: `linea lista` y resume en una línea por línea de trabajo: qué falta y si alguna está
parada (handoff de hace más de un día, cambios sin push, PR con cambios pedidos).

**cerrar**: solo con la PR fusionada o si el usuario la abandona. `linea cerrar <nombre>`; si se
niega por cambios sin subir, enséñalos y pregunta antes de `--forzar`.

Gotchas:
- Las rutas de `<repo>/.claude/worktree-links` (caché, datasets, `.venv`) son enlaces al checkout
  principal: **se comparten entre líneas**. Dos líneas no deben regenerar a la vez el mismo dataset
  o la misma caché; escribe salidas nuevas con un nombre propio de la línea.
- Como mucho 3–4 líneas activas a la vez: el cuello de botella es la revisión del usuario.
