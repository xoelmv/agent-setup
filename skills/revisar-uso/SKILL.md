---
name: revisar-uso
description: Revisa cómo he trabajado con agentes en los últimos días (transcripts locales de Claude Code) y lo compara con la línea base. Úsala con "/revisar-uso", "revisa cómo trabajo con agentes", "¿cómo voy con el setup?", o en la revisión quincenal.
argument-hint: "[días, por defecto 14]"
---

Línea base y objetivos: `~/.claude/uso-baseline.local.md` (privado). Si no existe, esta pasada la crea.

1. Métricas (minutos con mucho historial; nunca pegues transcripts en la conversación):

   ```bash
   OUT=<scratchpad>/uso; mkdir -p "$OUT"
   python3 -I ~/.claude/skills/revisar-uso/extract.py "$OUT" ${ARGUMENTS:-14} | sed -n '/KEY METRICS/,$p'
   ```

2. Tabla línea base → ahora, con ↑/↓, de: aprobaciones sueltas, "cómo va / avísame", contexto
   medio por turno, % de caché en sesiones >200k, sesiones de más de un día, compactaciones,
   subagentes y skills usadas (`handoff`, `retomar`, `linea` y las del repo). Divide por el
   número de prompts cuando el periodo no sea comparable.
3. Solo si una métrica no se movió: pasada cualitativa. Parte `prompts.txt` en ~3 trozos (bloques
   `### `, sin `<bash-…>` ni `<task-notification>`) y dáselos a subagentes `sonnet` en paralelo.
   Pide flujos repetidos, correcciones repetidas, toil de relevo y fallos de calidad, con citas
   cortas y el prefijo de sesión, ≤600 palabras.
4. Salida en el terminal: la tabla, las dos brechas más grandes y un cambio concreto para cada una
   (skill, hook, ajuste o hábito; aplica `harden`). Añade una línea fechada con los números nuevos
   al fichero de línea base.
