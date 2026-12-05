#!/usr/bin/env python3
# /// script
# requires-python = ">=3.8"
# dependencies = []
# ///
"""Suite de hackatón y pitch: deck, presentación HTML con modo ensayo, guion, revisión anti-humo y cronograma.

  pitch.py preparar   --dir RUTA [--formato 1min|3min|5min] [--audiencia hackaton|corfo|inversionista|b2b]
                      [--rubrica "Problema:25,Demo:30,Negocio:25,Equipo:20"] [--demo-tipo prototipo|simulacion|produccion]
                      [--salida CARPETA] [--wpm 140]
      Lee el expediente (00_estado.md, registros, modelo financiero y alertas de auditar.py) y escribe en
      expediente/entregables/ (o --salida):
        pitch_deck_<formato>.md    deck Marp con notas de orador y segundos por slide
        pitch_deck_<formato>.html  presentación offline: ←/→/Espacio, barra de progreso, T tema claro/oscuro,
                                   S modo presentador/ensayo (notas, tiempo objetivo, cronómetro con alertas), imprimible a PDF
        guion_pitch_<formato>.md   guion hablado con meta de palabras, protocolo de demo (Golden Path + Plan B),
                                   alineación con la rúbrica del jurado y top 10 preguntas difíciles
  pitch.py revisar    ARCHIVO [--formato 1min|3min|5min] [--wpm 140] [--dir RUTA] [--json]
      Tiempo hablado vs tope, densidad por slide, clichés sin respaldo (anti-humo), placeholders abiertos,
      cifras contra evidencias.csv (con --dir) y cobertura de bloques esenciales. Puntaje 0-100.
      Sale con código 1 si hay algún PROBLEMA.
  pitch.py cronograma [--horas 24|36|48|72] [--formato 3min] [--audiencia hackaton] [--json]
      Plan horario de la hackatón: encuadre y rúbrica → validación relámpago → demo → narrativa → ensayo y red team.

La presentación no crea evidencia: lo que no está en el expediente sale marcado [FALTA EVIDENCIA].
Flujo completo: references/flujos/hackaton_y_pitch.md. Solo biblioteca estándar (3.8+).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import estado as est  # noqa: E402
from core import exporters, registros, storage  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FALTA = exporters.FALTA
FORMATOS = {"1min": 60, "3min": 180, "5min": 300}
AUDIENCIAS = ("hackaton", "corfo", "inversionista", "b2b")
DEMO_TIPOS = ("prototipo", "simulacion", "produccion")
WPM = 140
MAX_PALABRAS_SLIDE = 55

# bloque -> título por defecto
TITULOS = {
    "portada": "{proyecto}", "problema": "El problema", "cliente": "A quién le pasa", "alternativas": "Cómo lo resuelven hoy",
    "solucion": "Nuestra solución", "demo": "Demo", "evidencia": "Evidencia y tracción", "mercado": "Mercado",
    "negocio": "Modelo de negocio y precio", "economia": "Economía unitaria", "equipo": "Equipo", "ask": "Qué pedimos",
}
# título distinto según audiencia
TITULOS_AUDIENCIA = {
    "hackaton": {"ask": "Qué pasa el lunes", "evidencia": "Lo que validamos en la calle"},
    "corfo": {"ask": "Qué financia el fondo y qué resultado logra", "solucion": "Solución e innovación"},
    "inversionista": {"ask": "La ronda: monto, uso e hito", "mercado": "Mercado (bottom-up)"},
    "b2b": {"ask": "Propuesta de piloto pagado", "negocio": "Precio y retorno para el cliente", "mercado": "Implementación y riesgo"},
}
# formato -> [(bloque, segundos)]; suman 60, 180 y 300 s
PLANES = {
    "1min": [("problema", 12), ("solucion", 10), ("demo", 12), ("evidencia", 10), ("negocio", 8), ("ask", 8)],
    "3min": [("portada", 8), ("problema", 22), ("alternativas", 18), ("solucion", 18), ("demo", 35), ("evidencia", 22),
             ("mercado", 10), ("negocio", 20), ("equipo", 12), ("ask", 15)],
    "5min": [("portada", 10), ("problema", 30), ("cliente", 20), ("alternativas", 25), ("solucion", 25), ("demo", 50),
             ("evidencia", 30), ("mercado", 20), ("negocio", 25), ("economia", 20), ("equipo", 20), ("ask", 25)],
}
RUBRICAS = {
    "hackaton": "Problema:20,Innovación y demo:30,Viabilidad y negocio:25,Equipo:15,Presentación:10",
    "corfo": "Problema y oportunidad:25,Innovación:20,Modelo de negocio:25,Equipo:20,Plan e impacto:10",
    "inversionista": "Mercado:20,Tracción:30,Equipo:25,Modelo y economía:25",
    "b2b": "Problema y costo:30,Retorno (ROI):30,Implementación y riesgo:25,Referencias:15",
}
# palabra clave del criterio -> bloques que lo cubren
CRITERIO_A_BLOQUES = [
    (r"problem|oportunidad|dolor|necesidad", ["problema", "cliente"]),
    (r"demo|innova|soluci|producto|t[eé]cnic|prototip|ejecuci", ["solucion", "demo"]),
    (r"tracci|valida|evidenc|referenc", ["evidencia"]),
    (r"mercado|escal", ["mercado", "cliente"]),
    (r"negocio|modelo|viabil|econom|precio|roi|retorno|monetiz", ["negocio", "economia"]),
    (r"competen|alternativ|diferenc", ["alternativas"]),
    (r"equipo|capacidad", ["equipo"]),
    (r"implementa|riesgo", ["mercado", "ask"]),
    (r"plan|impacto|ask|cierre|hito", ["ask"]),
    (r"presentaci|pitch|comunica|claridad|storytelling", ["portada", "ask"]),
]


# ---------------------------------------------------------------- utilidades
def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


def parse_rubrica(texto):
    """'Problema:25,Demo:30' -> [('Problema', 25.0), ('Demo', 30.0)]."""
    out = []
    for parte in (texto or "").split(","):
        if not parte.strip():
            continue
        if ":" not in parte:
            sys.exit(f"Rúbrica mal escrita: '{parte}'. Usa Criterio:peso separados por coma, p. ej. \"Problema:25,Demo:30\".")
        nombre, peso = parte.rsplit(":", 1)
        try:
            out.append((nombre.strip(), float(peso.strip().replace("%", "").replace(",", "."))))
        except ValueError:
            sys.exit(f"Peso no numérico en la rúbrica: '{parte}'.")
    if not out:
        sys.exit("La rúbrica está vacía.")
    return out


def palabras(texto):
    return re.findall(r"[0-9A-Za-zÁÉÍÓÚÜÑáéíóúüñ$%][0-9A-Za-zÁÉÍÓÚÜÑáéíóúüñ$%.,'’/-]*", texto or "")


def miles(v):
    """200000 -> '200.000' (deja el texto tal cual si no es un número)."""
    try:
        x = float(str(v).replace(",", "."))
    except ValueError:
        return str(v)
    return f"{x:,.0f}".replace(",", ".") if abs(x) >= 1000 else f"{x:g}".replace(".", ",")


def corto(s, n=110):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


# ---------------------------------------------------------------- datos del expediente
def leer_datos(base):
    """Todo lo que el pitch puede usar del expediente, más las alertas de auditar.py."""
    txt = storage.leer_estado(base)
    perfil = storage.seccion(txt, "Perfil")

    def campo(et):
        m = re.search(re.escape(et) + r"[^:\n]*:\*\*[ \t]*(.*)", perfil)
        v = m.group(1).strip() if m else ""
        return "" if not v or "[segmento]" in v else v
    d = {
        "proyecto": storage.nombre_proyecto(base) or "Proyecto",
        "frase": campo("Una frase"), "equipo": campo("Equipo y dedicación"), "objetivo": campo("Objetivo próximo y fecha límite"),
        "etapa": campo("Etapa declarada"), "trl": campo("Madurez"), "financiamiento": campo("Objetivo de financiamiento"),
        "gate": est.gate_actual_de(base) or "", "numeros": est.numeros_clave(txt) if txt else {},
    }
    for reg in ("evidencias", "entrevistas", "competencia", "experimentos", "pilotos", "cuentas_y_pipeline", "indicadores", "riesgos"):
        try:
            d[reg] = registros.filas(base, reg)
        except (Exception, SystemExit):
            d[reg] = []
    d["ev_ok"] = [e for e in d["evidencias"] if e.get("estado", "").lower() == "confirmado"]
    d["riesgos"] = [r for r in d["riesgos"] if r.get("estado", "").lower() not in ("cerrado", "mitigado")]
    d["supuestos"] = exporters.supuestos_modelo(base)
    d["alertas"] = []
    try:
        import auditar
        d["alertas"] = [(n, t, x, a) for n, t, x, a in auditar.auditar(base) if n in ("ALERTA", "aviso")]
    except (Exception, SystemExit):
        pass
    precio = ""
    for x in d["experimentos"]:
        if re.search(r"precio|pago|preventa|carta|orden", x.get("metrica", "") + " " + x.get("metodo", ""), re.I) and x.get("resultado"):
            precio = f"{x.get('metrica')}: {x.get('resultado')} (umbral {x.get('umbral') or '?'}; {x.get('experiment_id')})"
    d["precio_exp"] = precio
    return d


def ev_txt(e):
    return f"{corto(e.get('afirmacion'), 120)} (n={e.get('n') or '?'}; {e.get('evidence_id')})"


# ---------------------------------------------------------------- contenido por bloque
def bloque(clave, d, audiencia, demo_tipo):
    """(viñetas visibles, nota de orador) de un bloque, solo con lo que hay en el expediente."""
    F = FALTA
    ev, comp, ents = d["ev_ok"], d["competencia"], d["entrevistas"]
    pils, pipe, kpis, sup = d["pilotos"], d["cuentas_y_pipeline"], d["indicadores"], d["supuestos"]
    if clave == "portada":
        return ([d["frase"] or F + " una frase: quién sufre qué problema"],
                "Gancho en una frase: el dolor concreto de una persona real (sin nombrar la solución todavía).")
    if clave == "problema":
        v = [] if d.get("_portada") and d["frase"] else [d["frase"] or F + " problema en una frase"]
        v += [ev_txt(e) for e in ev[:2]] or [F + " evidencia del problema (entrevistas, datos)"]
        return v, "Cuenta la última vez que le pasó a alguien que entrevistaron: hecho, costo y frecuencia. Cada cifra con su EV-."
    if clave == "cliente":
        segs = sorted({e.get("segmento", "") for e in ents if e.get("segmento")})
        v = [f"Entrevistas registradas: {len(ents)}" if ents else F + " entrevistas registradas"]
        v.append(f"Segmentos: {', '.join(segs[:3])}" if segs else F + " segmento y comprador (quién firma)")
        return v, "Usuario, comprador y quién decide la compra. Si no son la misma persona, dilo."
    if clave == "alternativas":
        v = [f"{c.get('alternativa')} ({c.get('tipo') or '?'}): {corto(c.get('limitacion'), 70) or F}" for c in comp[:3]]
        return (v or [F + " 3 alternativas reales (incluido 'hacerlo a mano' y una herramienta genérica de IA)"],
                "Siempre hay alternativa: Excel, WhatsApp, un incumbente o ChatGPT. Muestra en qué fallan, con dato.")
    if clave == "solucion":
        return ([f"{F} propuesta de valor: qué cambia para el cliente, medido contra la alternativa",
                 f"Madurez: {d['trl']}" if d["trl"] else f"Estado del producto: {demo_tipo}"],
                "Una frase de valor y una sola diferencia comprobable. 'Usamos IA' no es una diferencia.")
    if clave == "demo":
        return ([f"Demo en vivo ({demo_tipo}): Golden Path de 3 pasos", "Plan B listo: video grabado y capturas"],
                f"Muestra solo el camino feliz ensayado. Declara que es {demo_tipo}. Si algo falla, pasa al Plan B sin disculparte.")
    if clave == "evidencia":
        v = [f"Entrevistas: {len(ents)} · Pilotos: {len(pils)} · Cuentas en pipeline: {len(pipe)}"]
        v += [ev_txt(e) for e in ev[2:4]] if len(ev) > 2 else []
        v += [f"{k.get('nombre')}: {k.get('baseline') or F} → meta {k.get('meta') or F}" for k in kpis[:1]]
        if not ev:
            v.append(F + " evidencia confirmada (compromiso, uso o pago)")
        return v, "Hechos, no opiniones: lo que la gente hizo (pagó, firmó, usó). 'Me interesa' no es tracción."
    if clave == "mercado":
        if audiencia == "b2b":
            return ([F + " plan de implementación: plazo, quién del cliente participa, integración", F + " riesgos y mitigación"],
                    "Al comprador le preocupa el riesgo de implementar, no el TAM.")
        return ([F + " mercado bottom-up: n.º de clientes alcanzables × precio (no '1% de un mercado gigante')"],
                "Cuenta clientes reales alcanzables en el primer canal; cita la fuente oficial (INE, SII, CMF).")
    if clave == "negocio":
        v = [d["precio_exp"] or F + " prueba de precio con compromiso real"]
        if sup.get("Precio mensual"):
            v.append(f"Precio del modelo: {miles(sup['Precio mensual'])} CLP/mes (supuesto)")
        elif d["numeros"].get("Precio mensual"):
            v.append(f"Precio mensual: {d['numeros']['Precio mensual']:,.0f} CLP (Números clave)".replace(",", "."))
        return v, "Quién paga, cuánto y cada cuánto. Si nadie ha pagado aún, dilo y muestra el experimento que lo va a probar."
    if clave == "economia":
        v = [f"{et}: {miles(sup[et])} (supuesto del modelo)" for et in ("CAC", "Churn mensual") if et in sup]
        return (v or [F + " unit economics (`finanzas.py unit`)"], "Margen, CAC y retención como supuestos marcados; el jurado premia la honestidad.")
    if clave == "equipo":
        return ([d["equipo"] or F + " equipo, roles y dedicación"], "Por qué este equipo puede ganar: experiencia en el problema, no títulos.")
    if clave == "ask":
        objetivo = d["objetivo"] or F + " próximo hito con fecha"
        extra = {"hackaton": "Lunes: 5 llamadas a clientes y 1 piloto con criterio de éxito",
                 "corfo": F + " monto, cofinanciamiento y resultado verificable al cierre",
                 "inversionista": F + " monto, uso de fondos y runway hasta el hito",
                 "b2b": F + " piloto pagado: alcance, precio, criterio de éxito y fecha de decisión"}[audiencia]
        return [objetivo, extra], "Cierra con una petición concreta y repite la frase del problema. Termina antes del tiempo."
    return [F], ""


MAX_VINETAS = {"1min": 1, "3min": 3, "5min": 4}


def slides(d, formato, audiencia, demo_tipo):
    out = []
    d = dict(d, _portada=any(c == "portada" for c, _ in PLANES[formato]))
    for clave, seg in PLANES[formato]:
        titulo = TITULOS_AUDIENCIA.get(audiencia, {}).get(clave) or TITULOS[clave]
        vin, nota = bloque(clave, d, audiencia, demo_tipo)
        if formato == "1min" and clave == "problema" and len(vin) > 1:
            vin = vin[1:]  # en 1 minuto el título dice el problema; la viñeta, la evidencia
        vin = vin[: MAX_VINETAS[formato]]
        out.append({"clave": clave, "titulo": titulo.format(proyecto=d["proyecto"]), "vinetas": vin, "nota": nota, "segundos": seg})
    return out


# ---------------------------------------------------------------- deck Marp
def deck_md(d, sl, formato, audiencia, demo_tipo):
    hoy = dt.date.today().isoformat()
    out = ["---", "marp: true", "paginate: true", "theme: default", f"title: {d['proyecto']} — pitch {formato}", "---", "",
           f"<!-- Generado por pitch.py el {hoy} desde el expediente · audiencia {audiencia} · demo {demo_tipo}. "
           f"Todo lo marcado {FALTA} se respalda o se quita antes de subir al escenario. -->", ""]
    for i, s in enumerate(sl):
        if i:
            out += ["---", ""]
        out.append(("# " if s["clave"] == "portada" else "## ") + s["titulo"])
        out.append("")
        out += [f"- {v}" for v in s["vinetas"]]
        out += ["", f"<!-- ⏱ {s['segundos']} s · {s['nota']} -->", ""]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- HTML autocontenido
HTML_TPL = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITULO__</title>
<style>
:root{--bg:#0f172a;--fg:#e2e8f0;--card:#1e293b;--acc:#38bdf8;--falta:#f87171;--muted:#94a3b8}
body.claro{--bg:#f8fafc;--fg:#0f172a;--card:#ffffff;--acc:#0369a1;--falta:#b91c1c;--muted:#475569}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
#barra{position:fixed;top:0;left:0;height:6px;background:var(--acc);width:0;transition:width .2s}
.slide{display:none;position:absolute;inset:0;padding:7vh 9vw;flex-direction:column;justify-content:center}
.slide.activa{display:flex}
.slide h1{font-size:6vh;margin:0 0 3vh;color:var(--acc)}.slide h2{font-size:5vh;margin:0 0 3vh;color:var(--acc)}
.slide ul{font-size:3.4vh;line-height:1.5;margin:0;padding-left:1.2em}.slide li{margin:.4em 0}
.falta{color:var(--falta);font-weight:700}
.pie{position:absolute;bottom:3vh;right:4vw;color:var(--muted);font-size:2vh}
#presentador{display:none;position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:3px solid var(--acc);padding:1.2em 2em;font-size:2.2vh;max-height:45vh;overflow:auto}
body.modo-s #presentador{display:block}body.modo-s .slide{bottom:45vh;padding-top:4vh}
.reloj{display:inline-block;font-variant-numeric:tabular-nums;font-size:3.6vh;font-weight:700;margin-right:1.4em;padding:.1em .5em;border-radius:.3em}
.ok{background:#166534;color:#fff}.amarillo{background:#facc15;color:#111}.rojo{background:#dc2626;color:#fff}
#ayuda{position:fixed;bottom:1vh;left:2vw;color:var(--muted);font-size:1.6vh}body.modo-s #ayuda{display:none}
@media print{
  @page{size:landscape;margin:0}
  #barra,#presentador,#ayuda{display:none!important}
  body{background:#fff;color:#000}
  .slide{display:flex!important;position:relative;inset:auto;height:100vh;page-break-after:always;break-after:page}
  .slide h1,.slide h2{color:#0369a1}
}
</style></head>
<body>
<div id="barra"></div>
<main id="deck"></main>
<section id="presentador" aria-live="polite">
  <div><span class="reloj ok" id="r-slide">0:00</span><span class="reloj ok" id="r-total">0:00</span>
  <strong id="p-meta"></strong></div>
  <p id="p-nota"></p><p id="p-sig" style="color:var(--muted)"></p>
</section>
<div id="ayuda">←/→ o Espacio: navegar · T: tema · S: modo presentador/ensayo · R: reiniciar cronómetro · Ctrl+P: PDF</div>
<script type="application/json" id="datos">__DATOS__</script>
<script>
(function(){
var D=JSON.parse(document.getElementById('datos').textContent);
var deck=document.getElementById('deck'),i=0,t0=Date.now(),ts=Date.now(),FALTA=D.falta;
function txt(el,s){var partes=String(s).split(FALTA);partes.forEach(function(p,k){if(k){var b=document.createElement('span');b.className='falta';b.textContent=FALTA;el.appendChild(b);}el.appendChild(document.createTextNode(p));});}
D.slides.forEach(function(s,k){var sec=document.createElement('section');sec.className='slide';
  var h=document.createElement(k===0&&s.clave==='portada'?'h1':'h2');txt(h,s.titulo);sec.appendChild(h);
  var ul=document.createElement('ul');s.vinetas.forEach(function(v){var li=document.createElement('li');txt(li,v);ul.appendChild(li);});sec.appendChild(ul);
  var pie=document.createElement('div');pie.className='pie';pie.textContent=(k+1)+' / '+D.slides.length+' · '+s.segundos+' s';sec.appendChild(pie);
  deck.appendChild(sec);});
var secs=deck.querySelectorAll('.slide');
function mmss(x){var n=Math.abs(Math.round(x));return (x<0?'-':'')+Math.floor(n/60)+':'+('0'+n%60).slice(-2);}
function ir(n){i=Math.max(0,Math.min(secs.length-1,n));secs.forEach(function(s,k){s.classList.toggle('activa',k===i);});
  document.getElementById('barra').style.width=((i+1)/secs.length*100)+'%';ts=Date.now();pintar();}
function pintar(){var s=D.slides[i],el=(Date.now()-ts)/1000,tot=(Date.now()-t0)/1000,rest=D.total-tot;
  var rs=document.getElementById('r-slide'),rt=document.getElementById('r-total');
  rs.textContent='slide '+mmss(el)+' / '+mmss(s.segundos);rt.textContent='total '+mmss(tot)+' / '+mmss(D.total);
  rs.className='reloj '+(el>s.segundos?'rojo':(s.segundos-el<5?'amarillo':'ok'));
  rt.className='reloj '+(rest<0?'rojo':(rest<30?'amarillo':'ok'));
  document.getElementById('p-meta').textContent='Slide '+(i+1)+'/'+D.slides.length+' · objetivo '+s.segundos+' s · ~'+Math.round(s.segundos*D.wpm/60)+' palabras';
  document.getElementById('p-nota').textContent=s.nota;
  var sig=D.slides[i+1];document.getElementById('p-sig').textContent=sig?'Siguiente: '+sig.titulo:'Última slide: cierra con la petición.';}
document.addEventListener('keydown',function(e){var k=e.key;
  if(k==='ArrowRight'||k===' '||k==='PageDown'){e.preventDefault();ir(i+1);}
  else if(k==='ArrowLeft'||k==='PageUp'){e.preventDefault();ir(i-1);}
  else if(k==='Home'){ir(0);}else if(k==='End'){ir(secs.length-1);}
  else if(k==='t'||k==='T'){document.body.classList.toggle('claro');}
  else if(k==='s'||k==='S'){document.body.classList.toggle('modo-s');t0=Date.now();ts=Date.now();pintar();}
  else if(k==='r'||k==='R'){t0=Date.now();ts=Date.now();pintar();}});
document.addEventListener('click',function(e){if(!e.target.closest('#presentador'))ir(i+1);});
setInterval(pintar,250);ir(0);
})();
</script>
</body></html>
"""


