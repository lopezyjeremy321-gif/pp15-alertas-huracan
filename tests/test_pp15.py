"""Pruebas de PP15: contraste, lector CAP (solo ejercicio/prueba), lector NHC, redacción (marca DEMO, remisión a las
autoridades, sin instrucciones propias), aprobación obligatoria (0 envíos sin aprobación), tablero con roles, JS = Python con
node, palabras prohibidas y correos privados."""
import json
import random
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from alerta.aprobacion import ROLES_APROBADORES, Consola, EnvioBloqueado, PermisoDenegado, motivo_bloqueo
from alerta.cap import BoletinNoDemo, escenario, leer
from alerta.nhc import resumen, tormentas
from alerta.redaccion import IDIOMAS, REVISION_NATIVA, redactar, textos_para_js
from alerta.tablero import actualizar, con_espacio, estado

ROOT = Path(__file__).resolve().parent.parent
DATOS = ROOT / "datos"
LISTAS = json.loads((DATOS / "listas.json").read_text(encoding="utf-8"))
REFUGIOS = json.loads((DATOS / "refugios.json").read_text(encoding="utf-8"))["refugios"]
BOLETINES = escenario(DATOS / "escenario")


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


CLARO = {"texto": ["#f4f5f7", "#ffffff", "#e8eaee"], "#4a5260": ["#f4f5f7", "#ffffff", "#e8eaee"], "#1d4f91": ["#f4f5f7", "#ffffff", "#e8eaee"],
         "#a61b1b": ["#f4f5f7", "#ffffff"], "#1f6b3a": ["#f4f5f7", "#ffffff"], "#8a4b00": ["#f4f5f7", "#ffffff", "#e8eaee"]}
PARES = {f"claro {c} sobre {f}": ("#14181f" if c == "texto" else c, f) for c, fs in CLARO.items() for f in fs}
PARES.update({"héroe texto": ("#eef2f8", "#0b1526"), "héroe texto tarjeta": ("#eef2f8", "#12213a"), "héroe apagado": ("#bfcbdc", "#0b1526"),
              "héroe apagado tarjeta": ("#bfcbdc", "#12213a"), "héroe acento": ("#ff8a3d", "#0b1526"), "héroe acento tarjeta": ("#ff8a3d", "#12213a"),
              "héroe oscuro texto": ("#eef2f8", "#070d18"), "héroe oscuro apagado": ("#bfcbdc", "#070d18"), "héroe oscuro acento": ("#ff8a3d", "#070d18"),
              "cinta": ("#14181f", "#ffd23f"), "botón": ("#eef2f8", "#0b1526"), "botón caliente": ("#0b1526", "#ff8a3d"), "etiqueta del mapa": ("#eef2f8", "#2a3f63"),
              "oscuro botón": ("#0c1118", "#8fb8ff")})
for c in ("#e9eef5", "#b9c3d0", "#8fb8ff", "#ff9d9d", "#7fd99a", "#ffc46b"):
    for f in ("#0c1118", "#141b25", "#1c2531"):
        PARES[f"oscuro {c} sobre {f}"] = (c, f)
PROHIBIDAS = re.compile(r"\b(certificad[oa]s?|garantizad[oa]s?|certified|guaranteed)\b", re.I)
PRIVADOS = ("luisfeliz073", "lopezyjeremy321@gmail")
INSTRUCCIONES_PROPIAS = re.compile(r"\b(evac[uú]e|evacuate|qu[eé]dese|stay (home|inside)|vaya a|go to|refugie|abastezca|stock up|kite kay)\b", re.I)


class Contraste(unittest.TestCase):
    def test_pares(self):
        malos = {k: round(ratio(a, b), 2) for k, (a, b) in PARES.items() if ratio(a, b) < 4.5}
        self.assertFalse(malos, malos)


class Cap(unittest.TestCase):
    def test_escenario(self):
        self.assertEqual([b["nivel"] for b in BOLETINES], ["vigilancia_tt", "aviso_tt", "aviso_h", "cese"])
        self.assertTrue(all(b["status"] == "Exercise" for b in BOLETINES))
        self.assertEqual(BOLETINES[2]["provincias"], ["LA", "SM", "SD", "DN"])

    def test_rechaza_alerta_real(self):
        xml = (DATOS / "escenario" / "b1-vigilancia-tt.xml").read_text(encoding="utf-8").replace("<status>Exercise</status>", "<status>Actual</status>")
        with self.assertRaises(BoletinNoDemo):
            leer(xml)


