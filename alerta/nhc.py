"""Lectura pasiva de los feeds públicos del Centro Nacional de Huracanes (NHC, NOAA): CurrentStorms.json y el RSS del
Atlántico (index-at.xml). Solo se leen para mostrar el estado; nunca se redacta un mensaje enviable a partir de ellos."""
from __future__ import annotations

import xml.etree.ElementTree as ET

FUENTES = {"current_storms": "https://www.nhc.noaa.gov/CurrentStorms.json", "rss_atlantico": "https://www.nhc.noaa.gov/index-at.xml"}


def tormentas(datos: dict) -> list[dict]:
    """Normaliza las entradas de activeStorms (los campos que falten quedan vacíos)."""
    out = []
    for s in datos.get("activeStorms", []) or []:
        adv = s.get("publicAdvisory") or {}
        out.append({"id": s.get("id", ""), "nombre": s.get("name", ""), "clasificacion": s.get("classification", ""),
                    "intensidad_kt": s.get("intensity", ""), "lat": s.get("latitudeNumeric"), "lon": s.get("longitudeNumeric"),
                    "actualizado": s.get("lastUpdate", ""), "aviso_publico": adv.get("url", "")})
    return out


def rss(xml: str) -> dict:
    canal = ET.fromstring(xml).find("channel")
    items = [(i.findtext("title") or "").strip() for i in canal.findall("item")]
    return {"publicado": (canal.findtext("pubDate") or "").strip(), "titulos": items}


def resumen(current: dict, rss_xml: str, leido: str) -> dict:
    t, r = tormentas(current), rss(rss_xml)
    atl = [x for x in t if x["id"].lower().startswith("al")]
    return {"leido": leido, "fuentes": FUENTES, "activas_atlantico": len(atl), "tormentas": atl, "rss_publicado": r["publicado"],
            "rss_titulo": r["titulos"][0] if r["titulos"] else ""}
