---
name: linea
description: Abre, lista o cierra líneas de trabajo en paralelo (worktree + rama + hilo de T3 Code + handoff). Úsala con "/linea", "abre una línea para…", "nueva línea", "¿qué líneas tengo?", "estado de las líneas", "cierra la línea", "trabajar en paralelo".
argument-hint: "nueva <nombre> <objetivo> | lista | cerrar <nombre>"
---

Todo pasa por el comando `linea` (`~/.claude/bin/linea`, `linea -h`). El flujo y sus reglas están
en `~/.claude/agent-setup/docs/lineas-en-paralelo.md`. El usuario trabaja en **T3 Code**: cada
línea es un hilo propio.

**nueva**
1. Antes de crearla, fija con el usuario en una frase el objetivo y el criterio de "hecho". Tiene
   que ser algo contable, como "los 121 tramos de test repuntuados y la página regenerada", no
   "mejorar X". Si ya los dio, no preguntes.
2. Ejecuta `linea nueva <nombre> -o "<objetivo>"` desde el repo, o con `-r <repo>`. La base por
   defecto es la rama actual del checkout principal; usa `-b` si el usuario pide otra.
3. Escribe en el handoff que imprime el "Hecho cuando" y, si hace falta, el contexto mínimo para
   empezar: ficheros, issue y datos.
4. **Abre el hilo** con `t3_thread_launch`:
   - `projectId`: el proyecto de T3 que contiene el repo. Sácalo de `t3_project_list` mirando su
     `workspaceRoot` o sus `trackedFolders`. Hoy es el proyecto "projects".
   - `title`: `<repo> · <nombre>`.
   - `workspaceStrategy`: `{"type": "existing_worktree", "worktreePath": "<worktree>"}`.
   - `message`: `/retomar`.

   No pases modelo ni modos, para heredar los tuyos. Responde con el `link` del hilo. Si T3 no
   acepta el worktree, dile al usuario que cree el hilo a mano en ese proyecto eligiendo
   "worktree existente" con la ruta del worktree, y que escriba `/retomar`.
5. Esta sesión no trabaja en ese worktree.

**lista**: ejecuta `linea lista` y resume con una línea por cada línea de trabajo. Di qué falta y
si alguna está parada: handoff de hace más de un día, cambios sin push o PR con cambios pedidos.

**cerrar**: solo cuando la PR esté fusionada o el usuario abandone la línea. Ejecuta
`linea cerrar <nombre>`. Si se niega por cambios sin subir, enséñalos y pregunta antes de usar
`--forzar`. Después archiva el hilo de T3 si el usuario quiere.

Gotchas:
- Si el usuario creó el hilo con un worktree propio de T3 (desde la interfaz), ese worktree no
  tiene la caché ni los datos: ejecuta `linea enlazar` dentro de él.
- Las rutas de `<repo>/.claude/worktree-links` (caché, datasets, `.venv`, CSV de trabajo) son
  enlaces al checkout principal y **se comparten entre líneas**. Dos líneas no deben regenerar a la
  vez el mismo dataset ni la misma caché.
- Como mucho 3–4 líneas activas a la vez: el cuello de botella es la revisión del usuario.
