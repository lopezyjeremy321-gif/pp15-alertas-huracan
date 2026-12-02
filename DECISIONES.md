# DECISIONES · PP15

| Fecha | Decisión | Por qué |
|---|---|---|
| 2026-12-02 | Slug `pp15-alertas-huracan` (el prompt PP19 pedía `pp19-alerta-caribe`). | La lista auditada lo numera P15; `pp19-*` ya existe para otro proyecto. |
| 2026-12-02 | Se construye como **EXPERIMENTO** (oleada 3) y la página lo dice; la versión privada para resorts y zonas francas **no** se construye hasta tener 5 entrevistas (N20). | Ajuste de la lista auditada: sin comprador probado y precio sin validar. |
| 2026-12-02 | Licencia MIT (el prompt pedía Apache-2.0). | El brief común de construcción manda MIT para todos los repos. |
| 2026-12-02 | Stack: Python (biblioteca estándar) + página estática con JS y service worker, sin FastAPI, Next.js ni Postgres. | La demo vive en Vercel sin backend; la lógica de referencia está en Python y la del navegador se compara con ella en los tests. Postgres/FastAPI quedan para una versión real. |
| 2026-12-02 | Redacción con **plantillas deterministas**, sin LLM. | En alertas, un texto inventado o una traducción automática errónea es un riesgo. Las plantillas solo usan campos estructurados del boletín; un test exige DEMO + COE + INDOMET + NHC en cada mensaje y prohíbe instrucciones propias («evacúe», «vaya a»…). |
| 2026-12-02 | El lector CAP **rechaza status Actual**. | Regla en el código: la demo nunca convierte una alerta real en un mensaje enviable. |
| 2026-12-02 | Datos del NHC: copia real de `CurrentStorms.json` y `index-at.xml` leída una vez el 2026-12-02 (0 ciclones activos, fuera de temporada). El escenario de prueba es ficticio (tormenta «EJEMPLO», CAP status Exercise). | Lectura pasiva de un feed público sin registro, permitida en la tarea. No se reprodujo un huracán histórico real para no confundir. |
| 2026-12-02 | ONAMET se nombra como «INDOMET (antes ONAMET)». | Ley 19-24 (promulgada el 2 jul 2024) crea el INDOMET y sustituye a la ONAMET: [El Nuevo Diario](https://elnuevodiario.com.do/abinader-promulga-ley-que-convierte-a-la-onamet-en-indomet/), [FAOLEX/UNEP](https://leap.unep.org/en/countries/do/national-legislation/ley-n0-19-24-que-crea-el-instituto-dominicano-de-meteorologia). Falta verificar el texto en la Gaceta Oficial y la URL del COE. |
| 2026-12-02 | Audio con la síntesis de voz del navegador (Web Speech API), no con archivos generados. | Sin descargas ni servidor; funciona sin conexión si el dispositivo tiene voces. El criollo depende de las voces instaladas: se dice en la página. |
| 2026-12-02 | Mapa: contorno de La Española de `world-atlas@2.0.2/countries-10m.json` (ISC, 3,6 MB, jsDelivr; datos Natural Earth de dominio público), proyectado a SVG por `scripts/mapa.py`; sin MapLibre ni teselas externas. | La CSP prohíbe recursos de terceros y la página debe abrir sin conexión. |
| 2026-12-02 | Roles del tablero: selector de demo, no inicio de sesión. Cambios guardados en `localStorage`; la «sincronización» al volver la conexión solo vacía la cola (no hay servidor). | Honesto: la demo no tiene backend; se dice en la página. |
| 2026-12-02 | Fuentes: Saira Condensed 700, Mulish 400/700, Spline Sans Mono 400 (OFL-1.1, Fontsource 5.3 vía jsDelivr). | Combinación no usada en los otros proyectos; permiso de descargas abiertas (2026-12-02). |
| 2026-12-02 | Sin precios en este repo. | Es prueba técnica; el precio de la versión privada está **sin validar** (N20). |
| 2026-12-02 | Video de 90 s del prompt: no se hizo. | Queda en PENDIENTES; las capturas y la demo en vivo cubren el caso por ahora. |
