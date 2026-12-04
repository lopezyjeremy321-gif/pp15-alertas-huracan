"""Genera site/: EN en / y /hurricane-alerts/, ES en /es/ y /es/alertas-huracan/. Cabecera «parte»: la lectura REAL del NHC
(datos/nhc/resumen.json), la compuerta de aprobación medida (verificacion/pipeline.json) y la isla con los refugios ficticios.
Debajo, la consola del operador y el tablero de refugios (PWA sin conexión). Uso: python scripts/build_site.py"""
from __future__ import annotations

import hashlib
import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from alerta.aprobacion import ROLES_APROBADORES  # noqa: E402
from alerta.cap import escenario  # noqa: E402
from alerta.redaccion import IDIOMAS, textos_para_js  # noqa: E402
from alerta.tablero import NECESIDADES, estado  # noqa: E402
from scripts.mapa import proyectar  # noqa: E402

SITE = ROOT / "site"
URL = "https://pp15-alertas-huracan.vercel.app"
REPO = "https://github.com/lopezyjeremy321-gif/pp15-alertas-huracan"
N20 = "https://n20-continuidad-huracanes.vercel.app"
MAIL = "jeremy@jeiperdservices.com"
CAL = "https://cal.com/viralclip-studio/15min"
E = html.escape
RUTAS = {"en": ("", "hurricane-alerts"), "es": ("es", "es/alertas-huracan")}
DOCS = [("CAPABILITY-STATEMENT.md", "Capability statement (1 page, EN)", "Nota de capacidades (1 página, EN)"),
        ("CAPACIDADES.md", "Capability statement (1 page, ES)", "Nota de capacidades (1 página, ES)")]
ROLES = ["gerente_crisis", "operador_autorizado", "redactor", "visor"]

