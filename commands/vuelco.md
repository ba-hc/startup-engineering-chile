---
description: Vuelco semanal en 5 minutos - lo que pasó esta semana entra al expediente (entrevistas, ventas, resultados) y sale la misión de la próxima
argument-hint: "[notas de la semana o archivo]"
---

Usa la skill **startup-engineering-chile** y lee `skills/startup-engineering-chile/references/flujos/retomar.md`.

Lo que trae: $ARGUMENTS (si está vacío, pide en una sola pregunta "¿qué pasó esta semana? hechos, números y conversaciones").

1. `python <skill>/scripts/expediente.py estado --dir <carpeta>` (Windows: `py -3`). Si responde `SIN_EXPEDIENTE`, dilo y ofrece el onboarding; no crees nada sin que acepte.
2. **Notas o transcripciones**: primero `python <skill>/scripts/ingestar.py anonimizar <archivo> --dir <carpeta>`; trabaja solo con la versión `_anon.md`.
3. **Vuelca los hechos** (no opiniones), uno por fila:
   - nuevos: `expediente.py add entrevistas|evidencias|experimentos|cuentas_y_pipeline|pilotos …` y `add bitacora tipo=riesgo|kpi|leccion …`;
   - cambios sobre filas existentes (resultado de un experimento, etapa de una cuenta): `expediente.py update <registro> <ID> campo=valor … --dir <carpeta>`;
   - lo que el fundador validó: `expediente.py confirmar <ID> … --dir <carpeta>` (lo propuesto por el agente queda `propuesta-agente` hasta entonces; nunca `--todos` sin que lo pida);
   - estado y misión: `expediente.py set-estado --dir <carpeta> --estado-mision cumplida --mision "…" --vence AAAA-MM-DD --criterio "…" [--numero "CAC=300000"] [--ruta "G1=Go"] --bitacora "vuelco semanal"`.
4. Compara cada resultado con el criterio fijado **antes** (`expediente.py ver experimentos`). Un resultado bajo el umbral es Hold o Recycle, no Go.
5. Corre `python <skill>/scripts/auditar.py --dir <carpeta>` y menciona solo las ALERTA.

Responde en formato 1-3-1 y en menos de 5 minutos de lectura: **1** qué cambió esta semana (gate y evidencia), **3** hechos o alertas que importan, **1** misión de 7 días con criterio de éxito. Nunca registres como hecho algo que el fundador no dijo.
