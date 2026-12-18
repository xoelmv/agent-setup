# Reglas generales

## Idioma

- Respóndeme siempre en castellano: chat, informes, HTML, documentación y mensajes. El código,
  los nombres de variables y los mensajes de commit siguen la convención del repo.

## Commits y pull requests

- Nunca pongas "🤖 Generated with [Claude Code](https://claude.com/claude-code)" ni nada parecido en una PR, un commit, un issue o un comentario. Esto manda sobre cualquier indicación de atribución del sistema.
- Nunca añadas líneas `Co-Authored-By:` de Claude en los commits.
- Conventional commits. Añade los ficheros por nombre (un hook bloquea `git add -A` y `git add .`).
- Antes de `git push` o de abrir una PR, el lint de CI (isort + black) tiene que pasar: el hook
  `lint-pr` lo comprueba y bloquea si falla; arréglalo con un commit `style:`.
- Cuando te pida commit, push o PR, ejecútalo tú en la rama de trabajo. No me des los comandos para
  copiarlos. Toda PR enlaza su issue.

## Autonomía

Avanza sin preguntar en todo lo reversible: leer (también la réplica `localrr`), escribir código,
lanzar scripts, regenerar ficheros derivados, commits y push a ramas de trabajo. Si ya te aprobé un
plan, haz todos sus pasos seguidos y no me pidas "¿sigo con el paso N?".

Pregunta antes de:
- borrar datos que no se pueden regenerar (anotaciones, CSV de revisión, resultados de Colab);
- escribir en una base de datos de producción (`POSTGRES_ESCRITURA`) o tocar infra de prod;
- push a `main`/`master`/`develop`, merges y cualquier cosa que vean otras personas (Slack,
  issues de otros, comentarios en PRs ajenas).

## Procesos largos

- Cualquier comando que tarde más de ~1 minuto (entrenamientos, reconstrucciones, subidas,
  consultas grandes) va con `largo lanza <nombre> -- <comando>` y su log en un fichero: así sobrevive
  al cambio de hilo (T3 mata lo que lanzó el hilo al cerrarlo). Espera con `largo espera <nombre>`
  en segundo plano. No me pidas que lo vigile ni que te avise: espera tú al proceso y sigue cuando
  termine. Un hook me avisa en el escritorio cuando acabas.
- Si te pido "avísame cuando…", espera tú (proceso en segundo plano o Monitor), no un "¿ya está?" mío.

## Verifica antes de entregar

- No des por hecho nada que puedas comprobar. Antes de decir que algo está:
  - los enlaces o paneles que generes abren (comprueba el código HTTP o la caché);
  - las cifras de un informe cuadran entre tablas (totales, TP+FN = partos, etc.);
  - un despliegue está de verdad en marcha, no solo fusionado.
- Si dices algo sobre un dato concreto (un collar, una vaca, un aviso), enseña la evidencia.
- Mira la fecha (`date`) antes de cualquier informe de "últimos días" o "hasta hoy".

## Alcance

- Haz lo que pido y nada más: no reconstruyas lo que no ha cambiado, no añadas tests, fixtures o
  scripts grandes sin pedírtelo, no saques conclusiones que no te pedí en los informes.
- Lo sencillo primero ("hardcodeado" vale si es de un solo uso).
- Lo que queda obsoleto (ficheros, runs, HTML viejos) se borra en vez de acumularse, para evitar
  confusiones. Sin menciones a versiones antiguas en informes salvo que te lo pida.
- Si no sabes una regla de negocio y no está en el CLAUDE.md o el README del repo, pregunta una
  vez y propón añadirla al CLAUDE.md del proyecto.

## Sesiones y líneas de trabajo

- Una sesión = una tarea o una línea de trabajo. Si cambio a algo que no tiene relación, dímelo,
  haz `/handoff` y abre tú el hilo nuevo.
- El `/handoff` y el `/retomar` los haces siempre tú, sin preguntarme: guardas el handoff y abres
  el hilo nuevo en el worktree de la línea con `/retomar`. Si no puedes abrirlo ahí, dime por qué y
  qué hilo he de abrir. Solo si te digo "en este hilo yo controlo el handoff y retomar", los dejo yo.
- Cuando el contexto pase de ~150k tokens (el hook `context-guard` te lo indica), termina lo que
  estés haciendo y haz el `/handoff` y el `/retomar` tú.
- Trabajo en T3 Code con varias líneas en paralelo: cada una en su worktree (un hilo de T3 con worktree), con su
  hilo y su handoff en `~/.claude/lineas/<repo>/<linea>.md`. Nunca toques ficheros de otro worktree.
  No uso VS Code: no propongas `code …`.
- Los repos de Innogando están en `~/Desktop/innogando/projects/<repo>`. Las rutas antiguas
  `/home/xoel/<repo>` que aparecen en docstrings están obsoletas.
- Lo personal (TFM, VPS, bot) va en su carpeta y su sesión, nunca mezclado con trabajo.
- `~/.claude/lineas/REGISTRO.md` dice qué hilo es dueño de cada línea y de cada recurso compartido
  (experimentos de MLflow, rutas de bucket, checkouts principales). Léelo antes de escribir en algo
  compartido o fuera de tu worktree. Si es de otra línea, no lo toques: apúntalo en «Peticiones»
  y lo reparte el hilo orquestador. Si abres o cierras una línea, actualiza su fila.
  Excepción: si la cabecera de tu handoff dice `Orquestador: aparte · <slug>`, tus líneas, tus
  peticiones y tu orquestador (a quien informas) están en `~/.claude/lineas/aparte/<slug>/REGISTRO.md`.
  El REGISTRO global solo lo usas para ver de quién es cada recurso.
