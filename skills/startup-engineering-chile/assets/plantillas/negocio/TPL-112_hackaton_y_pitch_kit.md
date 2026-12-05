# TPL-112 — Kit de hackatón y pitch

> **Para qué sirve:** Llevar una idea a un pitch de 1, 3 o 5 minutos en 24–72 horas sin humo: rúbrica desarmada, validación relámpago, demo con Plan B, guion cronometrado y Q&A ensayado.
> **Cuándo NO usarla:** Para una postulación a un fondo con formulario y presupuesto (usa TPL-108 y TPL-104) o si no hay tiempo para hablar con al menos 3 personas del segmento: sin eso, el pitch cuenta una hipótesis y hay que decirlo así.
> **Micro-ejemplo resuelto:** La rúbrica da 30% a "Demo" y el equipo le había dado 10 s; con `pitch.py preparar --rubrica "Problema:20,Demo:30,Negocio:25,Equipo:15,Presentación:10"` la demo pasa a 35 s de 180 y "no tenemos competencia" se cambia por "hoy lo hacen en Excel y tardan 2 días (EV-003)".

**Gate:** G0–G3 en 24–72 h (transversal) · **Alimenta:** `entrevistas.csv`, `evidencias.csv`, `competencia.csv`, `bitacora.csv` (tipo riesgo y leccion)

## Completar
**Evento:** [nombre, fecha, formato 1/3/5 min, demo en vivo o video] · **Audiencia:** [hackaton / corfo / inversionista / b2b] · **Demo:** [prototipo / simulacion / produccion]

### 1. Rúbrica oficial (transcrita de las bases, sin inventar pesos)
| Criterio | Peso | Bloque del pitch que lo cubre | Segundos | Evidencia (ID) |
|---|---|---|---|---|
| [ ] | | | | |

### 2. Validación relámpago
| Qué | Meta | Resultado | ID |
|---|---|---|---|
| Conversaciones Mom Test (última vez, qué hizo, cuánto le costó) | 3–5 | [ ] | ENT- |
| Alternativas: hoy / competidor o incumbente / IA genérica | 3 | [ ] | COMP- |
| Dato oficial que dimensiona el problema (fuente, fecha) | 1 | [ ] | EV- |

### 3. Demo
**Golden Path (3 pasos):** 1. [entra el dato] → 2. [una acción] → 3. [resultado con el número que importa]
**Plan B:** [video descargado de 30–45 s] · [3 capturas en el deck] · Frase puente: [ ]

### 4. Guion (`pitch.py preparar`, luego `pitch.py revisar` hasta 0 PROBLEMA)
| Seg. | Bloque | Frase (≤ 2 líneas) | Evidencia (ID o "supuesto") |
|---|---|---|---|
| | Problema | [ ] | |
| | Alternativas | | |
| | Solución y demo | | |
| | Evidencia de calle | | |
| | Negocio (quién paga, cuánto) | | |
| | Equipo | | |
| | Petición / qué pasa el lunes | | |

### 5. Q&A (top 10 del guion) y red team (persona "Jurado de Hackatón")
| Pregunta | Respuesta (1 línea) | Calidad [sólida / débil / sin respuesta] | Riesgo registrado (R-) |
|---|---|---|---|
| [ ] | | | |

## Ejemplo bueno (ficticio)
TurnoListo, hackatón de salud de 48 h, pitch de 3 min, demo = prototipo. Rúbrica: Problema 20, Innovación y demo 30, Viabilidad 25, Equipo 15, Presentación 10.
- Validación: 4 enfermeras jefas por teléfono; 3 de 4 arman turnos en Excel los domingos, ≈ 4 h cada vez (EV-001). Alternativas: Excel, un software de RR.HH. que no maneja reemplazos de última hora, y ChatGPT, que no conoce la dotación ni las reglas del servicio (COMP-001 a 003).
- Demo: carga la dotación de la semana → marca una licencia → propone 2 reemplazos que cumplen descanso mínimo, en 20 s. Plan B: video de 40 s y 3 capturas.
- Petición: "El lunes llamamos a 5 jefaturas más y pedimos un piloto de 4 semanas con 1 servicio; criterio: bajar de 4 h a 1 h por semana."
- `pitch.py revisar`: 410 palabras ≈ 176 s, 7/7 bloques, 0 PROBLEMA.

## Ejemplo malo y por qué falla
> "Somos una plataforma revolucionaria potenciada con IA para la salud. No tenemos competencia y si capturamos el 1% del mercado hospitalario seremos unicornio. La app ya está lista."
- Tres clichés que `pitch.py revisar` marca: "revolucionaria", "potenciada con IA" sin métrica y "no tenemos competencia".
- TAM top-down ("1% del mercado") en vez de clientes alcanzables.
- "La app ya está lista" cuando era un mockup: el jurado lo descubre en la demo.
- Cero conversaciones con el segmento; nadie preparó el Plan B ni el Q&A.

## Criterio de aceptación
- La rúbrica oficial está transcrita y el tiempo de cada bloque es proporcional a su peso.
- Hay al menos 3 conversaciones del segmento y 3 alternativas registradas, o el pitch dice explícitamente que es una hipótesis.
- La demo declara su tipo, corre 5 veces seguidas y tiene Plan B.
- `pitch.py revisar` sobre guion y deck: 0 PROBLEMA y dentro del tiempo.
- Las 10 preguntas del Q&A tienen respuesta de una línea; cada "sin respuesta" quedó como riesgo en `bitacora.csv`.

## Decisión
Criterio fijado antes: [ ] · Resultado: [ ] · Decisión: Go / Hold / Recycle / Kill · Próxima acción (el lunes), responsable y fecha: [ ]
