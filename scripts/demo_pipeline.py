"""Corre el escenario ficticio completo en Python: 4 boletines CAP de ejercicio → borradores ES/EN/HT → intento de envío SIN
aprobación (debe bloquearse) → aprobación por un operador → envío simulado a números de prueba. Entre boletines, coordinadores
de la demo actualizan el tablero (los refugios llenos dejan de anunciarse). En este guion el «operador» es el propio script;
en la página la aprobación la hace una persona con un clic. Salida: verificacion/pipeline.json y verificacion/registro.jsonl"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from alerta.aprobacion import Consola, EnvioBloqueado  # noqa: E402
from alerta.cap import escenario  # noqa: E402
from alerta.redaccion import IDIOMAS, redactar  # noqa: E402
from alerta.tablero import actualizar, estado  # noqa: E402

# Cambios del tablero que hacen los coordinadores (demo) DESPUÉS de cada boletín
CAMBIOS = {0: [("coordinador:R1", "R1", {"ocupacion": 60, "necesidades": ["agua"]})],
           1: [("provincial:LA", "R2", {"ocupacion": 320, "necesidades": ["agua", "colchonetas"]}),
               ("coordinador:R6", "R6", {"ocupacion": 230, "necesidades": ["medicinas"]})]}


def main():
    listas = json.loads((ROOT / "datos" / "listas.json").read_text(encoding="utf-8"))
    refugios = json.loads((ROOT / "datos" / "refugios.json").read_text(encoding="utf-8"))["refugios"]
    boletines = escenario(ROOT / "datos" / "escenario")
    c = Consola(listas["listas"])
    pasos, bloqueados_sin_aprobacion = [], 0
    for i, b in enumerate(boletines):
        t0 = time.perf_counter()
        envios = 0
        for idioma in IDIOMAS:
            bid = c.crear_borrador(b, idioma, redactar(b, idioma, refugios, listas["provincias"]), "redactor automático")
            try:
                c.enviar(bid, "prueba de bloqueo")
            except EnvioBloqueado:
                bloqueados_sin_aprobacion += 1
            c.aprobar(bid, "Operadora demo (guion)", "gerente_crisis")
            envios += len(c.enviar(bid, "Operadora demo (guion)"))
        ms = (time.perf_counter() - t0) * 1000
        pasos.append({"boletin": b["id"], "nivel": b["nivel"], "provincias": b["provincias"], "envios_simulados": envios, "ms": round(ms, 2),
                      "refugios_anunciados": [r["id"] for r in refugios if r["provincia"] in b["provincias"] and estado(r) in ("disponible", "casi_lleno")]})
        for rol, rid, cambio in CAMBIOS.get(i, []):
            res = actualizar(refugios, rol, rid, cambio)
            assert res["ok"], res
            refugios = res["refugios"]
    # Intento de saltarse la aprobación editando el texto ya aprobado
    ultimo = list(c.borradores)[-1]
    c.editar(ultimo, c.borradores[ultimo]["texto"] + " (editado)", "alguien")
    try:
        c.enviar(ultimo, "alguien")
        editado_bloqueado = False
    except EnvioBloqueado:
        editado_bloqueado = True
    sin_aprob = [e for e in c.registro if e["evento"] == "envio_simulado" and not e.get("aprobado_por")]
    out = {"boletines": len(boletines), "borradores": len(c.borradores), "pasos": pasos, "envios_simulados_total": len(c.entregas),
           "intentos_sin_aprobacion_bloqueados": bloqueados_sin_aprobacion, "envio_tras_edicion_bloqueado": editado_bloqueado,
           "envios_sin_aprobacion": len(sin_aprob), "registro_eventos": len(c.registro), "cadena_hash_integra": c.verificar_cadena(),
           "todos_los_numeros_de_prueba": all(e["num"].startswith("+180955501") for e in c.entregas),
           "max_ms_boletin_a_envio": max(p["ms"] for p in pasos)}
    (ROOT / "verificacion").mkdir(exist_ok=True)
    (ROOT / "verificacion" / "pipeline.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "verificacion" / "registro.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in c.registro), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
