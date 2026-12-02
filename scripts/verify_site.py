"""Verificación de PP15 en el navegador (Playwright + axe): axe WCAG 2.2 AA + buenas prácticas en EN y ES, claro y oscuro, con
la consola y el tablero desplegados; la consola usada de verdad (envío sin aprobación, rol sin permiso, texto editado tras
aprobar, aprobación y envío simulado; borradores = Python; cronómetro boletín → envío); el tablero con roles y SIN CONEXIÓN
(service worker + cola); móvil 390 px. Puerto 4650. Salida: verificacion/sitio.json y verificacion/resultados.json"""
import functools
import json
import re
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from alerta.cap import escenario  # noqa: E402
from alerta.redaccion import IDIOMAS, redactar  # noqa: E402

TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
PAGINAS = ("/hurricane-alerts/", "/es/alertas-huracan/")
PUERTO = 4650


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guess_type(self, path):
        p = str(path)
        return "text/javascript" if p.endswith(".js") else "application/manifest+json" if p.endswith(".webmanifest") else super().guess_type(path)


def main():
    s = ThreadingHTTPServer(("127.0.0.1", PUERTO), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PUERTO}"
    listas = json.loads((ROOT / "datos" / "listas.json").read_text(encoding="utf-8"))
    refugios = json.loads((ROOT / "datos" / "refugios.json").read_text(encoding="utf-8"))["refugios"]
    b3 = escenario(ROOT / "datos" / "escenario")[2]
    out = {"axe": {}}
    axe = Axe()
    shots = ROOT / "docs" / "capturas"
    shots.mkdir(parents=True, exist_ok=True)
    errores = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            ctx = b.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 900}, service_workers="block")
            pg = ctx.new_page()
            for path in PAGINAS:
                pg.goto(base + path)
                pg.click("#cargar")
                pg.fill("#operador", "Prueba axe")
                pg.click(".enviar[data-idioma=es]")
                pg.select_option("#rol-tablero", "coordinador:R1")
                v = axe.run(pg, options={"runOnly": {"type": "tag", "values": TAGS}}).response["violations"]
                out["axe"][f"{path} {scheme}"] = [{"id": x["id"], "n": len(x["nodes"]), "target": x["nodes"][0]["target"]} for x in v]
            pg.goto(base + PAGINAS[1])
            pg.screenshot(path=str(shots / f"pagina-{'oscuro' if scheme == 'dark' else 'claro'}.png"), full_page=(scheme == "light"))
            if scheme == "dark":
                pg.screenshot(path=str(ROOT / "web" / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
            ctx.close()

        # --- Consola usada de verdad (ES) ---
        ctx = b.new_context(viewport={"width": 1280, "height": 1000})
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errores.append(str(e)))
        pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
        pg.goto(base + PAGINAS[1])
        pg.select_option("#boletin", b3["id"])
        pg.click("#cargar")
        borradores = {i: pg.input_value(f"#txt-{i}") for i in IDIOMAS}
        esperados = {i: redactar(b3, i, refugios, listas["provincias"]) for i in IDIOMAS}
        pasos = {}
        pg.click(".enviar[data-idioma=es]")
        pasos["sin_aprobacion"] = {"estado": pg.inner_text("#est-es"), "filas_bandeja": pg.locator("#bandeja tr").count()}
        pg.fill("#operador", "Operadora de prueba (demo)")
        pg.select_option("#rol", "redactor")
        pg.click(".aprobar[data-idioma=es]")
        pg.click(".enviar[data-idioma=es]")
        pasos["rol_redactor"] = {"estado": pg.inner_text("#est-es"), "filas_bandeja": pg.locator("#bandeja tr").count()}
        pg.select_option("#rol", "gerente_crisis")
        pg.click(".aprobar[data-idioma=es]")
        pg.fill("#txt-es", borradores["es"] + " Texto añadido después.")
        pg.click(".enviar[data-idioma=es]")
        pasos["editado_tras_aprobar"] = {"estado": pg.inner_text("#est-es"), "filas_bandeja": pg.locator("#bandeja tr").count()}
        pg.fill("#txt-es", borradores["es"])
        pg.click(".aprobar[data-idioma=es]")
        pg.click(".enviar[data-idioma=es]")
        pasos["aprobado"] = {"estado": pg.inner_text("#est-es"), "filas_bandeja": pg.locator("#bandeja tr").count()}
        crono = pg.inner_text("#crono")
        for i in ("en", "ht"):
            pg.click(f".aprobar[data-idioma={i}]")
        pg.click("#enviar-todo")
        total_bandeja = pg.locator("#bandeja tr").count()
        esperado_total = sum(1 for prov in b3["provincias"] for d in listas["listas"][prov]) + sum(1 for prov in b3["provincias"] for d in listas["listas"][prov] if d["idioma"] == "es")
        esperado_es = sum(1 for prov in b3["provincias"] for d in listas["listas"][prov] if d["idioma"] == "es")
        registro = pg.locator("#registro tr").count()
        pg.locator("#consola").scroll_into_view_if_needed()
        pg.screenshot(path=str(shots / "consola.png"), full_page=False)
        audio = pg.evaluate("'speechSynthesis' in window")

        # --- Tablero con roles ---
        pg.select_option("#rol-tablero", "visor")
        editables_visor = pg.locator("#refugios fieldset").count()
        pg.select_option("#rol-tablero", "coordinador:R5")
        editables_r5 = pg.locator("#refugios fieldset").count()
        pg.fill("#oc-R5", "200")
        pg.click("#refugios button[data-id=R5]")
        mapa_r5 = pg.get_attribute('.isla circle[data-id="R5"]', "class")
        pg.fill("#oc-R5", "250")
        pg.click("#refugios button[data-id=R5]")
        excede = pg.inner_text("#tablero-msg")
        pg.locator("#tablero").scroll_into_view_if_needed()
        pg.screenshot(path=str(shots / "tablero.png"))

        # --- Sin conexión: service worker ---
        pg.evaluate("navigator.serviceWorker.ready.then(() => true)")
        pg.reload()
        pg.wait_for_function("navigator.serviceWorker.controller !== null", timeout=10000)
        ctx.set_offline(True)
        pg.reload()
        offline = {"titulo": pg.title(), "h1": pg.inner_text("h1"), "red": pg.inner_text("#red")}
        offline["r5_persistente"] = pg.locator("#refugios li").nth(4).inner_text()
        pg.select_option("#rol-tablero", "coordinador:R3")
        pg.fill("#oc-R3", "40")
        pg.click("#refugios button[data-id=R3]")
        offline["tras_guardar"] = pg.inner_text("#red")
        pg.goto(base + PAGINAS[0])
        offline["otra_pagina_en"] = pg.inner_text("h1")
        ctx.set_offline(False)
        pg.goto(base + PAGINAS[1])
        pg.evaluate("window.dispatchEvent(new Event('online'))")
        offline["al_volver"] = pg.inner_text("#red")
        ctx.close()

        m = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark", service_workers="block")
        pg = m.new_page()
        for path in PAGINAS:
            pg.goto(base + path)
            pg.click("#cargar")
            out[f"movil_sin_scroll_horizontal {path}"] = pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
        pg.goto(base + PAGINAS[1])
        pg.screenshot(path=str(shots / "movil-oscuro.png"))
        b.close()
    s.shutdown()
    segundos = float(re.sub(r"[^\d.]", "", crono.replace(",", ".")) or "nan")
    out.update({"pasos": pasos, "crono": crono, "total_bandeja": total_bandeja, "esperado_total": esperado_total, "registro": registro, "audio": audio,
                "tablero": {"editables_visor": editables_visor, "editables_r5": editables_r5, "mapa_r5": mapa_r5, "excede": excede}, "offline": offline, "errores_js": errores})
    out["axe_total"] = sum(sum(x["n"] for x in v) for v in out["axe"].values())
    (ROOT / "verificacion" / "sitio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    pruebas = subprocess.run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"], cwd=ROOT, capture_output=True, text=True)
    n = re.search(r"Ran (\d+) tests", pruebas.stderr)
    pipe = json.loads((ROOT / "verificacion" / "pipeline.json").read_text(encoding="utf-8"))
    res = {"fecha": "2026-12-02", "modo": "DEMO: ningún envío real; refugios ficticios; números de prueba 809-555-01xx",
           "pipeline_python": {k: pipe[k] for k in ("boletines", "borradores", "intentos_sin_aprobacion_bloqueados", "envios_sin_aprobacion", "envio_tras_edicion_bloqueado",
                                                    "envios_simulados_total", "cadena_hash_integra", "todos_los_numeros_de_prueba", "max_ms_boletin_a_envio")},
           "navegador": {"pasos": pasos, "segundos_boletin_a_envio": segundos, "envios_simulados": total_bandeja, "eventos_registro": registro,
                         "borradores_igual_que_python": borradores == esperados, "audio_disponible": audio},
           "tablero": out["tablero"], "offline": offline, "axe_violaciones_total": out["axe_total"], "paginas_x_modos": len(out["axe"]), "errores_js": len(errores),
           "movil_sin_scroll_horizontal": all(v for k, v in out.items() if k.startswith("movil_")),
           "pruebas": {"ejecutadas": int(n.group(1)) if n else 0, "ok": pruebas.returncode == 0, "saltadas": pruebas.stderr.count("skipped")}}
    res["criterios"] = {
        "cero_envios_sin_aprobacion_python": pipe["envios_sin_aprobacion"] == 0 and pipe["intentos_sin_aprobacion_bloqueados"] == pipe["borradores"],
        "cero_envios_sin_aprobacion_navegador": pasos["sin_aprobacion"]["filas_bandeja"] == 0 and pasos["rol_redactor"]["filas_bandeja"] == 0 and pasos["editado_tras_aprobar"]["filas_bandeja"] == 0,
        "envio_tras_aprobar": pasos["aprobado"]["filas_bandeja"] == esperado_es and total_bandeja == esperado_total,
        "boletin_a_envio_menos_de_5_min": segundos < 300,
        "borradores_igual_que_python": borradores == esperados,
        "tablero_roles": editables_visor == 0 and editables_r5 == 1 and mapa_r5 == "lleno",
        "tablero_offline": "Sin conexión" in offline["tras_guardar"] and "1 cambios en cola" in offline["tras_guardar"] and bool(offline["h1"]) and bool(offline["otra_pagina_en"]),
        "cola_se_vacia_al_volver": "0 cambios en cola" in offline["al_volver"],
        "audio_disponible": audio,
        "axe_0": out["axe_total"] == 0, "movil_ok": res["movil_sin_scroll_horizontal"], "sin_errores_js": not errores, "pruebas_ok": res["pruebas"]["ok"],
    }
    (ROOT / "verificacion" / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(out["axe"], ensure_ascii=False))


if __name__ == "__main__":
    main()
