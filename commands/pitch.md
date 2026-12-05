---
description: Pitch para hackatón, demo day o concurso - deck, presentación HTML con modo ensayo, guion cronometrado, revisión anti-humo y Q&A
argument-hint: "[1min|3min|5min] [hackaton|corfo|inversionista|b2b] [archivo del pitch para revisar | 'cronograma 48']"
---

Usa la skill **startup-engineering-chile** y lee `skills/startup-engineering-chile/references/flujos/hackaton_y_pitch.md`. Script: `skills/startup-engineering-chile/scripts/pitch.py`.

Pedido: $ARGUMENTS (si está vacío: formato 3min, audiencia hackaton, y pregunta solo lo que decide: rúbrica oficial y tipo de demo).

**Si trae un pitch para revisar** (archivo o texto pegado, guárdalo como `.md`):
1. `python <skill>/scripts/pitch.py revisar <archivo> --formato 3min [--dir <carpeta>]`: tiempo vs tope, densidad por slide, clichés sin respaldo, placeholders, cifras contra `evidencias.csv` y cobertura de los 7 bloques (puntaje 0-100).
2. Corrige primero los PROBLEMA; una cifra sin EV- se respalda, se marca como supuesto o se quita.

**Si hay que armarlo** (Expediente si dio la carpeta o pide el pitch completo):
1. Plan horario si está en una hackatón: `pitch.py cronograma --horas 24|36|48|72 --formato 3min`.
2. Validación relámpago antes del deck: 3-5 conversaciones Mom Test (las hace el equipo; nunca las inventes), 3 alternativas (incluida una IA genérica) y un dato oficial. Regístralas con `expediente.py add`.
3. `pitch.py preparar --dir <carpeta> --formato 3min --audiencia hackaton --rubrica "Problema:25,Demo:30,Negocio:25,Equipo:20" --demo-tipo prototipo` → deck Marp, HTML offline (tecla S: modo presentador con cronómetro) y guion con protocolo de demo (Golden Path + Plan B), alineación con la rúbrica y top 10 preguntas.
4. `pitch.py revisar` sobre el guion y el deck hasta 0 PROBLEMA; ofrece el red team con la persona "Jurado de Hackatón" (`/destrozar`).

Responde en formato 1-3-1: **1** lo que hoy haría perder el pitch, **3** arreglos o preguntas clave (≤3 preguntas), **1** próximo paso con hora o fecha. Las rutas de los archivos van en una línea cada una. No inventes evidencia ni la "redondees" para el escenario.
