---
name: harden
description: Convierte una corrección del usuario en el arreglo duradero más barato para no tener que repetirla. Úsala con "harden", "que no vuelva a pasar", "otra vez…", "te lo he dicho ya", "siempre te digo…", o cuando el usuario corrige lo mismo por segunda vez.
---

Elige la primera opción que encaje y di cuál y por qué en una línea:

1. **Regla dura, sin excepciones** → un hook o una regla de permisos (`~/agent-setup/hooks/`,
   `~/agent-setup/settings/settings.json`) o el hook del repo. Una regla repetida en prosa con
   cada vez más énfasis va aquí.
2. **Un hecho del proyecto que el modelo no puede ver** (una tabla, una definición de métrica, un
   vocabulario: "tramos, no partos") → una línea en el `CLAUDE.md` del repo, o un Gotcha en la skill
   que estaba corriendo.
3. **Una preferencia general de trabajo** → una línea en `~/agent-setup/claude/CLAUDE.md`.
4. **El modelo ya lo hace por defecto** → nada; dilo.

Reglas:
- Edita un fichero que exista antes de crear otro. Lo de `~/.claude` que viene de `~/agent-setup`
  (enlaces) se edita en el repo, no en el destino.
- Enseña el diff y espera un OK antes de tocar settings o hooks.
- Un hook lleva su test en `~/agent-setup/tests/`: el JSON del caso que falló y el resultado.
- Cambios en `~/agent-setup`: commit con mensaje convencional (`fix(claude): …`) y push.
