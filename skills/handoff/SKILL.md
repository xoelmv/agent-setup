---
name: handoff
description: Guarda el estado de esta sesión para seguir en otra limpia. Úsala con "/handoff", "guarda lo importante", "lo dejo aquí", "seguimos mañana", "prepara el prompt para otra sesión", o cuando el hook context-guard avise de que el contexto es grande.
---

1. `linea ruta` da el fichero de handoff de esta carpeta (`~/.claude/lineas/<repo>/<linea>.md`).
   Si no existe, créalo con esta cabecera: `# <repo> · <linea>`, y debajo rama, worktree, objetivo
   y "hecho cuando".
2. Añade un bloque nuevo **debajo de la cabecera y encima de los anteriores**, de 15 líneas como
   mucho:

   ```
   ## AAAA-MM-DD HH:MM
   - Hecho: … (con SHA, ruta o nombre del run; nada que no se pueda comprobar)
   - Datos/artefactos: qué ficheros, runs o tablas están al día y cuáles no
   - Procesos en marcha: nombre de `largo` (`largo lista`), log y cómo saber si terminó
   - Decisiones y reglas nuevas que dio el usuario (y si ya están en el CLAUDE.md del repo)
   - Dudas abiertas
   - Siguiente: una acción concreta, la primera que hará la sesión nueva
   ```
3. Deja solo los 3 bloques más recientes y borra los demás.
4. Si en la sesión salió una regla de negocio o del proyecto que no está en el `CLAUDE.md` del repo,
   propón la línea exacta para añadirla (no la añadas sin decirlo).
5. Termina ofreciendo, en una línea, abrir un hilo nuevo de T3 Code para seguir. Si el usuario
   dice que sí, o ya lo pidió ("handoff y sigue"), lánzalo con `t3_thread_launch`:
   - el mismo proyecto;
   - `workspaceStrategy` `{"type": "existing_worktree", "worktreePath": "<esta carpeta>"}` (la
     misma ruta), o `root` si estás en el checkout principal;
   - `title` `<repo> · <linea>`;
   - `message` `/retomar`.

   Después dale su `link`, corrige el id en la fila de tu línea del REGISTRO (o pídeselo a tu
   orquestador) y marca este hilo como terminado con `t3_thread_organize` `settle` sin `threadId`
   (se aplica al acabar el turno). No le pidas al usuario que lo archive.

No hagas commit del handoff: vive fuera del repo.