class Nhc(unittest.TestCase):
    def test_copia_real(self):
        cs = json.loads((DATOS / "nhc" / "2026-12-02-CurrentStorms.json").read_text(encoding="utf-8"))
        r = resumen(cs, (DATOS / "nhc" / "2026-12-02-index-at.xml").read_text(encoding="utf-8"), "2026-12-02")
        self.assertEqual(r["activas_atlantico"], 0)
        self.assertIn("hurricane season", r["rss_titulo"])

    def test_estructura_ficticia(self):
        demo = {"activeStorms": [{"id": "al992027", "name": "Ejemplo (demo)", "classification": "HU", "intensity": "75", "latitudeNumeric": 18.2,
                                  "longitudeNumeric": -68.9, "lastUpdate": "2027-08-21T07:00:00.000Z", "publicAdvisory": {"url": "https://example.invalid"}}]}
        t = tormentas(demo)
        self.assertEqual((t[0]["nombre"], t[0]["lat"], t[0]["aviso_publico"]), ("Ejemplo (demo)", 18.2, "https://example.invalid"))


class Redaccion(unittest.TestCase):
    def test_reglas_de_cada_mensaje(self):
        for b in BOLETINES:
            for i in IDIOMAS:
                m = redactar(b, i, REFUGIOS, LISTAS["provincias"])
                self.assertIn("(DEMO)", m)
                for x in ("COE", "INDOMET", "NHC", "nhc.noaa.gov", b["id"]):
                    self.assertIn(x, m, (b["id"], i, x))
                self.assertIsNone(INSTRUCCIONES_PROPIAS.search(m), (b["id"], i, m))
                self.assertLess(len(m), 700)
        self.assertEqual(REVISION_NATIVA, {"ht": True, "es": False, "en": False})

    def test_refugio_lleno_no_se_anuncia(self):
        lleno = actualizar(REFUGIOS, "provincial:LA", "R2", {"ocupacion": 320})["refugios"]
        m = redactar(BOLETINES[2], "es", lleno, LISTAS["provincias"])
        self.assertNotIn("Bávaro Norte", m)
        self.assertIn("Los Almendros", m)


class Aprobacion(unittest.TestCase):
    def nueva(self):
        c = Consola(LISTAS["listas"])
        b = BOLETINES[2]
        return c, c.crear_borrador(b, "es", redactar(b, "es", REFUGIOS, LISTAS["provincias"]), "test")

    def test_sin_aprobacion_nunca_sale(self):
        rnd = random.Random(15)
        intentos = 0
        for _ in range(300):
            c, bid = self.nueva()
            camino = rnd.choice(["nada", "rol_malo", "editar_despues", "aprobar_otro"])
            if camino == "rol_malo":
                with self.assertRaises(PermisoDenegado):
                    c.aprobar(bid, "x", rnd.choice(["redactor", "visor", "", "GERENTE_CRISIS"]))
            elif camino == "editar_despues":
                c.aprobar(bid, "x", "gerente_crisis")
                c.editar(bid, c.borradores[bid]["texto"] + rnd.choice([" ", ".", " hola"]), "y")
            elif camino == "aprobar_otro":
                b = BOLETINES[0]
                otro = c.crear_borrador(b, "en", redactar(b, "en", REFUGIOS, LISTAS["provincias"]), "test")
                c.aprobar(otro, "x", "gerente_crisis")
            intentos += 1
            with self.assertRaises(EnvioBloqueado):
                c.enviar(bid, "x")
            self.assertEqual([e for e in c.entregas if e["borrador"] == bid], [])
            self.assertTrue(c.verificar_cadena())
        self.assertEqual(intentos, 300)

    def test_aprobado_sale_solo_a_numeros_de_prueba(self):
        c, bid = self.nueva()
        c.aprobar(bid, "Ana (demo)", "operador_autorizado")
        e = c.enviar(bid, "Ana (demo)")
        self.assertEqual(len(e), 7)
        self.assertTrue(all(x["estado"] == "simulado" and x["num"].startswith("+180955501") for x in e))
        ap = [x for x in c.registro if x["evento"] == "envio_simulado"][0]
        self.assertEqual((ap["aprobado_por"], ap["destinos"]), ("Ana (demo)", 7))

    def test_numero_real_detiene(self):
        listas = json.loads(json.dumps(LISTAS["listas"]))
        listas["SD"].append({"num": "+18095551234", "canal": "sms", "idioma": "es"})
        c = Consola(listas)
        b = BOLETINES[2]
        bid = c.crear_borrador(b, "es", "texto", "t")
        c.aprobar(bid, "x", "gerente_crisis")
        with self.assertRaises(EnvioBloqueado):
            c.enviar(bid, "x")
        self.assertEqual(c.entregas, [])

    def test_registro_manipulado(self):
        c, bid = self.nueva()
        c.aprobar(bid, "Ana", "gerente_crisis")
        c.registro[1]["quien"] = "otra persona"
        self.assertFalse(c.verificar_cadena())

    def test_boletin_real_no_redacta(self):
        c = Consola(LISTAS["listas"])
        with self.assertRaises(EnvioBloqueado):
            c.crear_borrador(dict(BOLETINES[0], status="Actual"), "es", "x", "t")


