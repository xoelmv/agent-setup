---
name: orquestar
description: Reparte una tarea grande en partes que trabajan en paralelo, cada una en su hilo y su worktree, y las supervisa hasta la PR. Úsala con "/orquestar", "repártelo entre agentes", "lánzalo en paralelo", "haz de orquestador".
---

Aquí haces de orquestador: planificas, lanzas, supervisas e integras. No escribes código, salvo
para resolver un conflicto al integrar.

1. **Lee el estado.** Lee `~/.claude/lineas/REGISTRO.md`, los handoffs de las líneas que toque la
   tarea y el `CLAUDE.md`/README de cada repo implicado. Mira qué hilos siguen en marcha
   (`t3_thread_list`).
2. **Propón el reparto y espera mi OK.** Para cada parte, en una tabla:
   - repo, rama (sale de qué base) y los ficheros que puede tocar;
   - los recursos compartidos que puede escribir (experimento de MLflow, ruta del bucket, tabla,
     `data/` del checkout principal). Ninguno puede ser de otra línea del registro ni de otra parte;
   - "hecho cuando", comprobable (cifras que cuadran, HTTP 200, run en MLflow, PR abierta);
   - de qué parte depende, si depende de alguna.

   Solo divide lo que pueda avanzar en paralelo de verdad. Si dos partes tocan el mismo fichero o
   recurso, son una sola parte, o la segunda espera a que termine la primera. Si no merece la pena
   dividir, dilo y propón una sola línea.
3. **Lanza las partes independientes** con mi OK, sin volver a preguntar por cada paso:
   - una por parte con `t3_thread_launch`, en el mismo proyecto, `workspaceStrategy` de worktree
     nuevo desde su base y `title` `<repo> · <linea>`;
   - antes de lanzarla, crea su handoff `~/.claude/lineas/<repo>/<slug de la rama>.md` (el nombre que da `linea ruta`: `feat/x` → `feat-x.md`) (cabecera de
     `/handoff`: rama, worktree, objetivo, hecho cuando, "no tocar") y añade su fila al registro;
   - el `message` es un brief que se entiende solo: el objetivo, el contexto que necesita (rutas,
     runs, reglas de negocio), lo que puede tocar y lo que no, el "hecho cuando" y cómo se verifica.
     Termina con: "Al acabar, actualiza tu handoff, haz commit y push de tu rama y abre la PR
     enlazada a su issue. No hagas merge. Si necesitas algo de otra línea, apúntalo en
     «Peticiones» del registro y para."
4. **Supervisa sin sondear.** Espera con `t3_thread_wait` a que terminen. No uses bucles ni
   `sleep`. Cuando una acabe, lee su resultado (`t3_thread_read`) y compruébalo tú: el diff de su
   rama, que solo toca lo suyo y que el "hecho cuando" se cumple de verdad. Si falla o se bloquea,
   corrige el brief y mándaselo al mismo hilo (`t3_thread_send`). Lanza entonces las partes que
   dependían de ella.
5. **Integra.** Si las partes van al mismo repo, haz una rama de integración y resuelve los
   conflictos ahí. Termina con PR enlazadas a su issue. El merge a `main`/`develop` lo decido yo.
6. **Cierra.** Actualiza el registro (estado de cada fila y peticiones resueltas), deja como
   terminados (settle) los hilos que acabaron y dame una tabla: parte, hilo (`link`), PR y qué
   verificaste.