def json_para_script(obj):
    """JSON seguro dentro de <script type="application/json">: solo se escapa '</' (no html.escape)."""
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def deck_html(d, sl, formato, wpm):
    import html as _html
    datos = {"slides": sl, "total": FORMATOS[formato], "wpm": wpm, "falta": FALTA}
    return (HTML_TPL.replace("__TITULO__", _html.escape(f"{d['proyecto']} — pitch {formato}"))
            .replace("__DATOS__", json_para_script(datos)))


# ---------------------------------------------------------------- guion
def frase_hablada(clave, d, demo_tipo):
    F = FALTA
    ev = d["ev_ok"]
    if clave == "portada":
        return d["frase"] or f"{F} gancho: una persona concreta y su problema en una frase."
    if clave == "problema":
        base = d["frase"] or f"{F} el problema en una frase."
        dato = f" Lo vimos en terreno: {ev[0].get('afirmacion')} ({ev[0].get('evidence_id')})." if ev else f" {F} un hecho del pasado con su cifra."
        return base + dato
    if clave == "cliente":
        return f"Hablamos con {len(d['entrevistas'])} personas del segmento; quien sufre el problema es [rol] y quien paga es [rol]." \
            if d["entrevistas"] else f"{F} quién sufre el problema y quién paga."
    if clave == "alternativas":
        if d["competencia"]:
            c = d["competencia"][0]
            return f"Hoy lo resuelven con {c.get('alternativa')}, y eso falla porque {corto(c.get('limitacion'), 90) or F}."
        return f"{F} cómo lo resuelven hoy y por qué eso falla (incluye por qué no basta con ChatGPT)."
    if clave == "solucion":
        return f"Construimos un {demo_tipo} que cambia una cosa medible: {F} la diferencia contra la alternativa, con su número."
    if clave == "demo":
        return "Les muestro el camino completo en tres pasos: entra el dato, la herramienta lo procesa, sale el resultado que el cliente necesita."
    if clave == "evidencia":
        partes = [f"{len(d['entrevistas'])} entrevistas", f"{len(d['pilotos'])} piloto(s)", f"{len(d['cuentas_y_pipeline'])} cuenta(s) en conversación"]
        extra = f" El dato más fuerte: {ev[1].get('afirmacion')} ({ev[1].get('evidence_id')})." if len(ev) > 1 else ""
        return "Lo que ya validamos: " + ", ".join(partes) + "." + extra
    if clave == "mercado":
        return f"{F} cuántos clientes como el primero podemos alcanzar en el primer canal, contado de abajo hacia arriba."
    if clave == "negocio":
        return f"Cobramos así: {d['precio_exp']}." if d["precio_exp"] else f"Cobramos {F} precio y métrica de cobro; todavía falta la prueba de pago."
    if clave == "economia":
        return "Los números del modelo son supuestos y los marcamos así; el próximo experimento confirma el más débil."
    if clave == "equipo":
        return f"Somos {d['equipo']}." if d["equipo"] else f"{F} quiénes somos y por qué nosotros."
    if clave == "ask":
        return f"Nuestro próximo hito: {d['objetivo']}. Eso es lo que les pedimos que nos ayuden a lograr." if d["objetivo"] \
            else f"{F} la petición concreta y el hito con fecha."
    return F


