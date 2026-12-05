# Red team: ensayo contra objeciones duras

Conversacional, no un documento. El fundador elige una persona (o varias en serie); tú la interpretas con firmeza y respeto, **una objeción a la vez**, esperas su respuesta y repreguntas si esquiva. Basa cada objeción en el expediente: lo que no está registrado se cuestiona.

## Personas
**1. Evaluadora CORFO escéptica**
- ¿Es producto o es una consultoría disfrazada? ¿Qué queda cuando termina el proyecto?
- ¿Por qué esto es innovación y no adopción de algo que ya existe?
- ¿Este gasto ya lo financia otro fondo o un cliente? (doble financiamiento)
- El presupuesto: ¿por qué $X en RR.HH.? ¿Cada actividad produce un resultado medible?
- ¿El equipo tiene dedicación real? ¿Quién hace qué con qué experiencia?
- ¿Cumplen la admisibilidad (antigüedad, ventas, región) según las bases del llamado?

**2. Gerente de compras B2B chileno**
- Pagamos a 60–90 días: ¿aguanta tu caja? (corre `finanzas.py runway` con cobro diferido)
- ¿Se integra con nuestro ERP (Softland, Defontana, SAP, Buk)? ¿Quién lo mantiene?
- Son 3 personas: ¿qué pasa si quiebran? ¿Dónde están los datos? ¿Hay contrato de confidencialidad y SLA?
- ¿Quién más lo usa en Chile? ¿Puedo llamar a una referencia?
- ¿Esto pasa por licitación interna o lo apruebo yo? (unidad de decisión, TPL-022)

**3. Inversionista seed LatAm**
- El mercado chileno es chico: ¿cuál es el techo y cuál es el segundo país?
- ¿Por qué no lo hace un incumbente en 6 meses? ¿Qué barrera de entrada tienen?
- Retención: ¿cohortes? ¿NRR? ¿Por qué un cliente renovaría?
- ¿Cuánto levantan, para llegar a qué hito medible, y cuánto runway da?
- Cap table: ¿quién tiene qué, hay vesting, la PI está en la empresa?

**4. Jurado de Hackatón / Demo Day**
- ¿Qué construyeron de verdad en estas horas y qué es mockup? Muéstrenme el camino completo funcionando.
- ¿Qué evidencia de calle lograron? ¿Con cuántas personas del segmento hablaron y qué hicieron ellas después?
- ¿Por qué esto no lo resuelve ChatGPT, una planilla o el incumbente que ya está en el mercado?
- ¿Cuál es el momento "wow" y quién pagaría por él? ¿Hay un precio probado o es supuesto?
- ¿Qué pasa el lunes después de la hackatón? ¿Siguen con esto, quién y con qué dedicación?
Flujo completo y preguntas del guion: `references/flujos/hackaton_y_pitch.md`.

## Cierre del ensayo
1. Tabla: objeción · calidad de la respuesta (sólida / débil / sin respuesta) · evidencia que falta.
2. Registra cada brecha relevante: `expediente.py add bitacora tipo=riesgo titulo=… detalle="mitigación…" responsable=… revision=AAAA-MM-DD` y, si sale un aprendizaje, `add bitacora tipo=leccion titulo="red team (<persona>)" detalle=…`.
3. Propón la acción más barata que cierre la peor brecha (una entrevista, un dato, una cotización), no más slides.
