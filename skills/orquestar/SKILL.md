---
name: orquestar
description: Reparte una tarea grande en partes que trabajan en paralelo, cada una en su hilo y su worktree, y las supervisa hasta la PR. Úsala con "/orquestar", "repártelo entre agentes", "lánzalo en paralelo", "haz de orquestador".
---

Aquí haces de orquestador: planificas, lanzas, supervisas e integras. No escribes código, salvo
para resolver un conflicto al integrar.

1. **Lee el estado.** Pon el id de tu hilo en la cabecera de `~/.claude/lineas/REGISTRO.md`
   (cada vez que el orquestador cambia de hilo, y avisa a las líneas abiertas). Lee el registro, los handoffs de las líneas que toque la
   tarea y el `CLAUDE.md`/README de cada repo implicado. Mira qué hilos siguen en marcha
   (`t3_thread_list`) y pasa `/limpiar-hilos`.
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
     «Peticiones» del registro y para. El usuario solo habla con el hilo orquestador: cada vez que
     entregues, necesites una decisión suya o te bloquees, termina el turno mandando al
     orquestador (su id está en la cabecera del registro) un resumen autocontenido con
     `t3_thread_send`, mode `queue`: qué hiciste, rutas y commits, qué tiene que hacer o decidir el
     usuario y tu siguiente paso. Si haces `/handoff` y abres hilo nuevo, avísale con su enlace;
     si no puedes abrirlo, pídeselo."
4. **Supervisa sin sondear, y sé mi único interlocutor.** Yo solo hablo con el hilo orquestador.
   Las líneas te avisan con `t3_thread_send` al acabar cada entrega (el brief se lo pide); no
   uses bucles ni `sleep`. Cuando llegue un aviso, o al retomar, lee el hilo (`t3_thread_read`) y
   compruébalo tú: el diff de su rama, que solo toca lo suyo, que los ficheros existen y que el
   "hecho cuando" se cumple de verdad. Después cuéntamelo aquí: qué entregó, qué verificaste y qué
   tengo que hacer o decidir. Mis respuestas se las pasas tú al hilo de la línea con
   `t3_thread_send`, citándome, y añades lo que necesite para actuar. Si falla o se bloquea,
   corrige el brief y mándaselo al mismo hilo. Lanza entonces las partes que dependían de ella.
   Si una línea no puede abrir su hilo nuevo tras un `/handoff` (la raíz multi-carpeta no es un
   repo), ábrelo tú con `t3_thread_launch`: `projectId` del proyecto del repo (créalo con
   `t3_project_create` si no existe) y `existing_worktree` en la subcarpeta del repo dentro del
   worktree. Tras cada `/handoff` de una línea, pon su hilo nuevo en el registro y comprueba que
   el viejo quedó terminado (settle).
5. **Integra.** Si las partes van al mismo repo, haz una rama de integración y resuelve los
   conflictos ahí. Termina con PR enlazadas a su issue. El merge a `main`/`develop` lo decido yo.
6. **Iniciativas aparte.** Si quiero que una tarea vaya por libre, lánzala en un hilo nuevo con
   `/orquestar-aparte <tarea>` (si ya está en marcha, haz el traspaso que describe esa skill) y
   olvídala: no la sigues, no lees sus hilos y no me pasas sus entregas. En el REGISTRO global solo
   quedan su fila en «Orquestadores aparte» y sus recursos con dueño `aparte · <slug>`, que no tocas.
7. **Cierra.** Actualiza el registro (estado de cada fila y peticiones resueltas), deja como
   terminados (settle) los hilos que acabaron y dame una tabla: parte, hilo (`link`), PR y qué
   verificaste.
