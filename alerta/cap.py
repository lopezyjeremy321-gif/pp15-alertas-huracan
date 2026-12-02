"""Lector de boletines CAP 1.2 (Common Alerting Protocol, OASIS). Solo acepta para redacción los que vienen marcados como
ejercicio o prueba (status Exercise/Test): esta demo nunca convierte una alerta real en un mensaje enviable."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

NS = {"cap": "urn:oasis:names:tc:emergency:cap:1.2"}
ESTADOS_DEMO = ("Exercise", "Test")
NIVELES = {"Tropical Storm Watch": "vigilancia_tt", "Tropical Storm Warning": "aviso_tt", "Hurricane Watch": "vigilancia_h",
           "Hurricane Warning": "aviso_h", "All Clear": "cese"}


class BoletinNoDemo(ValueError):
    """El boletín dice status=Actual (o falta): no se procesa en la demo."""


def _t(nodo, ruta):
    x = nodo.find(ruta, NS)
    return x.text.strip() if x is not None and x.text else ""


def leer(xml: str) -> dict:
    raiz = ET.fromstring(xml)
    status = _t(raiz, "cap:status")
    if status not in ESTADOS_DEMO:
        raise BoletinNoDemo(f"status={status or 'vacío'}: la demo solo procesa boletines de ejercicio o prueba")
    info = raiz.find("cap:info", NS)
    evento = _t(info, "cap:event")
    if evento not in NIVELES:
        raise ValueError(f"evento no reconocido: {evento}")
    provincias = [v.text.strip() for a in info.findall("cap:area", NS) for g in a.findall("cap:geocode", NS)
                  if _t(g, "cap:valueName") == "PROVINCIA" for v in [g.find("cap:value", NS)] if v is not None and v.text]
    enviado = datetime.fromisoformat(_t(raiz, "cap:sent"))
    return {"id": _t(raiz, "cap:identifier"), "status": status, "tipo": _t(raiz, "cap:msgType"), "enviado": enviado.isoformat(),
            "hora": enviado.strftime("%Y-%m-%d %H:%M") + " (UTC-4)", "evento": evento, "nivel": NIVELES[evento],
            "urgencia": _t(info, "cap:urgency"), "severidad": _t(info, "cap:severity"), "certeza": _t(info, "cap:certainty"),
            "titular": _t(info, "cap:headline"), "descripcion": _t(info, "cap:description"), "emisor": _t(info, "cap:senderName"),
            "provincias": provincias}


def escenario(carpeta: Path) -> list[dict]:
    return [leer(p.read_text(encoding="utf-8")) for p in sorted(carpeta.glob("*.xml"))]