T = {
    "en": {
        "title": "Hurricane alert bot with human approval + shelter board (DEMO)",
        "desc": "Demo, not operational: a test CAP bulletin becomes a plain-language message in Spanish, English and Haitian Creole, which only goes out (simulated) after an authorized person approves it. Plus an offline shelter board.",
        "cinta": "DEMO · NOT AN OPERATIONAL SYSTEM · It never sends real alerts. Official information: COE, INDOMET (formerly ONAMET) and the NHC.",
        "skip": "Skip to content", "tag": "Hurricane alert demo", "ol": "Español",
        "h1": "Hurricane alert bot with human approval: no alert goes out unsigned",
        "hero": "A drill bulletin in CAP format becomes a plain-language message in Spanish, English and Haitian Creole. The code refuses to send anything an authorized operator hasn't approved, and anything edited after approval. Sending is simulated, to test numbers only. Shelters are fictitious.",
        "cta": "Try the operator console", "cta2": "Shelter board",
        "nhc_h": "Real NHC read", "leido": "Read", "feeds": "Feeds", "activas": "Active Atlantic cyclones", "msg_nhc": "NHC message",
        "gate_h": "Approval gate (fictitious scenario)", "gate": "{b} of {b} send attempts without approval blocked · {s} sends without approval · {e} simulated sends to test numbers · audit chain intact: {c}",
        "si": "yes", "no": "no",
        "mapa_t": "Island of Hispaniola with the demo's fictitious shelters", "mapa_d": "Dominican Republic and Haiti outline (Natural Earth). Each dot is a fictitious shelter; its color shows whether it has space, is almost full, full or closed.",
        "consola_h": "Operator console: drill bulletin → approved message → simulated send",
        "consola_p": "Load a bulletin from the fictitious scenario. The drafts are written from the bulletin's structured fields and the shelter board, never from free text. Approve each language with your name and role, then send. Try sending first without approval, or edit a text after approving it: the code blocks it.",
        "p1": "Bulletin", "p2": "Drafts", "p3": "Operator and approval", "p4": "Simulated outbox and audit log",
        "boletin_l": "Drill bulletin (fictitious storm EJEMPLO)", "cargar": "Load bulletin and write drafts",
        "operador_l": "Your name (operator)", "rol_l": "Role",
        "aprobar": "Approve", "enviar": "Send (simulated)", "escuchar": "Listen", "enviar_todo": "Send all approved (simulated)",
        "nota_ht": "Haitian Creole: needs review by a native speaker before any real use.",
        "crono_l": "Bulletin loaded → first simulated send", "n_envios_l": "Simulated sends",
        "bandeja_h": "Outbox (simulated)", "registro_h": "Audit log (who, when, what)",
        "th_b": ["Number (test)", "Channel", "Province", "Language", "Status"], "th_r": ["Time", "Event", "Who", "Detail"],
        "tablero_h": "Shelter board", "tablero_p": "Coordinators update occupancy and needs for their shelter; a provincial coordinator for the whole province; a viewer only reads. Changes stay in this browser. Without a connection, the page still opens and changes queue up. Roles here are a demo selector, not a login.",
        "rol_t": "View as", "reiniciar": "Reset demo data",
        "como_h": "How it works", "como": [
            "Ingest: CAP 1.2 bulletins. The demo only accepts status Exercise or Test; a bulletin with status Actual is rejected by the code.",
            "Draft: deterministic templates per language from the alert level, provinces, bulletin ID and time, plus the shelters with space. No machine translation of free text, and no safety instructions of its own: every message points to COE, INDOMET and the NHC.",
            "Approve: only the crisis-manager and authorized-operator roles can approve. The approval stores who, when and the SHA-256 of the exact text.",
            "Send: refused without approval, with an unauthorized role, or if the text changed after approval. Only to the fictitious 809-555-01xx range. No WhatsApp, SMS or Telegram provider is connected.",
            "Board and offline: a service worker keeps the page available without a connection; updates are stored locally and queued.",
            "Accessibility: each message can be read aloud with the device's voices (Haitian Creole depends on the voices installed)."],
        "lim_h": "What it never does", "lim": ["Send real alerts or messages to anyone", "Speak for COE, INDOMET, the NHC or any authority, or use their logos",
                                               "Give safety instructions of its own that could contradict the authorities", "Process real bulletins into sendable messages",
                                               "Store real phone numbers or personal data"],
        "res_h": "Measured results", "res_p": "From verificacion/pipeline.json (scenario run in Python) and verificacion/resultados.json (browser check).",
        "r": {"bloq": "attempts without approval blocked", "sin": "sends without approval", "env": "simulated sends (test numbers)", "ms": "max ms, bulletin → simulated send (Python)",
              "edit": "send after editing an approved text", "bloqueado": "blocked"},
        "exp_h": "Status: an experiment", "exp": "This is wave 3 of Jeremy's plan, as an impact experiment. Before building a private version for resorts and free-trade zones (crisis-manager approvals, closing checklist, facility status), five interviews must confirm that someone has the problem. The validation plan is public:",
        "exp_l": "N20 · hurricane continuity validation",
        "fuentes_h": "Official channels (always check)", "fuentes": [("National Hurricane Center (NHC, NOAA)", "https://www.nhc.noaa.gov/"), ("INDOMET, Dominican meteorological institute (formerly ONAMET; Law 19-24)", "https://indomet.gob.do/"), ("COE, Dominican Emergency Operations Center", "https://coe.gob.do/")],
        "fuentes_n": "The COE address must be verified before any real use (see PENDIENTES.md).",
        "docs_h": "Documents", "foot": "Jeremy López · Jeiperd Solutions · Dominican Republic (UTC-4) · Demo only, not an operational system",
        "js": {"motivo": {"sin_aprobacion": "Blocked: not approved", "rol_no_autorizado": "Blocked: this role cannot approve", "texto_cambio": "Blocked: text changed after approval; approve again"},
               "aprobado": "Approved by {q} at {h}", "enviado": "Sent (simulated) to {n} test numbers", "falta_nombre": "Type your name to approve",
               "ev": {"borrador": "draft", "aprobacion": "approval", "rechazada": "approval refused", "bloqueado": "send blocked", "envio": "simulated send"},
               "redactor": "automatic drafter", "destinos": "recipients", "simulado": "simulated", "sin_audio": "This browser has no speech synthesis",
               "rol": {"gerente_crisis": "crisis manager", "operador_autorizado": "authorized operator", "redactor": "drafter", "visor": "viewer"},
               "en_linea": "Online", "sin_conexion": "Offline", "cola": "{n} changes queued", "estado": {"disponible": "Space available", "casi_lleno": "Almost full", "lleno": "Full", "cerrado": "Closed"},
               "ocupacion": "Occupancy", "necesidades": "Needs", "ninguna": "none", "editar": "Update (your shelter)", "abierto": "open", "guardar": "Save",
               "nec": {"agua": "water", "medicinas": "medicine", "alimentos": "food", "colchonetas": "sleeping mats", "electricidad": "power"},
               "err": {"sin_permiso": "your role cannot edit this shelter", "ocupacion_invalida": "occupancy must be a whole number, 0 or more", "excede_capacidad": "occupancy exceeds capacity", "necesidad_desconocida": "unknown need", "no_existe": "shelter not found"},
               "guardado": "saved in this browser", "en_cola": "saved offline and queued", "sincronizado": "Back online: {n} queued changes marked as synced (demo, there is no server)", "reiniciado": "Demo data reset"},
        "roles_t": {"visor": "Viewer (read only)", "coordinador": "Coordinator · {n}", "provincial": "Provincial coordinator · {n}"},
    },
    "es": {
        "title": "Bot de alertas de huracán con aprobación humana + tablero de refugios (DEMO)",
        "desc": "Demo, no operativo: un boletín CAP de ejercicio se convierte en un mensaje en lenguaje sencillo en español, inglés y criollo haitiano, que solo sale (simulado) cuando una persona autorizada lo aprueba. Con tablero de refugios que funciona sin conexión.",
        "cinta": "DEMO · NO ES UN SISTEMA OPERATIVO · Nunca envía alertas reales. Información oficial: COE, INDOMET (antes ONAMET) y NHC.",
        "skip": "Saltar al contenido", "tag": "Demo de alertas de huracán", "ol": "English",
        "h1": "Bot de alertas de huracán con aprobación humana: ninguna alerta sale sin firma",
        "hero": "Un boletín de simulacro en formato CAP se convierte en un mensaje en lenguaje sencillo en español, inglés y criollo haitiano. El código se niega a enviar lo que no aprobó un operador autorizado, y lo que se editó después de aprobarse. El envío es simulado y solo a números de prueba. Los refugios son ficticios.",
        "cta": "Pruebe la consola del operador", "cta2": "Tablero de refugios",
        "nhc_h": "Lectura real del NHC", "leido": "Leído", "feeds": "Feeds", "activas": "Ciclones activos en el Atlántico", "msg_nhc": "Mensaje del NHC",
        "gate_h": "Compuerta de aprobación (escenario ficticio)", "gate": "{b} de {b} intentos de envío sin aprobación bloqueados · {s} envíos sin aprobación · {e} envíos simulados a números de prueba · cadena del registro íntegra: {c}",
        "si": "sí", "no": "no",
        "mapa_t": "Isla de La Española con los refugios ficticios de la demo", "mapa_d": "Contorno de República Dominicana y Haití (Natural Earth). Cada punto es un refugio ficticio; el color indica si tiene espacio, está casi lleno, lleno o cerrado.",
        "consola_h": "Consola del operador: boletín de simulacro → mensaje aprobado → envío simulado",
        "consola_p": "Cargue un boletín del escenario ficticio. Los borradores se escriben con los campos estructurados del boletín y el tablero de refugios, nunca con texto libre. Apruebe cada idioma con su nombre y su rol, y envíe. Pruebe a enviar antes de aprobar, o a editar un texto ya aprobado: el código lo bloquea.",
        "p1": "Boletín", "p2": "Borradores", "p3": "Operador y aprobación", "p4": "Bandeja simulada y registro",
        "boletin_l": "Boletín de simulacro (tormenta ficticia EJEMPLO)", "cargar": "Cargar boletín y redactar",
        "operador_l": "Su nombre (operador)", "rol_l": "Rol",
        "aprobar": "Aprobar", "enviar": "Enviar (simulado)", "escuchar": "Escuchar", "enviar_todo": "Enviar todo lo aprobado (simulado)",
        "nota_ht": "Criollo haitiano: requiere revisión de un hablante nativo antes de cualquier uso real.",
        "crono_l": "Boletín cargado → primer envío simulado", "n_envios_l": "Envíos simulados",
        "bandeja_h": "Bandeja de salida (simulada)", "registro_h": "Registro (quién, cuándo, qué)",
        "th_b": ["Número (prueba)", "Canal", "Provincia", "Idioma", "Estado"], "th_r": ["Hora", "Evento", "Quién", "Detalle"],
        "tablero_h": "Tablero de refugios", "tablero_p": "Cada coordinador actualiza la ocupación y las necesidades de su refugio; un coordinador provincial, los de su provincia; un visor solo lee. Los cambios se quedan en este navegador. Sin conexión, la página sigue abriendo y los cambios quedan en cola. Los roles son un selector de demo, no un inicio de sesión.",
        "rol_t": "Ver como", "reiniciar": "Reiniciar datos de la demo",
        "como_h": "Cómo funciona", "como": [
            "Ingesta: boletines CAP 1.2. La demo solo acepta status Exercise o Test; un boletín con status Actual lo rechaza el código.",
            "Redacción: plantillas deterministas por idioma con el nivel, las provincias, el identificador y la hora del boletín, más los refugios con espacio. Sin traducción automática de texto libre y sin instrucciones de seguridad propias: cada mensaje remite al COE, al INDOMET y al NHC.",
            "Aprobación: solo aprueban los roles gerente de crisis y operador autorizado. Se guarda quién, cuándo y el SHA-256 del texto exacto.",
            "Envío: se niega sin aprobación, con un rol no autorizado o si el texto cambió después de aprobarse. Solo al rango ficticio 809-555-01xx. No hay ningún proveedor de WhatsApp, SMS ni Telegram conectado.",
            "Tablero y sin conexión: un service worker mantiene la página disponible sin red; los cambios se guardan en el navegador y quedan en cola.",
            "Accesibilidad: cada mensaje se puede escuchar con las voces del dispositivo (el criollo depende de las voces instaladas)."],
        "lim_h": "Lo que nunca hace", "lim": ["Enviar alertas o mensajes reales a nadie", "Hablar en nombre del COE, del INDOMET, del NHC ni de ninguna autoridad, ni usar sus logos",
                                              "Dar instrucciones de seguridad propias que puedan contradecir a las autoridades", "Convertir boletines reales en mensajes enviables",
                                              "Guardar números de teléfono reales ni datos personales"],
        "res_h": "Resultados medidos", "res_p": "De verificacion/pipeline.json (el escenario corrido en Python) y verificacion/resultados.json (comprobación en el navegador).",
        "r": {"bloq": "intentos sin aprobación bloqueados", "sin": "envíos sin aprobación", "env": "envíos simulados (números de prueba)", "ms": "ms máx., boletín → envío simulado (Python)",
              "edit": "envío tras editar un texto aprobado", "bloqueado": "bloqueado"},
        "exp_h": "Estado: experimento", "exp": "Es la oleada 3 del plan de Jeremy, como experimento de impacto. Antes de construir una versión privada para resorts y zonas francas (aprobación del gerente de crisis, lista de cierre, estado de instalaciones), cinco entrevistas deben confirmar que alguien tiene el problema. El plan de validación es público:",
        "exp_l": "N20 · validación de continuidad ante huracanes",
        "fuentes_h": "Canales oficiales (verifíquelos siempre)", "fuentes": [("Centro Nacional de Huracanes (NHC, NOAA)", "https://www.nhc.noaa.gov/"), ("INDOMET, Instituto Dominicano de Meteorología (antes ONAMET; Ley 19-24)", "https://indomet.gob.do/"), ("COE, Centro de Operaciones de Emergencias", "https://coe.gob.do/")],
        "fuentes_n": "La dirección del COE debe verificarse antes de cualquier uso real (ver PENDIENTES.md).",
        "docs_h": "Documentos", "foot": "Jeremy López · Jeiperd Solutions · República Dominicana (UTC-4) · Solo demo, no es un sistema operativo",
        "js": {"motivo": {"sin_aprobacion": "Bloqueado: sin aprobación", "rol_no_autorizado": "Bloqueado: este rol no puede aprobar", "texto_cambio": "Bloqueado: el texto cambió después de aprobarse; apruébelo de nuevo"},
               "aprobado": "Aprobado por {q} a las {h}", "enviado": "Enviado (simulado) a {n} números de prueba", "falta_nombre": "Escriba su nombre para aprobar",
               "ev": {"borrador": "borrador", "aprobacion": "aprobación", "rechazada": "aprobación rechazada", "bloqueado": "envío bloqueado", "envio": "envío simulado"},
               "redactor": "redactor automático", "destinos": "destinos", "simulado": "simulado", "sin_audio": "Este navegador no tiene síntesis de voz",
               "rol": {"gerente_crisis": "gerente de crisis", "operador_autorizado": "operador autorizado", "redactor": "redactor", "visor": "visor"},
               "en_linea": "En línea", "sin_conexion": "Sin conexión", "cola": "{n} cambios en cola", "estado": {"disponible": "Con espacio", "casi_lleno": "Casi lleno", "lleno": "Lleno", "cerrado": "Cerrado"},
               "ocupacion": "Ocupación", "necesidades": "Necesidades", "ninguna": "ninguna", "editar": "Actualizar (su refugio)", "abierto": "abierto", "guardar": "Guardar",
               "nec": {"agua": "agua", "medicinas": "medicinas", "alimentos": "alimentos", "colchonetas": "colchonetas", "electricidad": "electricidad"},
               "err": {"sin_permiso": "su rol no puede editar este refugio", "ocupacion_invalida": "la ocupación debe ser un número entero, 0 o más", "excede_capacidad": "la ocupación supera la capacidad", "necesidad_desconocida": "necesidad desconocida", "no_existe": "refugio inexistente"},
               "guardado": "guardado en este navegador", "en_cola": "guardado sin conexión y en cola", "sincronizado": "De nuevo en línea: {n} cambios en cola marcados como sincronizados (demo, no hay servidor)", "reiniciado": "Datos de la demo reiniciados"},
        "roles_t": {"visor": "Visor (solo lectura)", "coordinador": "Coordinador · {n}", "provincial": "Coordinador provincial · {n}"},
    },
}


