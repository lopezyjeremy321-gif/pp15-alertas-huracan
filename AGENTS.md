# AGENTS.md · PP15 Alertas de huracán con aprobación humana (DEMO)

Prueba técnica de la lista auditada (P15, EXPERIMENTO oleada 3). Negocio asociado: `n20-continuidad-huracanes` (validación con 5 entrevistas).

| Qué | Dónde / comando |
|---|---|
| Lógica (fuente única) | `alerta/` (`cap.py`, `redaccion.py`, `aprobacion.py`, `tablero.py`, `nhc.py`); `web/alerta.js` repite la lógica y los tests comparan con node |
| Datos ficticios | `datos/escenario/*.xml` (CAP, status Exercise), `datos/refugios.json`, `datos/listas.json` (809-555-01xx) |
| Lectura del NHC | `python scripts/leer_nhc.py [--red]` → `datos/nhc/` (solo lectura pasiva, una vez) |
| Escenario en Python | `python scripts/demo_pipeline.py` → `verificacion/pipeline.json`, `verificacion/registro.jsonl` |
| Página | `python scripts/build_site.py` → `site/` (Vercel `pp15-alertas-huracan`, Root Directory `site`) |
| Verificación | `python scripts/verify_site.py` (puerto 4650) → `verificacion/resultados.json`; volver a correr `build_site.py` después para que la página muestre las cifras |
| Pruebas | `python -m unittest discover -s tests -t .` |

## Reglas
- **Nunca** conectar un proveedor real de WhatsApp/SMS/Telegram ni números reales. `NUMERO_PRUEBA` en `aprobacion.py` detiene cualquier otro número.
- **Nunca** quitar la compuerta de aprobación ni el rechazo de status Actual: hay tests que fallan si se quita.
- Los mensajes remiten al COE, al INDOMET y al NHC; no añadir instrucciones de seguridad propias (test `INSTRUCCIONES_PROPIAS`).
- El criollo haitiano necesita revisión de un hablante nativo antes de cualquier uso real.
- No usar logos ni nombres de autoridades como emisores.
