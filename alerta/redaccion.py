"""Redacción determinista del mensaje en español, inglés y criollo haitiano a partir de los campos estructurados del boletín
(nivel, provincias, identificador, hora) y del tablero de refugios. No traduce texto libre ni da instrucciones de seguridad
propias: siempre remite al COE, al INDOMET (antes ONAMET) y al NHC. La misma lógica está en web/alerta.js (los tests comparan).
El criollo haitiano lleva la marca «requiere revisión de hablante nativo»."""
from __future__ import annotations

from .tablero import con_espacio

IDIOMAS = ("es", "en", "ht")
REVISION_NATIVA = {"ht": True, "es": False, "en": False}
NIVEL = {
    "es": {"vigilancia_tt": "Vigilancia de tormenta tropical", "aviso_tt": "Aviso de tormenta tropical", "vigilancia_h": "Vigilancia de huracán",
           "aviso_h": "Aviso de huracán", "cese": "Fin de los avisos"},
    "en": {"vigilancia_tt": "Tropical storm watch", "aviso_tt": "Tropical storm warning", "vigilancia_h": "Hurricane watch",
           "aviso_h": "Hurricane warning", "cese": "All clear"},
    "ht": {"vigilancia_tt": "Veye tanpèt twopikal", "aviso_tt": "Avètisman tanpèt twopikal", "vigilancia_h": "Veye siklòn",
           "aviso_h": "Avètisman siklòn", "cese": "Fen avètisman yo"},
}
PLANTILLA = {
    "es": "SIMULACRO (DEMO) · {nivel} para {provincias}, según el boletín de prueba {id} del {hora}. Refugios de la demo abiertos con espacio: {refugios}. "
          "Siga solo las instrucciones oficiales del COE y del INDOMET (antes ONAMET); el NHC publica sus avisos en nhc.noaa.gov. "
          "Este mensaje es un ejercicio: no lo envía ninguna autoridad.",
    "en": "DRILL (DEMO) · {nivel} for {provincias}, per test bulletin {id} of {hora}. Demo shelters open with space: {refugios}. "
          "Follow only official instructions from COE and INDOMET (formerly ONAMET); NHC posts its advisories at nhc.noaa.gov. "
          "This message is an exercise: it does not come from any authority.",
    "ht": "EGZÈSIS (DEMO) · {nivel} pou {provincias}, dapre bilten tès {id} {hora}. Abri demo ki louvri epi ki gen plas: {refugios}. "
          "Swiv sèlman enstriksyon ofisyèl COE ak INDOMET (ansyen ONAMET); NHC pibliye avètisman li yo sou nhc.noaa.gov. "
          "Mesaj sa a se yon egzèsis: li pa soti nan okenn otorite.",
}
NINGUNO = {"es": "ninguno en la demo", "en": "none in the demo", "ht": "okenn nan demo a"}


def redactar(boletin: dict, idioma: str, refugios: list[dict], provincias: dict) -> str:
    nombres = [r["nombre"] for r in con_espacio(refugios, boletin["provincias"])]
    return PLANTILLA[idioma].format(nivel=NIVEL[idioma][boletin["nivel"]], provincias=", ".join(provincias[p][idioma] for p in boletin["provincias"]),
                                    id=boletin["id"], hora=boletin["hora"], refugios="; ".join(nombres) if nombres else NINGUNO[idioma])


def textos_para_js() -> dict:
    return {"NIVEL": NIVEL, "PLANTILLA": PLANTILLA, "NINGUNO": NINGUNO, "REVISION_NATIVA": REVISION_NATIVA}