def cargar_json(p: Path, defecto=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else defecto


def head(lang, t, path):
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t["title"])}</title><meta name="description" content="{E(t["desc"])}"><link rel="canonical" href="{URL}{path}">
<link rel="alternate" hreflang="en" href="{URL}/hurricane-alerts/"><link rel="alternate" hreflang="es" href="{URL}/es/alertas-huracan/">
<meta property="og:title" content="{E(t["title"])}"><meta property="og:description" content="{E(t["desc"])}"><meta property="og:image" content="{URL}/og.png">
<meta name="theme-color" content="#0b1526"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/fonts/SairaCondensed-700.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/site.css">"""


def isla(lang, t, refugios, mapa) -> str:
    puntos = ""
    for r in refugios:
        x, y = proyectar(r["lon"], r["lat"])
        puntos += f'<circle data-id="{r["id"]}" class="{estado(r)}" cx="{x}" cy="{y}" r="7"><title>{E(r["nombre"])}</title></circle>'
    etiquetas = "".join(f'<text x="{proyectar(*c)[0]}" y="{proyectar(*c)[1]}">{E(n)}</text>' for n, c in
                        (("Santo Domingo", (-70.35, 18.36)), ("Punta Cana", (-69.05, 18.33)), ("Samaná", (-69.45, 19.42)), ("Puerto Plata", (-71.05, 19.98))))
    leyenda = "".join(f'<li class="{k}">{E(T[lang]["js"]["estado"][k])}</li>' for k in ("disponible", "casi_lleno", "lleno", "cerrado"))
    return (f'<svg class="isla" viewBox="0 0 {mapa["ancho"]} {mapa["alto"]}" role="img" aria-labelledby="mapa-t mapa-d"><title id="mapa-t">{E(t["mapa_t"])}</title>'
            f'<desc id="mapa-d">{E(t["mapa_d"])}</desc><path class="ht" d="{mapa["haiti"]}"/><path class="rd" d="{mapa["rd"]}"/>{puntos}{etiquetas}</svg>'
            f'<ul class="leyenda">{leyenda}</ul>')


