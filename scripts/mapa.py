"""Extrae el contorno de la isla (República Dominicana y Haití) de world-atlas 2.0.2 (countries-10m.json, licencia ISC;
datos de Natural Earth, dominio público) y escribe datos/mapa.json con trazados SVG ya proyectados.
Uso: python scripts/mapa.py <ruta a countries-10m.json>
La proyección es equirectangular simple con corrección de coseno a 19° N; la misma función `proyectar` la usan los refugios."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Caja de la isla: lon -74.6 a -68.2, lat 17.4 a 20.1
LON0, LON1, LAT0, LAT1 = -74.6, -68.2, 17.4, 20.1
ANCHO = 640
K = math.cos(math.radians(19))
ALTO = round(ANCHO * (LAT1 - LAT0) / ((LON1 - LON0) * K))


def proyectar(lon: float, lat: float) -> tuple[float, float]:
    x = (lon - LON0) / (LON1 - LON0) * ANCHO
    y = (LAT1 - lat) / (LAT1 - LAT0) * ALTO
    return round(x, 1), round(y, 1)


def arcos(topo):
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    out = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        out.append(pts)
    return out


def anillo(indices, todos):
    pts = []
    for i in indices:
        a = todos[i] if i >= 0 else list(reversed(todos[~i]))
        pts.extend(a if not pts else a[1:])
    return pts


def trazado(geom, todos) -> str:
    polis = geom["arcs"] if geom["type"] == "MultiPolygon" else [geom["arcs"]]
    partes = []
    for poli in polis:
        for ring in poli:
            pts = [proyectar(lon, lat) for lon, lat in anillo(ring, todos)]
            if len(pts) < 4:
                continue
            xs = [p[0] for p in pts]
            if max(xs) - min(xs) < 2:      # islotes diminutos fuera de escala
                continue
            partes.append("M" + "L".join(f"{x:g},{y:g}" for x, y in pts) + "Z")
    return "".join(partes)


def main(src: str):
    topo = json.loads(Path(src).read_text(encoding="utf-8"))
    todos = arcos(topo)
    geoms = {g["id"]: g for g in topo["objects"]["countries"]["geometries"] if g.get("id") in ("214", "332")}
    datos = {"fuente": "world-atlas 2.0.2 (ISC) · Natural Earth 1:10m (dominio público)", "ancho": ANCHO, "alto": ALTO,
             "caja": [LON0, LON1, LAT0, LAT1], "rd": trazado(geoms["214"], todos), "haiti": trazado(geoms["332"], todos)}
    (ROOT / "datos" / "mapa.json").write_text(json.dumps(datos), encoding="utf-8")
    print("mapa.json", ANCHO, "x", ALTO, len(datos["rd"]), "caracteres")


if __name__ == "__main__":
    main(sys.argv[1])
