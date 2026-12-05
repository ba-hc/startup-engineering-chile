# Hackatón y pitch: de la idea a un pitch que se sostiene ante el jurado

Para hackatones (24–72 h), demo days y concursos de pitch. La meta es un pitch **vendible y defendible**: lo que se dice en el escenario tiene evidencia de calle, una demo que funciona y respuestas para el Q&A. Un pitch con datos inventados puede ganar un premio, pero no consigue el primer cliente. Si el equipo pide inflar cifras, niégate y ofrece la vía honesta: "aún no lo sabemos; lo probamos así…" puntúa mejor que una cifra que el jurado desarma en segundos.

**Modo:** si dan la carpeta del proyecto o piden armar el pitch completo, trabaja en Expediente: `expediente.py onboarding --modo hackaton --nivel sprint` fija un sprint de 48 h en vez de la misión de 7 días. Para una duda puntual ("¿cuántas slides para 3 minutos?"), responde en Express.

## 0. Plan horario
`python <skill>/scripts/pitch.py cronograma --horas 24|36|48|72 [--formato 3min]` reparte el tiempo en 5 bloques: encuadre y rúbrica → validación relámpago → demo Golden Path + Plan B → narrativa, deck y números → ensayo cronometrado + red team. Incluye el corte de alcance (feature freeze): después solo se arreglan errores.

## 1. Desarmar la rúbrica (primera hora)
- Transcribe los criterios y pesos **oficiales** de las bases (no los inventes). Anota formato (1, 3 o 5 min), si la demo es en vivo o en video y quién es el jurado (técnico, corporativo, inversionista, fondo público).
- Asigna tiempo del pitch en proporción al peso: si "Demo" vale 30%, la demo no puede durar 10 s. `pitch.py preparar --rubrica "Problema:25,Demo:30,Negocio:25,Equipo:20"` mide la alineación.
- Un problema en una frase, sin nombrar la solución, y **un** segmento.

## 2. Validación relámpago (anti-humo)
En una hackatón no hay semanas de campo, pero sí hay horas. Mínimo antes de escribir el deck:
1. **3–5 conversaciones Mom Test** (presenciales, por teléfono o WhatsApp con gente del segmento), con 3 preguntas: *¿cuándo fue la última vez que te pasó?*, *¿qué hiciste para resolverlo?*, *¿cuánto te costó (tiempo o plata)?*. Nada de "¿usarías una app que…?". Las hace el equipo: el agente prepara el guion (TPL-014) y analiza las notas; **nunca las inventa ni las simula**.
2. **Benchmark de 3 alternativas**: lo que usan hoy (Excel, WhatsApp, no hacer nada), un competidor directo o incumbente y una herramienta genérica de IA (¿por qué no basta con ChatGPT?). Registra con `expediente.py add competencia …`.
3. **Un dato oficial** que dimensione el problema (INE, SII, CMF, Mercado Público, Minsal), con URL y fecha.

Registra lo que salga (ENT-, EV-, COMP-). Lo que no alcance a validarse va al pitch como hipótesis, dicho como tal.

## 3. Demo: Golden Path + Plan B
- **Golden Path**: un solo camino de 3 pasos (entra el dato → una acción → sale el resultado que el cliente necesita, con el número que importa). Se construye eso y nada más; se ensaya 5 veces seguidas sin error.
- **Declara el tipo**: `prototipo`, `simulacion` o `produccion` (`--demo-tipo`). Un mockup que se presenta como producto es la objeción más dura del jurado.
- **Plan B**: video de 30–45 s del Golden Path descargado (no en streaming), 3 capturas en el deck y una frase puente ensayada. Sin datos personales reales en la demo.

## 4. Narrativa 1 / 3 / 5 minutos
| Formato | Slides | Estructura (segundos aprox.) |
|---|---|---|
| 1 min | 6 | problema 12 · solución 10 · demo 12 · evidencia 10 · negocio 8 · petición 8 |
| 3 min | 10 | gancho 8 · problema 22 · alternativas 18 · solución 18 · demo 35 · evidencia 22 · mercado 10 · negocio 20 · equipo 12 · petición 15 |
| 5 min | 12 | como 3 min + a quién le pasa y economía unitaria; demo 50 |

A ~140 palabras por minuto: 1 min ≈ 140 palabras, 3 min ≈ 420, 5 min ≈ 700. Cada cifra con su EV- o marcada como supuesto. Termina con una petición concreta (hackatón: qué pasa el lunes; fondo: qué financia y qué resultado logra; inversionista: monto, uso e hito; B2B: piloto pagado con criterio de éxito).

## 5. Generar y revisar con script
1. `python <skill>/scripts/pitch.py preparar --dir <carpeta> --formato 3min --audiencia hackaton --rubrica "…" --demo-tipo prototipo` escribe en `expediente/entregables/`:
   - `pitch_deck_3min.md` (Marp, notas de orador con segundos por slide);
   - `pitch_deck_3min.html` (offline: ←/→/Espacio, barra de progreso, **T** tema claro/oscuro, **S** modo presentador/ensayo con notas, tiempo objetivo y cronómetro que se pone amarillo y rojo, Ctrl+P para PDF de una slide por hoja);
   - `guion_pitch_3min.md` (guion hablado con meta de palabras, protocolo de demo, alineación con la rúbrica y top 10 preguntas difíciles, incluidas las alertas de `auditar.py`).
2. Completa o quita cada `[FALTA EVIDENCIA]`. La presentación no crea evidencia.
3. `python <skill>/scripts/pitch.py revisar <guion o deck> --formato 3min --dir <carpeta>`: tiempo hablado vs tope, densidad por slide (>55 palabras), clichés sin respaldo ("no tenemos competencia", "1% del mercado", "revolucionario", "potenciado con IA"…), placeholders abiertos, cifras contra `evidencias.csv` y cobertura de los 7 bloques esenciales, con puntaje 0–100. Repite hasta 0 PROBLEMA.

## 6. Checklist de escenario
- [ ] 3 ensayos cronometrados en modo presentador, terminando entre 90% y 100% del tiempo.
- [ ] Demo en modo avión, notificaciones apagadas, batería al 100% y adaptador de video probado en la sala.
- [ ] Video del Plan B descargado y abierto en otra pestaña; deck en PDF por si falla el HTML.
- [ ] Una persona presenta, otra opera la demo; quién responde cada tipo de pregunta, acordado.
- [ ] Ningún dato personal de entrevistados en pantalla.

## 7. Q&A y red team
- Ensaya las 10 preguntas del guion con la persona **Jurado de Hackatón / Demo Day** de `references/flujos/red_team.md` (`/destrozar`). Respuesta de una línea con evidencia, o "aún no lo sabemos; lo probaremos así…".
- Cada "sin respuesta" se registra como riesgo: `expediente.py add bitacora tipo=riesgo titulo=… responsable=… revision=AAAA-MM-DD`.

## Después del evento (el lunes)
Gane o no: registra lo aprendido (`add bitacora tipo=leccion`), decide con evidencia si seguir (Go / Hold / Recycle / Kill, `references/flujos/compuerta_antisesgo.md`) y fija una misión de 7 días (5 llamadas a clientes, un piloto con criterio de éxito). Si siguen, el expediente continúa en nivel `completo`. Plantilla de trabajo: TPL-112 (`assets/plantillas/negocio/TPL-112_hackaton_y_pitch_kit.md`).