def page(lang: str, path: str, ctx: dict) -> str:
    t = T[lang]
    es = lang == "es"
    nhc, pipe, res = ctx["nhc"], ctx["pipeline"], ctx["resultados"]
    otro_path = "/hurricane-alerts/" if es else "/es/alertas-huracan/"
    gate = t["gate"].format(b=pipe["intentos_sin_aprobacion_bloqueados"], s=pipe["envios_sin_aprobacion"], e=pipe["envios_simulados_total"], c=t["si"] if pipe["cadena_hash_integra"] else t["no"])
    opciones_b = "".join(f'<option value="{b["id"]}">{E(b["id"])} · {E(ctx["textos"]["NIVEL"][lang][b["nivel"]])} · {E(b["hora"])}</option>' for b in ctx["boletines"])
    opciones_r = "".join(f'<option value="{r}">{E(t["js"]["rol"][r])}</option>' for r in ROLES)
    roles_t = [("visor", t["roles_t"]["visor"])] + [(f"coordinador:{r['id']}", t["roles_t"]["coordinador"].format(n=r["nombre"])) for r in ctx["refugios"]] + \
              [(f"provincial:{p}", t["roles_t"]["provincial"].format(n=v[lang])) for p, v in ctx["provincias"].items()]
    opciones_t = "".join(f'<option value="{v}">{E(n)}</option>' for v, n in roles_t)
    nombres_idioma = {"es": ("Español", "Spanish"), "en": ("English", "Inglés"), "ht": ("Kreyòl ayisyen", "Haitian Creole")}
    borradores = ""
    for i in IDIOMAS:
        nota = f'<p class="nota-ht">{E(t["nota_ht"])}</p>' if i == "ht" else ""
        etiqueta = nombres_idioma[i][0]
        borradores += (f'<div class="borrador"><h4 lang="{i}">{E(etiqueta)}</h4>{nota}<label class="sr" for="txt-{i}">{E(etiqueta)}</label>'
                       f'<textarea id="txt-{i}" data-idioma="{i}" lang="{i}"></textarea><p class="estado" id="est-{i}" aria-live="polite"></p>'
                       f'<div class="botones"><button type="button" class="cta aprobar" data-idioma="{i}">{t["aprobar"]} · {i.upper()}</button>'
                       f'<button type="button" class="cta sec enviar" data-idioma="{i}">{t["enviar"]} · {i.upper()}</button>'
                       f'<button type="button" class="cta sec escuchar" data-idioma="{i}">{t["escuchar"]} · {i.upper()}</button></div></div>')
    th = lambda xs: "".join(f'<th scope="col">{E(x)}</th>' for x in xs)
    datos = {"boletines": ctx["boletines"], "refugios": ctx["refugios"], "provincias": ctx["provincias"], "listas": ctx["listas"], "textos": ctx["textos"],
             "roles_aprobadores": list(ROLES_APROBADORES), "idiomas": list(IDIOMAS), "i18n": t["js"]}
    tormentas = nhc["activas_atlantico"]
    r = t["r"]
    cifras = [(pipe["intentos_sin_aprobacion_bloqueados"], r["bloq"]), (pipe["envios_sin_aprobacion"], r["sin"]), (pipe["envios_simulados_total"], r["env"]),
              (f'{pipe["max_ms_boletin_a_envio"]:g}'.replace(".", "," if es else "."), r["ms"]), (r["bloqueado"] if pipe["envio_tras_edicion_bloqueado"] else "—", r["edit"])]
    if res:
        extra = {"en": [("axe", "accessibility violations (EN/ES, light/dark)"), ("crono", "seconds, bulletin → approved → simulated send in the browser"), ("offline", "board opens and saves offline")],
                 "es": [("axe", "violaciones de accesibilidad (EN/ES, claro/oscuro)"), ("crono", "segundos, boletín → aprobado → envío simulado en el navegador"), ("offline", "el tablero abre y guarda sin conexión")]}[lang]
        val = {"axe": res.get("axe_violaciones_total"), "crono": res.get("navegador", {}).get("segundos_boletin_a_envio"),
               "offline": (t["si"] if res.get("criterios", {}).get("tablero_offline") else t["no"])}
        cifras += [(str(val[k]).replace(".", "," if es else "."), d) for k, d in extra]
    cif = "".join(f"<li><b>{E(str(v))}</b>{E(d)}</li>" for v, d in cifras)
    docs = "".join(f'<li><a href="/docs/{f}">{E(es_n if es else en_n)}</a></li>' for f, en_n, es_n in DOCS)
    fuentes = "".join(f'<li><a href="{u}">{E(n)}</a></li>' for n, u in t["fuentes"])
    return head(lang, t, path) + f"""<script type="application/json" id="datos">{json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")}</script></head>
<body><a class="skip" href="#main">{t["skip"]}</a>
<header class="hallmark"><p class="cinta">{E(t["cinta"])}</p><div class="bar"><span class="tag">{t["tag"]}</span><a href="{otro_path}" hreflang="{"en" if es else "es"}" lang="{"en" if es else "es"}">{t["ol"]}</a></div>
<div class="hero"><div><h1>{E(t["h1"])}</h1><p>{E(t["hero"])}</p><p class="acciones"><a class="cta" href="#consola">{t["cta"]}</a><a class="cta sec" href="#tablero">{t["cta2"]}</a></p>
{isla(lang, t, ctx["refugios"], ctx["mapa"])}</div>
<div class="parte"><h2>{t["nhc_h"]}</h2><dl><dt>{t["leido"]}</dt><dd class="mono">{E(nhc["leido"])} · {E(nhc["rss_publicado"])}</dd>
<dt>{t["feeds"]}</dt><dd class="mono"><a href="{nhc["fuentes"]["current_storms"]}">CurrentStorms.json</a> · <a href="{nhc["fuentes"]["rss_atlantico"]}">index-at.xml</a></dd>
<dt>{t["activas"]}</dt><dd><span class="grande">{tormentas}</span></dd><dt>{t["msg_nhc"]}</dt><dd lang="en">“{E(nhc["rss_titulo"])}”</dd></dl>
<h2>{t["gate_h"]}</h2><p>{E(gate)}</p></div></div></header>
<main id="main" class="wrap">
<section id="consola" aria-labelledby="h-consola"><h2 id="h-consola">{E(t["consola_h"])}</h2><p class="lead">{E(t["consola_p"])}</p><div class="consola">
<div class="paso"><h3><span>1</span>{t["p1"]}</h3><div class="fila"><label for="boletin">{t["boletin_l"]}<select id="boletin">{opciones_b}</select></label>
<button type="button" class="cta" id="cargar">{t["cargar"]}</button></div>
<div class="boletin" id="boletin-card" hidden><p><strong id="b-titular"></strong></p><p id="b-desc"></p><p class="k" id="b-meta"></p></div></div>
<div class="paso"><h3><span>2</span>{t["p3"]}</h3><div class="fila"><label for="operador">{t["operador_l"]}<input id="operador" autocomplete="name"></label>
<label for="rol">{t["rol_l"]}<select id="rol">{opciones_r}</select></label></div></div>
<div class="paso"><h3><span>3</span>{t["p2"]}</h3><div class="borradores" id="borradores" hidden>{borradores}</div>
<p class="botones"><button type="button" class="cta" id="enviar-todo">{t["enviar_todo"]}</button></p></div>
<div class="paso"><h3><span>4</span>{t["p4"]}</h3><p>{t["crono_l"]}: <span class="crono" id="crono">—</span> · {t["n_envios_l"]}: <span class="crono" id="n-envios">0</span></p>
<div class="salida"><div><h4>{t["bandeja_h"]}</h4><div class="tabla-scroll" tabindex="0" role="region" aria-label="{E(t["bandeja_h"])}"><table><thead><tr>{th(t["th_b"])}</tr></thead><tbody id="bandeja"></tbody></table></div></div>
<div><h4>{t["registro_h"]}</h4><div class="tabla-scroll" tabindex="0" role="region" aria-label="{E(t["registro_h"])}"><table><thead><tr>{th(t["th_r"])}</tr></thead><tbody id="registro"></tbody></table></div></div></div></div>
</div></section>
<section id="tablero" aria-labelledby="h-tablero"><h2 id="h-tablero">{t["tablero_h"]}</h2><p class="lead">{E(t["tablero_p"])}</p>
<div class="tablero-top"><label for="rol-tablero">{t["rol_t"]}<select id="rol-tablero">{opciones_t}</select></label><span id="red" class="red on" role="status"></span>
<button type="button" class="cta sec" id="reiniciar">{t["reiniciar"]}</button></div><p id="tablero-msg" aria-live="polite"></p><ul class="refugios" id="refugios"></ul></section>
<section aria-labelledby="h-como"><h2 id="h-como">{t["como_h"]}</h2><ol class="pasos">{"".join(f"<li>{E(x)}</li>" for x in t["como"])}</ol>
<h3>{t["lim_h"]}</h3><ul class="no">{"".join(f"<li>{E(x)}</li>" for x in t["lim"])}</ul></section>
<section aria-labelledby="h-res"><h2 id="h-res">{t["res_h"]}</h2><p class="lead">{E(t["res_p"])}</p><ul class="cifras">{cif}</ul></section>
<section aria-labelledby="h-exp"><h2 id="h-exp">{t["exp_h"]}</h2><p class="aviso">{E(t["exp"])} <a href="{N20}{"/es/continuidad-huracanes/" if es else "/hurricane-continuity/"}">{t["exp_l"]}</a></p></section>
<section aria-labelledby="h-f"><h2 id="h-f">{t["fuentes_h"]}</h2><ul>{fuentes}</ul><p class="k">{E(t["fuentes_n"])}</p><h3>{t["docs_h"]}</h3><ul>{docs}</ul></section>
<section aria-labelledby="h-c"><h2 id="h-c">{"Contacto" if es else "Contact"}</h2><p><a href="mailto:{MAIL}">{MAIL}</a> · <a href="{CAL}">{"Agenda 15 minutos" if es else "Book 15 minutes"}</a> · <a href="{REPO}">GitHub</a></p></section>
</main><footer class="wrap"><p>{E(t["foot"])}</p></footer><script src="/alerta.js"></script></body></html>"""


