# PP15 · Bot bilingüe de alertas de huracán con aprobación humana + tablero de refugios (DEMO)

Un boletín de simulacro en formato **CAP 1.2** se convierte en un mensaje en lenguaje sencillo en **español, inglés y criollo haitiano**; el código **se niega a enviarlo** si no lo aprobó un operador autorizado, si lo aprobó un rol sin permiso o si el texto cambió después de aprobarse. El envío es **simulado** y solo a números de prueba. Con **tablero de refugios** por roles que funciona **sin conexión** (PWA) y mensajes en audio.

Página: https://pp15-alertas-huracan.vercel.app/es/alertas-huracan/ · English: https://pp15-alertas-huracan.vercel.app/hurricane-alerts/ · [English README](README.en.md)

> **Es una demo, no un sistema operativo.** Nunca envía alertas reales ni habla en nombre de ninguna autoridad. La tormenta «EJEMPLO», los boletines, los refugios «(demo)» y los números 809-555-01xx son ficticios. Información oficial: **COE**, **INDOMET** (antes ONAMET) y el **NHC**.

**Estado: experimento (oleada 3).** Antes de construir la versión privada para resorts y zonas francas hay que hacer 5 entrevistas: plan en [N20](https://n20-continuidad-huracanes.vercel.app/es/continuidad-huracanes/).

![Consola del operador](docs/capturas/consola.png)
![Tablero de refugios](docs/capturas/tablero.png)

## Resultados medidos (`verificacion/resultados.json`, `verificacion/pipeline.json`)
| Medición | Resultado |
|---|---|
| Lectura real del NHC (CurrentStorms.json + RSS del Atlántico, 2026-12-02) | 0 ciclones activos; «la temporada va del 1 de junio al 30 de noviembre» |
| Escenario en Python: 4 boletines → 12 borradores | 12/12 intentos sin aprobación bloqueados · **0 envíos sin aprobación** · envío tras editar un texto aprobado: bloqueado |
| Envíos simulados (solo números de prueba) | 42 · cadena de registro por hash íntegra |
| Boletín → envío simulado | 0,55 ms máx. en Python; 0,5–0,6 s en el navegador con clics (criterio: < 5 min) |
| Navegador: sin aprobación / rol «redactor» / texto editado | 0 filas en la bandeja en los tres casos |
| Borradores del navegador = Python | sí (12 casos con node + caso del navegador) |
| Tablero: el visor no edita, el coordinador solo su refugio, el mapa cambia a «lleno» | sí |
| Sin conexión (service worker): la página abre, guarda y deja 1 cambio en cola; al volver la cola queda en 0 | sí |
| Accesibilidad (axe WCAG 2.2 AA + buenas prácticas; EN/ES, claro/oscuro, con consola y tablero abiertos) | 0 violaciones |
| Móvil 390 px sin scroll horizontal · errores JS | sí · 0 |
| Pruebas | 18/18 OK |

## Cómo funciona
1. `alerta/cap.py`: lee CAP 1.2; **rechaza status Actual** (solo Exercise/Test).
2. `alerta/redaccion.py`: plantillas deterministas ES/EN/HT con nivel, provincias, identificador, hora y refugios con espacio; remite siempre a COE, INDOMET y NHC; ninguna instrucción de seguridad propia (test).
3. `alerta/aprobacion.py`: roles que aprueban (gerente de crisis, operador autorizado), SHA-256 del texto aprobado, bloqueo de números fuera del rango 809-555-01xx, registro encadenado por hash.
4. `alerta/tablero.py`: estados (con espacio, casi lleno, lleno, cerrado) y edición por roles.
5. `alerta/nhc.py` + `scripts/leer_nhc.py`: lectura pasiva de los feeds públicos del NHC (copia fechada en `datos/nhc/`).
6. `web/alerta.js`: la misma lógica en el navegador (los tests la comparan con node), `web/sw.js` para el modo sin conexión.

Documentos: [nota de capacidades ES](docs/CAPACIDADES.md) · [capability statement EN](docs/CAPABILITY-STATEMENT.md)

## Cómo correrlo
```
pip install -r requirements.txt
python scripts/leer_nhc.py          # usa la copia guardada; --red vuelve a leer el NHC
python scripts/demo_pipeline.py
python scripts/build_site.py
python scripts/verify_site.py       # puerto 4650
python -m unittest discover -s tests -t .
```

Comandos y reglas: [AGENTS.md](AGENTS.md) · Decisiones: [DECISIONES.md](DECISIONES.md) · Pendientes: [PENDIENTES.md](PENDIENTES.md)

## Licencia
Código MIT. Fuentes Saira Condensed, Mulish y Spline Sans Mono bajo SIL Open Font License. Contorno de la isla: world-atlas 2.0.2 (ISC), datos de Natural Earth (dominio público).

Jeremy López · Jeiperd Solutions · jeremy@jeiperdservices.com