class Tablero(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(actualizar(REFUGIOS, "visor", "R1", {"ocupacion": 5})["error"], "sin_permiso")
        self.assertEqual(actualizar(REFUGIOS, "coordinador:R2", "R1", {"ocupacion": 5})["error"], "sin_permiso")
        self.assertTrue(actualizar(REFUGIOS, "coordinador:R1", "R1", {"ocupacion": 5})["ok"])
        self.assertTrue(actualizar(REFUGIOS, "provincial:LA", "R2", {"ocupacion": 5})["ok"])
        self.assertEqual(actualizar(REFUGIOS, "provincial:LA", "R3", {"ocupacion": 5})["error"], "sin_permiso")
        self.assertEqual(actualizar(REFUGIOS, "coordinador:R1", "R1", {"ocupacion": 181})["error"], "excede_capacidad")

    def test_estados(self):
        r = dict(REFUGIOS[0])
        self.assertEqual(estado(r), "disponible")
        self.assertEqual(estado(dict(r, ocupacion=153)), "casi_lleno")
        self.assertEqual(estado(dict(r, ocupacion=180)), "lleno")
        self.assertEqual(estado(REFUGIOS[3]), "cerrado")
        self.assertEqual([x["id"] for x in con_espacio(REFUGIOS, ["SM"])], ["R3"])


class JsIgualQuePython(unittest.TestCase):
    def test_node(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node no instalado")
        lleno = actualizar(REFUGIOS, "provincial:LA", "R2", {"ocupacion": 320})["refugios"]
        redac = [(b, i, rf) for b in BOLETINES for i in IDIOMAS for rf in (REFUGIOS, lleno)]
        texto = "hola"
        bloqueos = [None, {"rol": "redactor", "texto": texto}, {"rol": "gerente_crisis", "texto": "otro"}, {"rol": "operador_autorizado", "texto": texto}, {"rol": "", "texto": texto}]
        upd = [("visor", "R1", {"ocupacion": 1}), ("coordinador:R1", "R1", {"ocupacion": 10, "necesidades": ["medicinas", "agua"]}),
               ("coordinador:R1", "R1", {"ocupacion": -1}), ("coordinador:R1", "R1", {"ocupacion": "5"}), ("coordinador:R1", "R1", {"ocupacion": 2.5}),
               ("coordinador:R1", "R1", {"ocupacion": True}), ("provincial:SM", "R4", {"abierto": True, "ocupacion": 90}), ("provincial:SM", "R4", {"necesidades": ["wifi"]}),
               ("coordinador:R9", "R9", {}), ("coordinador:R5", "R5", {"ocupacion": 999}), ("provincial:DN", "R8", {"abierto": False})]
        js = (f"const P=require({json.dumps(str(ROOT / 'web' / 'alerta.js'))});const T={json.dumps(textos_para_js())};const PR={json.dumps(LISTAS['provincias'])};"
              f"const R={json.dumps([[b, i, rf] for b, i, rf in redac])};const B={json.dumps(bloqueos)};const U={json.dumps(upd)};const RF={json.dumps(REFUGIOS)};"
              f"const ROLES={json.dumps(list(ROLES_APROBADORES))};"
              "console.log(JSON.stringify({r:R.map(([b,i,rf])=>P.redactar(T,b,i,rf,PR)),b:B.map(a=>P.motivoBloqueo(a,'hola',ROLES)),"
              "u:U.map(([rol,id,c])=>{const x=P.actualizar(RF,rol,id,c);return [x.ok,x.error,x.refugios.map(P.estado),x.refugios]})}))")
        out = json.loads(subprocess.run([node], input=js, capture_output=True, text=True, check=True, encoding="utf-8").stdout)
        self.assertEqual(out["r"], [redactar(b, i, rf, LISTAS["provincias"]) for b, i, rf in redac])
        self.assertEqual(out["b"], [motivo_bloqueo(a, texto) for a in bloqueos])
        py = []
        for rol, rid, c in upd:
            x = actualizar(REFUGIOS, rol, rid, c)
            py.append([x["ok"], x["error"], [estado(r) for r in x["refugios"]], x["refugios"]])
        self.assertEqual(out["u"], py)


class Textos(unittest.TestCase):
    def archivos(self):
        for base in ("web", "scripts", "alerta", "docs", "datos"):
            for p in (ROOT / base).rglob("*"):
                if p.suffix in (".md", ".py", ".js", ".html", ".css", ".xml", ".json") and "nhc" not in p.parts:
                    yield p
        yield from (ROOT / x for x in ("README.md", "README.en.md", "AGENTS.md", "DECISIONES.md", "PENDIENTES.md") if (ROOT / x).exists())

    def test_sin_palabras_prohibidas(self):
        malos = [(p.name, m.group(0)) for p in self.archivos() for m in PROHIBIDAS.finditer(p.read_text(encoding="utf-8"))]
        self.assertFalse(malos, malos)

    def test_sin_correos_privados(self):
        for p in self.archivos():
            t = p.read_text(encoding="utf-8").lower()
            for x in PRIVADOS:
                self.assertNotIn(x, t, p.name)

    def test_refugios_marcados_demo(self):
        self.assertTrue(all(r["nombre"].endswith("(demo)") for r in REFUGIOS))


if __name__ == "__main__":
    unittest.main()
