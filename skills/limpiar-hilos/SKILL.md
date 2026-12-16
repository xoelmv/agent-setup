---
name: limpiar-hilos
description: Deja en T3 Code solo los hilos vivos y marca como terminados (settle) los que ya no son dueños de nada. Úsala con "/limpiar-hilos", "limpia los hilos", "hay muchos hilos abiertos", "interfaz limpia"; el orquestador la pasa sola al retomar y tras cada handoff de una línea.
---

Un hilo sigue abierto solo si es el hilo actual de una línea o de un orquestador. Todo lo demás se
marca como terminado (settle) para que el usuario no se líe. Settle es reversible (`unsettle`).

1. `t3_thread_list` con `allProjects: true` y `settled: false`.
2. Saca la lista de hilos vivos:
   - el hilo de la cabecera y los de la tabla «Líneas» de `~/.claude/lineas/REGISTRO.md`;
   - los orquestadores de «Orquestadores aparte» y los hilos de las líneas de su
     `aparte/<slug>/REGISTRO.md` que no pongan `(settled)`. Solo los lees: no cambias ese registro.
3. Marca con `t3_thread_organize` `settle` los demás. Por ejemplo:
   - los hilos de una línea anteriores a su último `/handoff` (mismo título, otro id);
   - los orquestadores anteriores;
   - los hilos de tareas cerradas o con la PR entregada y sin línea en el registro;
   - las líneas en pausa: se quedan en el registro con `(settled; unsettle al retomar)` junto al
     enlace.

   No hagas settle de un hilo con `status` `running` o `starting`, ni de uno con una petición
   pendiente: díselo al usuario.
4. Si un hilo vivo no está en el registro (por ejemplo, el hilo nuevo de un `/handoff`), corrige
   el registro: pon el id nuevo en su fila y marca como terminado el hilo viejo.
5. Dale al usuario una tabla corta con los hilos que quedan abiertos (`link` y para qué son) y el
   número de hilos que has marcado como terminados.
