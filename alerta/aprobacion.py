"""Consola de aprobación humana obligatoria. La regla está en el código, no en un prompt:
- `enviar` se niega (EnvioBloqueado) si el borrador no tiene aprobación, si la aprobó un rol sin permiso o si el texto cambió
  después de aprobarse (se compara el SHA-256 del texto aprobado);
- solo entrega a números del rango ficticio 809-555-0100…0199; cualquier otro número detiene el envío;
- no hay ningún proveedor real: la «entrega» es un registro con estado «simulado»;
- cada evento (borrador, edición, aprobación, bloqueo, envío) queda en un registro encadenado por hash (quién, cuándo, qué).
`motivo_bloqueo` es la función pura que repite web/alerta.js (los tests comparan ambas)."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone

from .cap import ESTADOS_DEMO

ROLES_APROBADORES = ("gerente_crisis", "operador_autorizado")
NUMERO_PRUEBA = re.compile(r"^\+180955501\d\d$")


class EnvioBloqueado(RuntimeError):
    pass


class PermisoDenegado(PermissionError):
    pass


def sha(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def motivo_bloqueo(aprobacion: dict | None, texto: str) -> str | None:
    """None si se puede enviar; si no, el motivo. `aprobacion` = {"rol", "texto"} o None."""
    if not aprobacion:
        return "sin_aprobacion"
    if aprobacion.get("rol") not in ROLES_APROBADORES:
        return "rol_no_autorizado"
    if aprobacion.get("texto") != texto:
        return "texto_cambio"
    return None


def ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class Consola:
    def __init__(self, listas: dict, reloj=ahora):
        self.listas = listas
        self.reloj = reloj
        self.borradores: dict[str, dict] = {}
        self.aprobaciones: dict[str, dict] = {}
        self.registro: list[dict] = []
        self.entregas: list[dict] = []

    def _log(self, evento: str, bid: str, **detalle):
        prev = self.registro[-1]["hash"] if self.registro else "0" * 64
        e = {"n": len(self.registro) + 1, "cuando": self.reloj(), "evento": evento, "borrador": bid, **detalle, "hash_prev": prev}
        e["hash"] = sha(json.dumps(e, sort_keys=True, ensure_ascii=False))
        self.registro.append(e)

    def verificar_cadena(self) -> bool:
        prev = "0" * 64
        for e in self.registro:
            sin = {k: v for k, v in e.items() if k != "hash"}
            if e["hash_prev"] != prev or sha(json.dumps(sin, sort_keys=True, ensure_ascii=False)) != e["hash"]:
                return False
            prev = e["hash"]
        return True

    def crear_borrador(self, boletin: dict, idioma: str, texto: str, autor: str) -> str:
        if boletin.get("status") not in ESTADOS_DEMO:
            raise EnvioBloqueado("la demo solo redacta a partir de boletines de ejercicio o prueba")
        bid = f"{boletin['id']}-{idioma}"
        self.borradores[bid] = {"id": bid, "boletin": boletin["id"], "provincias": list(boletin["provincias"]), "idioma": idioma, "texto": texto}
        self._log("borrador", bid, quien=autor, sha=sha(texto))
        return bid

    def editar(self, bid: str, texto: str, autor: str):
        self.borradores[bid]["texto"] = texto
        self._log("edicion", bid, quien=autor, sha=sha(texto))

    def aprobar(self, bid: str, operador: str, rol: str):
        if rol not in ROLES_APROBADORES:
            self._log("aprobacion_rechazada", bid, quien=operador, rol=rol)
            raise PermisoDenegado(f"el rol {rol} no puede aprobar")
        texto = self.borradores[bid]["texto"]
        self.aprobaciones[bid] = {"rol": rol, "texto": texto, "quien": operador, "cuando": self.reloj()}
        self._log("aprobacion", bid, quien=operador, rol=rol, sha=sha(texto))

    def enviar(self, bid: str, quien: str) -> list[dict]:
        b = self.borradores.get(bid)
        if b is None:
            raise EnvioBloqueado("borrador inexistente")
        motivo = motivo_bloqueo(self.aprobaciones.get(bid), b["texto"])
        if motivo:
            self._log("envio_bloqueado", bid, quien=quien, motivo=motivo)
            raise EnvioBloqueado(motivo)
        destinos = [d | {"provincia": p} for p in b["provincias"] for d in self.listas.get(p, []) if d["idioma"] == b["idioma"]]
        malos = [d["num"] for d in destinos if not NUMERO_PRUEBA.match(d["num"])]
        if malos:
            self._log("envio_bloqueado", bid, quien=quien, motivo="numero_no_de_prueba")
            raise EnvioBloqueado(f"números fuera del rango de prueba: {malos}")
        cuando = self.reloj()
        nuevas = [{"borrador": bid, "num": d["num"], "canal": d["canal"], "provincia": d["provincia"], "estado": "simulado", "cuando": cuando} for d in destinos]
        self.entregas.extend(nuevas)
        a = self.aprobaciones[bid]
        self._log("envio_simulado", bid, quien=quien, aprobado_por=a["quien"], aprobado_cuando=a["cuando"], destinos=len(nuevas), sha=sha(b["texto"]))
        return nuevas