def asignar_rubrica(rubrica, sl):
    """Por criterio: bloques que lo cubren, segundos asignados y desalineación peso vs tiempo."""
    total_peso = sum(p for _, p in rubrica) or 1
    total_seg = sum(s["segundos"] for s in sl) or 1
    presentes = {s["clave"]: s["segundos"] for s in sl}
    filas_ = []
    for nombre, peso in rubrica:
        bloques = []
        for pat, bs in CRITERIO_A_BLOQUES:
            if re.search(pat, sin_tildes(nombre)):
                bloques = [b for b in bs if b in presentes]
                break
        seg = sum(presentes[b] for b in bloques)
        p_peso, p_seg = 100 * peso / total_peso, 100 * seg / total_seg
        if not bloques:
            alerta = "ningún bloque lo cubre: agrega una frase explícita"
        elif p_seg + 10 < p_peso:
            alerta = f"poco tiempo ({p_seg:.0f}% del pitch para {p_peso:.0f}% del puntaje)"
        elif p_seg > p_peso + 20:
            alerta = f"mucho tiempo ({p_seg:.0f}% del pitch para {p_peso:.0f}% del puntaje)"
        else:
            alerta = "ok"
        filas_.append((nombre, p_peso, bloques, seg, alerta))
    return filas_


PREGUNTAS_BASE = {
    "hackaton": ["¿Qué construyeron de verdad en estas horas y qué es mockup?",
                 "¿Por qué esto no lo hace ChatGPT o una planilla?",
                 "¿Qué pasa el lunes? ¿Siguen con esto?",
                 "¿Con cuántas personas del segmento hablaron y qué hicieron después?",
                 "¿Quién paga y cuánto?"],
    "corfo": ["¿Es producto o consultoría disfrazada? ¿Qué queda al terminar el proyecto?",
              "¿Por qué es innovación y no adopción de algo que ya existe?",
              "¿Cumplen la admisibilidad del llamado vigente?",
              "¿Cada actividad del presupuesto produce un resultado medible?",
              "¿Qué dedicación real tiene el equipo?"],
    "inversionista": ["¿Cuál es el techo del mercado chileno y cuál es el segundo país?",
                      "¿Por qué no lo hace un incumbente en 6 meses?",
                      "¿Cómo es la retención? ¿Hay cohortes?",
                      "¿Cuánto levantan, para qué hito y cuánto runway da?",
                      "¿Quién tiene qué en el cap table? ¿Hay vesting y la PI está en la empresa?"],
    "b2b": ["¿Se integra con nuestro ERP? ¿Quién lo mantiene?",
            "Pagamos a 60-90 días: ¿aguanta su caja?",
            "¿Quién más lo usa en Chile? ¿Puedo llamar a una referencia?",
            "¿Dónde quedan los datos y qué pasa si ustedes quiebran?",
            "¿Esto pasa por licitación interna o lo aprueba una persona?"],
    "comunes": ["¿Por qué ahora y no hace 5 años?",
                "¿Cómo consiguen los primeros 10 clientes y cuánto les cuesta cada uno?",
                "¿Qué datos personales tratan y cómo cumplen la Ley 21.719?",
                "¿Qué métrica les diría en un mes que esto no funciona?",
                "¿Qué harían con el premio o el financiamiento, en concreto?"],
}


