---
name: orquestar-aparte
description: Convierte este hilo en un orquestador independiente de una iniciativa, que va por libre y no se comunica con el orquestador principal; solo coordina los hilos que lanza él. Úsala con "/orquestar-aparte", "que vaya por libre", "orquestador aparte", "orquestador independiente", "como si fuera otro orquestador".
---

Este hilo es el orquestador de **una iniciativa** (p. ej. «Alerta de vaca inmóvil por
telemetría»). Va por libre: el orquestador principal no la sigue, no lee sus hilos ni te pasa sus
entregas, y tú tampoco le informas a él. Hablo contigo directamente, y tú hablas solo con los hilos
que lances tú (y con los que lancen ellos tras un `/handoff`).

Trabajas como en `/orquestar` (planificar, lanzar, supervisar, integrar y cerrar), pero con estas
diferencias.

## 1. Tu registro

- Elige un slug corto para la iniciativa (`vaca-inmovil`). Tu carpeta es
  `~/.claude/lineas/aparte/<slug>/`, con:
  - `REGISTRO.md`: cabecera con **tu id de hilo** y su enlace, la tabla «Líneas» (línea, hilo,
    worktree, estado) y «Peticiones» entre tus líneas;
  - `orquestador.md`: tu handoff (cabecera y bloques de `/handoff`). El `/retomar` de este hilo
    se hace con «tu handoff es `~/.claude/lineas/aparte/<slug>/orquestador.md`».
- Cuando cambies de hilo (`/handoff` y `/retomar`), pon el id nuevo en la cabecera de tu
  `REGISTRO.md` y avisa a tus líneas abiertas con `t3_thread_send`.

## 2. El REGISTRO global: solo para los recursos

`~/.claude/lineas/REGISTRO.md` es de todos para saber quién escribe en cada recurso compartido. De
él solo tocas:
- tu fila en «Orquestadores aparte» (iniciativa, hilo, carpeta de registro y estado). La creas al
  empezar y la quitas al cerrar;
- las filas de «Recursos compartidos» que reclames, con dueño `aparte · <slug>`. Antes de reclamar
  un recurso, mira que no tenga otro dueño. Al cerrar, déjalas como `libre`.

No escribes en sus «Líneas» ni en sus «Peticiones», y no mandas nada al hilo orquestador
principal. Si necesitas algo de un recurso o una línea que no es tuya, dímelo a mí y para esa parte.

## 3. Las líneas que lanzas

- Lánzalas con `t3_thread_launch` como en `/orquestar`: worktree nuevo, `title` `<repo> · <linea>`
  y el `projectId` del repo. Si el proyecto del repo no existe, créalo con `t3_project_create`.
- Su handoff sigue en `~/.claude/lineas/<repo>/<slug de la rama>.md`, y en la cabecera lleva la
  línea `- Orquestador: aparte · <slug> (~/.claude/lineas/aparte/<slug>/REGISTRO.md)`.
- El brief termina con: "Tu orquestador es el hilo `<tu id>` (está en la cabecera de
  `~/.claude/lineas/aparte/<slug>/REGISTRO.md`), no el del REGISTRO global. Cada vez que entregues,
  necesites una decisión del usuario o te bloquees, termina el turno mandándole a él un resumen
  autocontenido con `t3_thread_send`, mode `queue`: qué hiciste, rutas y commits, qué tiene que
  hacer o decidir el usuario y tu siguiente paso. Si necesitas algo de otra de sus líneas, apúntalo
  en «Peticiones» de ese registro. Al acabar, actualiza tu handoff, haz commit y push de tu rama y
  abre la PR enlazada a su issue. No hagas merge. Tras un `/handoff`, avísale con el enlace del hilo
  nuevo; si no puedes abrirlo, pídeselo."

## 4. Supervisar, integrar y cerrar

Como en `/orquestar`, pasos 4 a 6: cuando te avise una línea, compruebas su entrega, me la cuentas
y le pasas mis respuestas. Integras y cierras igual. Al cerrar la iniciativa: settle de tus hilos,
tus filas del REGISTRO global quitadas o como `libre` y tu carpeta `aparte/<slug>/` borrada (los
handoffs de las líneas se quedan en `<repo>/`).

## Si el principal te traspasa una iniciativa en marcha

Pasa cuando una iniciativa ya existía en el REGISTRO global y la quiero por libre. El principal
mueve sus filas a tu `REGISTRO.md`, cambia los dueños de sus recursos a `aparte · <slug>`, añade
la línea `Orquestador:` a los handoffs de sus líneas y deja de seguirla. Tú, al empezar, lees tu
`REGISTRO.md` y los handoffs, y avisas a las líneas que sigan abiertas de que ahora informan a tu
hilo.
