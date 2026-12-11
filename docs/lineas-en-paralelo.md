# Varias líneas de trabajo en paralelo

Una **línea** es una unidad de trabajo con un objetivo y un criterio de "hecho" que se puedan
comprobar. Cada línea tiene su worktree, su rama, su sesión de Claude y su handoff. Yo hago de
director: abro líneas, reviso lo que entregan y decido. Las sesiones hacen el trabajo.

## Por qué así

Hasta diciembre de 2026 trabajaba con una sesión larga por repo: contexto medio de 267k tokens por
turno, sesiones de hasta 8 días y 10 compactaciones, y unos 100 "¿cómo va?". Con varias líneas:
- cada sesión tiene un contexto pequeño y de un solo tema, así que razona mejor y va más rápido;
- mientras una línea entrena o reconstruye un dataset, avanzo en otra en vez de esperar;
- el estado de cada línea está en su handoff, no en mi cabeza ni en un contexto que se compacta.

## El día a día

1. **Abrir.** `linea nueva <nombre> -o "<objetivo>"` desde el repo (o `/linea nueva …` en
   Claude). Crea `../lineas/<repo>-<nombre>` en la rama `feat/<nombre>`, enlaza la caché, los
   datasets y el `.venv` (`<repo>/.claude/worktree-links`) y deja el handoff en
   `~/.claude/lineas/<repo>/<nombre>.md`.
2. **Trabajar.** `code ../lineas/<repo>-<nombre>` (o una pestaña de terminal, o un hilo de T3 Code
   en esa carpeta) y `/retomar`. Le doy el objetivo, el criterio de hecho y me voy a otra línea.
   Los procesos largos corren en segundo plano y el hook `notify` me avisa en el escritorio cuando
   la sesión termina o necesita algo.
3. **Ver el estado.** `linea lista` (o `/linea lista`): por línea, rama, cambios sin commit o push,
   PR y el "Siguiente" del handoff.
4. **Cortar.** Al acabar el día o al pasar de ~150k de contexto (el hook `context-guard` lo
   recuerda): `/handoff` y, al volver, sesión nueva con `/retomar`. Nunca compactar una y otra vez.
5. **Cerrar.** PR fusionada → `linea cerrar <nombre>`. Quita el worktree y archiva el handoff.

## Reglas

- **3–4 líneas activas como mucho.** El cuello de botella es mi revisión, no los agentes.
- **Una línea = una PR.** Si crece, se parte en dos líneas.
- **Objetivo contable**: "los 121 tramos de test repuntuados con v1gps y la página regenerada", no
  "mejorar v1gps".
- **Datos compartidos.** Lo enlazado (caché, datasets, predicciones) es el mismo directorio en todas
  las líneas. Dos líneas no regeneran a la vez el mismo dataset o la misma caché; las salidas nuevas
  llevan el nombre de la línea o un sello de tiempo.
- **Una sesión no toca otro worktree.** Si una línea necesita algo de otra, se pide en su sesión o se
  espera a que su rama se fusione.
- **Investigar y arreglar son dos pasos.** Para un bug difícil, una sesión investiga y deja el
  problema, la evidencia y el criterio de hecho en el handoff (o en una issue); la que arregla
  empieza limpia desde ahí.
- **Lo que me digan dos veces se endurece** (`/harden`): regla en el CLAUDE.md del repo, hook o
  skill, no un recordatorio en el chat.

## Con T3 Code

T3 Code puede crear hilos con su propio worktree y delegar en otros modelos (`delegate_task`). Sirve
igual: un hilo por línea, con el handoff como brief. Si el hilo crea su propio worktree, usa la
misma rama `feat/<nombre>` para que `linea lista` lo vea.

## Qué no he copiado (aún) de agent-framework

El esquema director → PM → workers con hooks que impiden al director trabajar, los paneles de
revisión con varios proveedores, el inbox de preguntas y el control de gasto. Encajan con muchas
PRs de infraestructura en paralelo. Mi trabajo es sobre todo análisis iterativo en uno o dos repos,
donde la revisión es mirar datos y paneles. Lo revisaré con `/revisar-uso` dentro de dos semanas.