def preguntas_dificiles(d, audiencia):
    """Top 10: primero las que nacen de brechas del expediente y alertas de auditar.py, luego las típicas del jurado."""
    q = []
    if not d["ev_ok"]:
        q.append(("No hay evidencia confirmada en el expediente: ¿qué prueba tienen de que el problema existe?", "registrar EV- de entrevistas o datos"))
    if len(d["entrevistas"]) < 5:
        q.append((f"Solo hay {len(d['entrevistas'])} entrevista(s) registradas: ¿no es muy poco para concluir?", "3-5 entrevistas relámpago (Mom Test)"))
    if not d["competencia"]:
        q.append(("¿Cuáles son las alternativas y por qué no basta con ChatGPT o un incumbente?", "benchmark de 3 alternativas (COMP-)"))
    if not d["precio_exp"]:
        q.append(("¿Alguien ya pagó, firmó o se comprometió? ¿A qué precio?", "prueba de precio con compromiso (EXP-)"))
    if not d["pilotos"] and audiencia in ("b2b", "inversionista", "hackaton"):
        q.append(("¿Lo han probado con un cliente real, con línea base y criterio de éxito?", "piloto con criterio fijado antes (PIL-)"))
    if not d["equipo"]:
        q.append(("¿Quiénes son y cuánto tiempo le dedican de verdad?", "completar Equipo y dedicación en 00_estado.md"))
    for nivel, tema, texto, accion in d["alertas"][:3]:
        q.append((f"El jurado podría notar ({tema}): {corto(texto, 140)} ¿Cómo lo explican?", corto(accion, 100)))
    for r in d["riesgos"][:2]:
        q.append((f"¿Qué pasa si «{corto(r.get('riesgo') or r.get('titulo'), 90)}»?", corto(r.get("mitigacion") or r.get("detalle"), 90) or "mitigación"))
    for b in PREGUNTAS_BASE[audiencia] + PREGUNTAS_BASE["hackaton"] + PREGUNTAS_BASE["comunes"]:
        if len(q) >= 10:
            break
        if all(b != x[0] for x in q):
            q.append((b, "respuesta de 1 línea con EV- o 'aún no lo sabemos, lo probamos así…'"))
    return q[:10]


