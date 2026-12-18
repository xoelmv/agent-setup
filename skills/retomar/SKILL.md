---
name: retomar
description: Retoma una línea de trabajo en una sesión nueva desde su handoff. Úsala con "/retomar", "sigue con la línea", "¿por dónde íbamos?", "continúa lo de ayer".
---

0. Si faltan datos (la caché, el `.env`, el `.venv`), `linea enlazar`. Normalmente no hace falta:
   el hook `worktree-links` ya los enlaza al arrancar la sesión.
1. `linea ruta` da el handoff de esta carpeta. Lee la cabecera y el bloque más reciente; los
   anteriores solo si el reciente remite a ellos.
2. Comprueba el estado real, no te fíes de la memoria del handoff:
   - `git status --short` y `git log --oneline -5`;
   - si el handoff cita procesos en marcha, mira si siguen vivos (`largo estado <nombre>`) o si su log ya terminó, y vuelve a esperarlos con `largo espera <nombre>` en segundo plano;
   - si cita ficheros o runs, que existan.
3. Resume en 5 líneas como mucho: objetivo, dónde estamos, qué cambió desde el handoff (si algo) y
   el siguiente paso.
4. Empieza el "Siguiente" sin pedir confirmación, salvo que el estado real contradiga el handoff:
   entonces di qué no cuadra y pregunta.
