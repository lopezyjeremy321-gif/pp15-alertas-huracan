"""Lee UNA vez los feeds públicos del NHC (sin registro, solo lectura) y guarda la copia fechada en datos/nhc/ más el resumen en
datos/nhc/resumen.json. Sin argumentos usa la última copia guardada (no toca la red). Uso: python scripts/leer_nhc.py [--red]"""
from __future__ import annotations

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from alerta.nhc import FUENTES, resumen  # noqa: E402

CARPETA = ROOT / "datos" / "nhc"


def bajar(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (portfolio demo reader)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    if "--red" in sys.argv:
        hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        (CARPETA / f"{hoy}-CurrentStorms.json").write_bytes(bajar(FUENTES["current_storms"]))
        (CARPETA / f"{hoy}-index-at.xml").write_bytes(bajar(FUENTES["rss_atlantico"]))
    cs = sorted(CARPETA.glob("*-CurrentStorms.json"))[-1]
    rss = CARPETA / cs.name.replace("CurrentStorms.json", "index-at.xml")
    res = resumen(json.loads(cs.read_text(encoding="utf-8")), rss.read_text(encoding="utf-8"), cs.name[:10])
    res["archivos"] = [cs.name, rss.name]
    (CARPETA / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