def guion_md(d, sl, formato, audiencia, demo_tipo, rubrica, wpm):
    total = FORMATOS[formato]
    out = [f"# Guion del pitch {formato} — {d['proyecto']}", "",
           f"<!-- Generado por pitch.py el {dt.date.today().isoformat()} · audiencia {audiencia} · demo {demo_tipo} · {wpm} palabras/min. "
           f"Revisa con: pitch.py revisar <este archivo> --formato {formato} --dir <carpeta>. "
           "pitch.py revisar cuenta solo el texto hablado (hasta la marca fin-hablado). -->", ""]
    for s in sl:
        meta = round(s["segundos"] * wpm / 60)
        out += [f"## {s['titulo']} · {s['segundos']} s · ~{meta} palabras", "", frase_hablada(s["clave"], d, demo_tipo), "",
                f"<!-- {s['nota']} -->", ""]
    out += ["<!-- fin-hablado -->", "", "## Protocolo de demo", "",
            f"**Tipo declarado:** {demo_tipo} (dilo en voz alta: el jurado castiga más un mockup que se hace pasar por producto).", "",
            "**Golden Path** (el único camino que se muestra, ensayado 5 veces sin errores):",
            "1. Dato de entrada realista y preparado de antemano (sin datos personales reales).",
            "2. Una acción del usuario que dispara el valor (un clic, una foto, un mensaje).",
            "3. El resultado que el cliente necesita, en pantalla, con el número que importa (tiempo, costo, error evitado).", "",
            "**Plan B de respaldo** (si falla internet, la API o el equipo):",
            "- Video de 30-45 s del Golden Path grabado la noche anterior, abierto en otra pestaña y descargado (sin streaming).",
            "- 3 capturas del flujo dentro del deck, por si falla el video.",
            "- Frase puente ensayada: «Les muestro la grabación de esta mañana del mismo flujo».",
            "- Modo avión, notificaciones apagadas, batería al 100% y adaptador de video probado en la sala.", ""]
    out += ["## Alineación con la rúbrica del jurado", "",
            "| Criterio | Peso | Bloques que lo cubren | Segundos | Evaluación |", "|---|---|---|---|---|"]
    for nombre, p, bloques, seg, alerta in asignar_rubrica(rubrica, sl):
        out.append(f"| {nombre} | {p:.0f}% | {', '.join(bloques) or '—'} | {seg} | {alerta} |")
    out += ["", "*Pesos de la rúbrica oficial del concurso si la publicaron; si no, la rúbrica por defecto de la audiencia (supuesto).*", "",
            "## Top 10 preguntas difíciles (Q&A)", "", "| # | Pregunta | Respuesta (1 línea, con EV- o «aún no lo sabemos») | Qué cerraría la brecha |",
            "|---|---|---|---|"]
    for k, (preg, cierre) in enumerate(preguntas_dificiles(d, audiencia), 1):
        out.append(f"| {k} | {preg} | | {cierre} |")
    out += ["", "## Ensayo", "",
            f"- Cronometra 3 pasadas completas con `pitch_deck_{formato}.html` en modo presentador (tecla S). Meta: terminar entre "
            f"{int(total * 0.9)} y {total} s.",
            "- Una persona del equipo hace de jurado con las 10 preguntas; registra cada «sin respuesta» como riesgo "
            "(`expediente.py add bitacora tipo=riesgo …`).",
            "- Corre `pitch.py revisar` sobre este guion y sobre el deck antes de subir.", ""]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- preparar
