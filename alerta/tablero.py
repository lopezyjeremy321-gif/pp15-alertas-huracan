"""Tablero de refugios: estado de cada refugio y actualización con roles. Misma lógica en web/alerta.js (los tests comparan).
Roles: «visor» (solo lee), «coordinador:R3» (solo su refugio), «provincial:LA» (todos los de su provincia)."""
from __future__ import annotations

import copy

NECESIDADES = ("agua", "medicinas", "alimentos", "colchonetas", "electricidad")
CASI_LLENO = 0.85


def estado(r: dict) -> str:
    if not r["abierto"]:
        return "cerrado"
    if r["ocupacion"] >= r["capacidad"]:
        return "lleno"
    if r["ocupacion"] >= CASI_LLENO * r["capacidad"]:
        return "casi_lleno"
    return "disponible"


def con_espacio(refugios: list[dict], provincias: list[str]) -> list[dict]:
    return [r for r in refugios if r["provincia"] in provincias and estado(r) in ("disponible", "casi_lleno")]


def puede_editar(rol: str, r: dict) -> bool:
    tipo, _, ambito = (rol or "").partition(":")
    return (tipo == "coordinador" and ambito == r["id"]) or (tipo == "provincial" and ambito == r["provincia"])


def actualizar(refugios: list[dict], rol: str, rid: str, cambios: dict) -> dict:
    """Devuelve {"ok", "error", "refugios"}; no modifica la lista recibida."""
    nuevos = copy.deepcopy(refugios)
    r = next((x for x in nuevos if x["id"] == rid), None)
    if r is None:
        return {"ok": False, "error": "no_existe", "refugios": refugios}
    if not puede_editar(rol, r):
        return {"ok": False, "error": "sin_permiso", "refugios": refugios}
    if "ocupacion" in cambios:
        o = cambios["ocupacion"]
        if not isinstance(o, int) or isinstance(o, bool) or o < 0:
            return {"ok": False, "error": "ocupacion_invalida", "refugios": refugios}
        if o > r["capacidad"]:
            return {"ok": False, "error": "excede_capacidad", "refugios": refugios}
        r["ocupacion"] = o
    if "necesidades" in cambios:
        n = cambios["necesidades"]
        if any(x not in NECESIDADES for x in n):
            return {"ok": False, "error": "necesidad_desconocida", "refugios": refugios}
        r["necesidades"] = [x for x in NECESIDADES if x in n]
    if "abierto" in cambios:
        r["abierto"] = bool(cambios["abierto"])
    return {"ok": True, "error": None, "refugios": nuevos}
