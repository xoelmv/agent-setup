---
name: retomar
description: Retoma una línea de trabajo en una sesión nueva desde su handoff. Úsala con "/retomar", "sigue con la línea", "¿por dónde íbamos?", "continúa lo de ayer".
---

0. Si estás en un worktree que no es el checkout principal y le falta la caché o el `.env`, ejecuta
   `linea enlazar`. Pasa con los worktrees que crea T3 Code desde la interfaz.
1. `linea ruta` da el handoff de esta carpeta. Lee la cabecera y el bloque más reciente; los
   anteriores solo si el reciente remite a ellos.
2. Comprueba el estado real, no te fíes de la memoria del handoff:
   - `git status --short` y `git log --oneline -5`;
   - si el handoff cita procesos en marcha, mira si siguen vivos o si su log ya terminó;
   - si cita ficheros o runs, que existan.
3. Resume en 5 líneas como mucho: objetivo, dónde estamos, qué cambió desde el handoff (si algo) y
   el siguiente paso.
4. Empieza el "Siguiente" sin pedir confirmación, salvo que el estado real contradiga el handoff:
   entonces di qué no cuadra y pregunta.