def cmd_preparar(a):
    hay = os.path.isdir(storage.exp_dir(a.dir))
    if not hay and not a.salida:
        storage.requiere_expediente(a.dir)
    if not hay:
        print("AVISO: no hay expediente; el pitch sale con todos los vacíos marcados " + FALTA + ".", file=sys.stderr)
    d = leer_datos(a.dir) if hay else {
        "proyecto": "Proyecto", "frase": "", "equipo": "", "objetivo": "", "etapa": "", "trl": "", "financiamiento": "", "gate": "",
        "numeros": {}, "evidencias": [], "ev_ok": [], "entrevistas": [], "competencia": [], "experimentos": [], "pilotos": [],
        "cuentas_y_pipeline": [], "indicadores": [], "riesgos": [], "supuestos": {}, "alertas": [], "precio_exp": ""}
    rubrica = parse_rubrica(a.rubrica or RUBRICAS[a.audiencia])
    sl = slides(d, a.formato, a.audiencia, a.demo_tipo)
    salida = os.path.abspath(a.salida) if a.salida else os.path.join(storage.exp_dir(a.dir), "entregables")
    textos = [(f"pitch_deck_{a.formato}.md", deck_md(d, sl, a.formato, a.audiencia, a.demo_tipo)),
              (f"pitch_deck_{a.formato}.html", deck_html(d, sl, a.formato, a.wpm)),
              (f"guion_pitch_{a.formato}.md", guion_md(d, sl, a.formato, a.audiencia, a.demo_tipo, rubrica, a.wpm))]
    # se generan los tres textos antes de escribir: si algo falla, no queda un juego a medias
    for nombre, texto in textos:
        storage.escribir_atomico(os.path.join(salida, nombre), texto)
    faltas = sum(t.count(FALTA) for n, t in textos if n.endswith(".md"))
    print(f"# Pitch {a.formato} para {a.audiencia} — {d['proyecto']}\n")
    for nombre, _ in textos:
        print(f"- {os.path.join(salida, nombre)}")
    print(f"\n{len(sl)} slides · {FORMATOS[a.formato]} s · demo {a.demo_tipo} · {faltas} vacío(s) marcados {FALTA}.")
    if d["alertas"]:
        print(f"{sum(1 for x in d['alertas'] if x[0] == 'ALERTA')} alerta(s) de auditar.py convertidas en preguntas del Q&A.")
    print("Siguiente: completa los vacíos con evidencia (o quítalos) y corre "
          f"`pitch.py revisar {os.path.join(salida, 'guion_pitch_' + a.formato + '.md')}" + (f" --dir {a.dir}`." if hay else "`."))


# ---------------------------------------------------------------- revisar
HUMO = [
    (r"no tenemos competencia|sin competencia|no hay competencia|no existe competencia", "PROBLEMA",
     "Siempre hay alternativa (Excel, WhatsApp, no hacer nada, un incumbente): nómbrala y muestra en qué falla.", False),
    (r"\b1 ?% del mercado|\buno por ciento del mercado", "PROBLEMA",
     "TAM top-down: cuenta clientes alcanzables de abajo hacia arriba.", False),
    (r"l[ií]der(es)? (del|en el) mercado", "PROBLEMA", "«Líder» sin ranking ni fuente no se sostiene ante un jurado.", True),
    (r"revolucionari", "AVISO", "Adjetivo sin prueba: reemplázalo por el cambio medido.", True),
    (r"disruptiv", "AVISO", "Adjetivo sin prueba: reemplázalo por el cambio medido.", True),
    (r"[uú]nic[oa]s? en el mundo", "AVISO", "¿Lo verificaste? Una búsqueda del jurado lo puede desmentir en segundos.", True),
    (r"potenciad[oa]s? (con|por) (la )?(ia|inteligencia artificial)", "AVISO",
     "«Con IA» no es una diferencia: di qué mejora y cuánto (precisión, tiempo) contra ChatGPT o la alternativa.", True),
]
PLACEHOLDERS = [r"\[FALTA EVIDENCIA\]", r"\[SIN RESPALDO\]", r"\[ \]", r"\bTBD\b", r"\bTODO\b"]
ESENCIALES = [
    ("problema", r"problema|dolor|pierde|tarda|cuesta|sufre"),
    ("alternativas/competencia", r"competencia|competidor|alternativa|hoy lo resuelven|hoy usan|incumbente|excel|planilla"),
    ("solución/demo", r"soluci[oó]n|demo|prototipo|producto|construimos|plataforma"),
    ("negocio/precio", r"precio|cobramos|cobra|modelo de negocio|suscripci|ingreso|paga|clp|uf\b"),
    ("evidencia/tracción", r"evidencia|entrevist|piloto|tracci|validamos|clientes|ventas|ev-\d+"),
    ("equipo", r"equipo|somos|fundador|cofundador"),
    ("cierre/ask", r"pedimos|buscamos|necesitamos|pr[oó]ximo hito|lunes|ronda|levantar|piloto pagado|financia"),
]
CIFRA = re.compile(r"\d[\d.,]*\s?(%|clientes|usuarios|personas|empresas|plantas|horas|h\b|d[ií]as|MRR|ARR|UF|CLP|USD|millones|mil\b|M\b)|\$\s?\d[\d.,]*|\b\d+ de \d+\b", re.I)


MARCA = re.compile(r"supuesto|hipot|estimaci|\[FALTA EVIDENCIA\]|\[SIN RESPALDO\]|\b(EXP|PIL|COMP|KPI|CTA)-\d+", re.I)


def cifras_de(texto):
    """Cifras comparables: proporciones 'X de Y' y números de 2+ dígitos (sin separadores de miles)."""
    out = {f"{a}de{b}" for a, b in re.findall(r"\b(\d+) de (\d+)\b", texto)}
    out |= {re.sub(r"[.,]", "", x) for x in re.findall(r"\d[\d.,]*\d", texto)}
    return out