def main():
    ctx = {"nhc": cargar_json(ROOT / "datos" / "nhc" / "resumen.json"), "pipeline": cargar_json(ROOT / "verificacion" / "pipeline.json"),
           "resultados": cargar_json(ROOT / "verificacion" / "resultados.json"), "boletines": escenario(ROOT / "datos" / "escenario"),
           "refugios": cargar_json(ROOT / "datos" / "refugios.json")["refugios"], "mapa": cargar_json(ROOT / "datos" / "mapa.json"), "textos": textos_para_js()}
    listas = cargar_json(ROOT / "datos" / "listas.json")
    ctx["provincias"], ctx["listas"] = listas["provincias"], listas["listas"]
    assert set(NECESIDADES) == set(cargar_json(ROOT / "datos" / "refugios.json")["necesidades_posibles"])
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    for f in ("site.css", "alerta.js", "favicon.svg", "vercel.json", "og.png"):
        if (ROOT / "web" / f).exists():
            shutil.copy(ROOT / "web" / f, SITE / f)
    (SITE / "docs").mkdir()
    for f, *_ in DOCS:
        shutil.copy(ROOT / "docs" / f, SITE / "docs" / f)
    paginas = []
    for lang, rutas in RUTAS.items():
        for r in rutas:
            (SITE / r).mkdir(parents=True, exist_ok=True)
            (SITE / r / "index.html").write_text(page(lang, "/" + (r + "/" if r else ""), ctx), encoding="utf-8")
            paginas.append("/" + (r + "/" if r else ""))
    manifest = {"name": "PP15 · Alertas de huracán (DEMO)", "short_name": "PP15 DEMO", "start_url": "/es/alertas-huracan/", "display": "standalone",
                "background_color": "#0b1526", "theme_color": "#0b1526", "icons": [{"src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml"}]}
    (SITE / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    recursos = paginas + ["/site.css", "/alerta.js", "/favicon.svg", "/manifest.webmanifest"] + [f"/fonts/{p.name}" for p in sorted((SITE / "fonts").iterdir())]
    version = hashlib.sha256(b"".join((SITE / p.lstrip("/") / ("index.html" if p.endswith("/") else "")).read_bytes() if p.endswith("/") else (SITE / p.lstrip("/")).read_bytes() for p in recursos)).hexdigest()[:12]
    sw = (ROOT / "web" / "sw.js").read_text(encoding="utf-8").replace("__VERSION__", "pp15-" + version).replace("__PRECARGA__", json.dumps(recursos))
    (SITE / "sw.js").write_text(sw, encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{URL}{p}</loc></url>" for p in ("/hurricane-alerts/", "/es/alertas-huracan/")) + "</urlset>\n", encoding="utf-8")
    print("site/ listo:", sum(1 for _ in SITE.rglob("*") if _.is_file()), "archivos · sw", version)


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