def limpiar(texto):
    """(texto sin BOM, frontmatter, comentarios ni bloques de código, ¿es deck?, slides visibles)."""
    t = texto.lstrip("﻿").replace("\r\n", "\n")
    es_deck = False
    m = re.match(r"---\n((?:[ \t]*[\w-]+:.*\n)+)---\n", t)
    if m:
        es_deck = True  # frontmatter YAML (p. ej. marp: true) = deck
        t = t[m.end():]
    t = re.sub(r"```.*?```", "", t, flags=re.S)
    hablado = t.split("<!-- fin-hablado -->")[0]
    sin_com = re.sub(r"<!--.*?-->", "", hablado, flags=re.S)
    completo = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    partes = re.split(r"^---\s*$", sin_com, flags=re.M)
    if len(partes) > 1:
        es_deck = True
    return sin_com, completo, es_deck, [p for p in partes if p.strip()] if es_deck else []


def lineas_habladas(texto):
    """Líneas que se dicen: sin encabezados ni filas de tabla."""
    return [l for l in texto.splitlines() if l.strip() and not l.lstrip().startswith(("#", "|")) and not re.match(r"\s*-{3,}\s*$", l)]


def revisar(texto, formato, wpm=WPM, evidencias=None):
    hallazgos = []

    def h(nivel, tema, msg):
        hallazgos.append({"nivel": nivel, "tema": tema, "mensaje": msg})
    hablado, completo, es_deck, partes = limpiar(texto)
    lineas = lineas_habladas(hablado) if not es_deck else [l for l in hablado.splitlines() if l.strip() and not re.match(r"\s*-{3,}\s*$", l)]
    n_pal = sum(len(palabras(re.sub(r"[*_>`#]", " ", l))) for l in lineas)
    tope = FORMATOS[formato]
    seg = n_pal / wpm * 60 if wpm else 0
    if seg > tope * 1.10:
        h("PROBLEMA", "tiempo", f"{n_pal} palabras ≈ {seg:.0f} s a {wpm} palabras/min: excede el tope de {tope} s en más de 10%. "
          f"Recorta a ~{int(tope * wpm / 60)} palabras.")
    elif seg < tope * 0.70:
        h("AVISO", "tiempo", f"{n_pal} palabras ≈ {seg:.0f} s: usa menos del 70% de los {tope} s. Agrega evidencia o la demo, no relleno.")
    if es_deck:
        for k, p in enumerate(partes, 1):
            vis = sum(len(palabras(re.sub(r"[*_>`#]", " ", l))) for l in p.splitlines())
            if vis > MAX_PALABRAS_SLIDE:
                tit = next((l.strip("# ").strip() for l in p.splitlines() if l.startswith("#")), f"slide {k}")
                h("AVISO", "densidad", f"Slide {k} («{corto(tit, 40)}») tiene {vis} palabras visibles (máximo sugerido {MAX_PALABRAS_SLIDE}).")
    for i, l in enumerate(lineas, 1):
        bajo = l.lower()
        for pat, nivel, expl, admite in HUMO:
            if re.search(pat, bajo):
                if admite and re.search(r"EV-\d+", l):
                    continue
                if pat.startswith("potenciad") and re.search(r"\d", l):
                    continue
                h(nivel, "anti-humo", f"«{corto(l.strip(), 90)}»: {expl}")
    for pat in PLACEHOLDERS:
        n_h = len(re.findall(pat, hablado.replace("<!-- fin-hablado -->", "")))
        n_t = len(re.findall(pat, completo))
        etiqueta = pat.replace("\\b", "").replace("\\", "")
        if n_h:
            h("PROBLEMA", "placeholder", f"{n_h} placeholder(s) {etiqueta} en el texto que se presenta: complétalo con evidencia o quítalo.")
        elif n_t:
            h("AVISO", "placeholder", f"{n_t} placeholder(s) {etiqueta} en la parte de trabajo (demo, rúbrica o Q&A).")
    if evidencias is not None:
        ids = {e.get("evidence_id", "").strip(): e for e in evidencias}
        for l in lineas:
            if not CIFRA.search(l) or re.match(r"\s*#", l):
                continue
            citados = re.findall(r"EV-\d+", l)
            malos = [c for c in citados if c not in ids]
            if not citados and MARCA.search(l):
                continue
            if malos:
                h("PROBLEMA", "cifras", f"«{corto(l.strip(), 80)}» cita {', '.join(malos)}, que no existe en evidencias.csv.")
                continue
            if citados:
                continue
            nums = cifras_de(l)
            calza = [eid for eid, e in ids.items() if nums & cifras_de(" ".join([e.get("afirmacion", ""), e.get("resultado", "")]))]
            if calza:
                h("AVISO", "cifras", f"«{corto(l.strip(), 80)}»: la cifra aparece en {', '.join(sorted(calza)[:3])}; cítala en la línea.")
            else:
                h("AVISO", "cifras", f"«{corto(l.strip(), 80)}»: cifra sin EV- en evidencias.csv; respáldala o márcala como supuesto.")
    texto_bajo = sin_tildes(completo)
    cubiertos = [n for n, pat in ESENCIALES if re.search(sin_tildes(pat), texto_bajo)]
    for n, _ in ESENCIALES:
        if n not in cubiertos:
            h("AVISO", "cobertura", f"Falta el bloque esencial «{n}».")
    n_p = sum(1 for x in hallazgos if x["nivel"] == "PROBLEMA")
    n_a = sum(1 for x in hallazgos if x["nivel"] == "AVISO" and x["tema"] != "cobertura")
    puntaje = round(70 * len(cubiertos) / len(ESENCIALES)) + 30 - 10 * n_p - 3 * n_a
    puntaje = max(0, min(100, puntaje))
    return {"formato": formato, "wpm": wpm, "palabras": n_pal, "segundos_estimados": round(seg), "tope_segundos": tope,
            "es_deck": es_deck, "slides": len(partes) if es_deck else 0, "cobertura": cubiertos, "puntaje": puntaje,
            "problemas": n_p, "avisos": sum(1 for x in hallazgos if x["nivel"] == "AVISO"), "hallazgos": hallazgos}


def cmd_revisar(a):
    if not os.path.isfile(a.archivo):
        sys.exit(f"No encuentro {a.archivo}.")
    with open(a.archivo, encoding="utf-8-sig", errors="replace") as fh:
        texto = fh.read()
    formato = a.formato
    if not formato:
        m = re.search(r"(1min|3min|5min)", os.path.basename(a.archivo))
        formato = m.group(1) if m else "3min"
    evs = None
    if a.dir:
        storage.requiere_expediente(a.dir)
        evs = registros.filas(a.dir, "evidencias")
    r = revisar(texto, formato, a.wpm, evs)
    r["archivo"] = a.archivo
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"# Revisión del pitch — {os.path.basename(a.archivo)}\n")
        print(f"Formato {formato} · {r['palabras']} palabras ≈ {r['segundos_estimados']} s de {r['tope_segundos']} s ({a.wpm} palabras/min)"
              + (f" · deck de {r['slides']} slides" if r["es_deck"] else ""))
        print(f"Bloques esenciales cubiertos: {len(r['cobertura'])}/{len(ESENCIALES)} · **Puntaje: {r['puntaje']}/100**\n")
        orden = {"PROBLEMA": 0, "AVISO": 1}
        for x in sorted(r["hallazgos"], key=lambda x: orden[x["nivel"]]):
            print(f"- **{x['nivel']}** [{x['tema']}] {x['mensaje']}")
        if not r["hallazgos"]:
            print("Sin problemas detectados por las reglas automáticas. Igual ensáyalo con cronómetro y con alguien que haga de jurado.")
        print(f"\n{r['problemas']} problema(s), {r['avisos']} aviso(s).")
    sys.exit(1 if r["problemas"] else 0)


# ---------------------------------------------------------------- cronograma
FASES = [
    ("Encuadre y rúbrica", 0.08,
     ["Leer bases y rúbrica; anotar pesos y formato exigido (duración, demo en vivo o video)",
      "Problema en una frase sin nombrar la solución; elegir UN segmento",
      "Repartir roles: demo, calle/datos, narrativa; fijar el corte de alcance"],
     "Rúbrica transcrita y problema en una frase (`expediente.py onboarding --modo hackaton` o 00_estado.md)"),
    ("Validación relámpago", 0.22,
     ["3-5 entrevistas Mom Test (última vez que pasó, qué hicieron, cuánto les costó)",
      "Benchmark de 3 alternativas, incluida una herramienta genérica de IA",
      "Un dato oficial que dimensione el problema (INE, SII, CMF, Mercado Público)"],
     "Entrevistas y alternativas registradas (ENT-, COMP-, EV-)"),
    ("Demo Golden Path + Plan B", 0.35,
     ["Construir SOLO el camino feliz de 3 pasos que muestra el valor",
      "Datos de prueba realistas y sin datos personales",
      "Congelar funciones al 75% del tiempo; grabar el video de respaldo y capturas"],
     "Demo que corre 5 veces seguidas + video de Plan B"),
    ("Narrativa, deck y números", 0.17,
     ["`pitch.py preparar` con la rúbrica real y la audiencia",
      "Completar o quitar cada [FALTA EVIDENCIA]; precio y quién paga con `finanzas.py unit`",
      "Q&A: respuesta de 1 línea a las 10 preguntas difíciles"],
     "Deck, HTML y guion sin placeholders en lo que se presenta"),
    ("Ensayo cronometrado + Red Team", 0.18,
     ["3 ensayos completos en modo presentador (tecla S) dentro del tiempo",
      "`pitch.py revisar` sobre guion y deck hasta 0 PROBLEMA",
      "Red team con la persona «Jurado de Hackatón» (`/destrozar`); registrar riesgos"],
     "Pitch dentro del tiempo, Q&A ensayado y plan del lunes"),
]


def cronograma(horas, formato="3min", audiencia="hackaton"):
    bloques, t = [], 0.0
    for k, (fase, peso, tareas, entregable) in enumerate(FASES):
        dur = horas - t if k == len(FASES) - 1 else round(horas * peso * 2) / 2
        bloques.append({"fase": fase, "inicio_h": t, "fin_h": t + dur, "horas": dur, "tareas": tareas, "entregable": entregable})
        t += dur
    notas = [f"Formato del pitch: {formato} ({FORMATOS.get(formato, 180)} s), audiencia {audiencia}.",
             f"Corte de alcance (feature freeze) en H+{bloques[2]['inicio_h'] + bloques[2]['horas'] * 0.75:.1f}: después solo se arreglan errores.",
             "Duerme al menos 4-6 h si la hackatón dura 36 h o más: un equipo agotado presenta peor de lo que construyó."]
    if horas >= 48:
        notas.append("Con 48-72 h, agrega una segunda ronda de 2-3 entrevistas mostrando la demo (¿lo usarían el lunes? ¿quién paga?).")
    return {"horas": horas, "formato": formato, "audiencia": audiencia, "bloques": bloques, "notas": notas}


def hhmm(h):
    return f"H+{int(h):02d}:{int(round((h - int(h)) * 60)):02d}"


def cmd_cronograma(a):
    c = cronograma(a.horas, a.formato, a.audiencia)
    if a.json:
        print(json.dumps(c, ensure_ascii=False, indent=2))
        return
    print(f"# Cronograma de hackatón — {a.horas} h · pitch {a.formato} · {a.audiencia}\n")
    print("| Bloque | Desde | Hasta | Horas | Tareas | Entregable de salida |\n|---|---|---|---|---|---|")
    for b in c["bloques"]:
        print(f"| {b['fase']} | {hhmm(b['inicio_h'])} | {hhmm(b['fin_h'])} | {b['horas']:g} | {'; '.join(b['tareas'])} | {b['entregable']} |")
    print()
    for n in c["notas"]:
        print(f"- {n}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparar", help="deck Marp, presentación HTML y guion desde el expediente")
    p.add_argument("--dir", default=".")
    p.add_argument("--formato", choices=sorted(FORMATOS), default="3min")
    p.add_argument("--audiencia", choices=AUDIENCIAS, default="hackaton")
    p.add_argument("--rubrica", help='criterios y pesos del jurado, p. ej. "Problema:25,Demo:30,Negocio:25,Equipo:20"')
    p.add_argument("--demo-tipo", choices=DEMO_TIPOS, default="prototipo")
    p.add_argument("--salida", help="carpeta de salida (por defecto expediente/entregables/)")
    p.add_argument("--wpm", type=int, default=WPM, help="palabras por minuto habladas (por defecto 140)")
    p.set_defaults(f=cmd_preparar)
    p = sp.add_parser("revisar", help="tiempo, densidad, anti-humo, placeholders, cifras y cobertura de un pitch")
    p.add_argument("archivo")
    p.add_argument("--formato", choices=sorted(FORMATOS), help="por defecto se deduce del nombre o 3min")
    p.add_argument("--wpm", type=int, default=WPM)
    p.add_argument("--dir", help="carpeta del proyecto para cruzar cifras con evidencias.csv")
    p.add_argument("--json", action="store_true", help="salida JSON (sin texto adicional)")
    p.set_defaults(f=cmd_revisar)
    p = sp.add_parser("cronograma", help="plan horario de la hackatón")
    p.add_argument("--horas", type=int, choices=[24, 36, 48, 72], default=48)
    p.add_argument("--formato", choices=sorted(FORMATOS), default="3min")
    p.add_argument("--audiencia", choices=AUDIENCIAS, default="hackaton")
    p.add_argument("--json", action="store_true", help="salida JSON (sin texto adicional)")
    p.set_defaults(f=cmd_cronograma)
    a = ap.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
