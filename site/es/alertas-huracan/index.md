---
title: "Bot de alertas de huracán con aprobación | Jeiperd"
description: "Demo no operativa: un boletín CAP de simulacro pasa a avisos en español, inglés y criollo haitiano, enviados (simulado) tras aprobarse. Pruebe la consola."
url: "https://pp15-alertas-huracan.vercel.app/es/alertas-huracan/"
lang: "es"
updated: "2026-12-04"
---

## Consola del operador: boletín de simulacro → mensaje aprobado → envío simulado

Cargue un boletín del escenario ficticio. Los borradores se escriben con los campos estructurados del boletín y el tablero de refugios, nunca con texto libre. Apruebe cada idioma con su nombre y su rol, y envíe. Pruebe a enviar antes de aprobar, o a editar un texto ya aprobado: el código lo bloquea.

### 1Boletín

Boletín de simulacro (tormenta ficticia EJEMPLO)

****

### 2Operador y aprobación

Su nombre (operador) Rol

### 3Borradores

#### Español
Español

#### English
English

#### Kreyòl ayisyen

Criollo haitiano: requiere revisión de un hablante nativo antes de cualquier uso real.
Kreyòl ayisyen

### 4Bandeja simulada y registro

Boletín cargado → primer envío simulado: — · Envíos simulados: 0

#### Bandeja de salida (simulada)

| Número (prueba) | Canal | Provincia | Idioma | Estado |

#### Registro (quién, cuándo, qué)

| Hora | Evento | Quién | Detalle |

## Tablero de refugios

Cada coordinador actualiza la ocupación y las necesidades de su refugio; un coordinador provincial, los de su provincia; un visor solo lee. Los cambios se quedan en este navegador. Sin conexión, la página sigue abriendo y los cambios quedan en cola. Los roles son un selector de demo, no un inicio de sesión.

Ver como

## Cómo funciona

- Ingesta: boletines CAP 1.2. La demo solo acepta status Exercise o Test; un boletín con status Actual lo rechaza el código.
- Redacción: plantillas deterministas por idioma con el nivel, las provincias, el identificador y la hora del boletín, más los refugios con espacio. Sin traducción automática de texto libre y sin instrucciones de seguridad propias: cada mensaje remite al COE, al INDOMET y al NHC.
- Aprobación: solo aprueban los roles gerente de crisis y operador autorizado. Se guarda quién, cuándo y el SHA-256 del texto exacto.
- Envío: se niega sin aprobación, con un rol no autorizado o si el texto cambió después de aprobarse. Solo al rango ficticio 809-555-01xx. No hay ningún proveedor de WhatsApp, SMS ni Telegram conectado.
- Tablero y sin conexión: un service worker mantiene la página disponible sin red; los cambios se guardan en el navegador y quedan en cola.
- Accesibilidad: cada mensaje se puede escuchar con las voces del dispositivo (el criollo depende de las voces instaladas).

### Lo que nunca hace

- Enviar alertas o mensajes reales a nadie
- Hablar en nombre del COE, del INDOMET, del NHC ni de ninguna autoridad, ni usar sus logos
- Dar instrucciones de seguridad propias que puedan contradecir a las autoridades
- Convertir boletines reales en mensajes enviables
- Guardar números de teléfono reales ni datos personales

## Resultados medidos

De verificacion/pipeline.json (el escenario corrido en Python) y verificacion/resultados.json (comprobación en el navegador).

- **12**intentos sin aprobación bloqueados
- **0**envíos sin aprobación
- **42**envíos simulados (números de prueba)
- **0,55**ms máx., boletín → envío simulado (Python)
- **bloqueado**envío tras editar un texto aprobado
- **0**violaciones de accesibilidad (EN/ES, claro/oscuro)
- **0,5**segundos, boletín → aprobado → envío simulado en el navegador
- **sí**el tablero abre y guarda sin conexión

## Estado: experimento

Es la oleada 3 del plan de Jeremy, como experimento de impacto. Antes de construir una versión privada para resorts y zonas francas (aprobación del gerente de crisis, lista de cierre, estado de instalaciones), cinco entrevistas deben confirmar que alguien tiene el problema. El plan de validación es público: [N20 · validación de continuidad ante huracanes](https://n20-continuidad-huracanes.vercel.app/es/continuidad-huracanes/)

## Canales oficiales (verifíquelos siempre)

- [Centro Nacional de Huracanes (NHC, NOAA)](https://www.nhc.noaa.gov/)
- [INDOMET, Instituto Dominicano de Meteorología (antes ONAMET; Ley 19-24)](https://indomet.gob.do/)
- [COE, Centro de Operaciones de Emergencias](https://coe.gob.do/)

La dirección del COE debe verificarse antes de cualquier uso real (ver PENDIENTES.md).

### Documentos

- [Nota de capacidades (1 página, EN)](https://pp15-alertas-huracan.vercel.app/docs/CAPABILITY-STATEMENT.md)
- [Nota de capacidades (1 página, ES)](https://pp15-alertas-huracan.vercel.app/docs/CAPACIDADES.md)

## Contacto

[jeremy@jeiperdservices.com](mailto:jeremy@jeiperdservices.com) · [Agenda 15 minutos](https://cal.com/viralclip-studio/15min) · [GitHub](https://github.com/lopezyjeremy321-gif/pp15-alertas-huracan)

## Preguntas frecuentes

### ¿El bot de alertas de huracán envía avisos reales a los teléfonos de la gente?

No. Es una demo, no un sistema en operación: el envío es simulado, solo al rango ficticio 809-555-01xx, y no hay conectado ningún proveedor de WhatsApp, SMS ni Telegram. Para información oficial, consulte el COE, el INDOMET y el NHC.

### ¿Puede salir una alerta si nadie la aprueba o si se edita el texto después de aprobarlo?

No. El código rechaza cualquier envío sin aprobación, con un rol no autorizado o si el texto cambió después de aprobarse. En el escenario ficticio se bloquearon 12 de 12 intentos de envío sin aprobación.

### ¿Quién puede aprobar una alerta de huracán en la consola del operador?

Solo los roles de gerente de crisis y operador autorizado. Cada aprobación guarda quién aprobó, cuándo y el SHA-256 del texto exacto, y el registro muestra quién hizo qué.

### ¿En qué idiomas redacta las alertas de huracán y el criollo haitiano ya se puede usar?

En español, inglés y criollo haitiano, con plantillas deterministas y sin traducción automática de texto libre. La versión en criollo haitiano necesita la revisión de un hablante nativo antes de cualquier uso real.

### ¿El tablero de refugios funciona sin conexión a internet?

Sí, la página abre sin conexión gracias a un service worker, y los cambios se guardan en el dispositivo y quedan en cola. En la demo, los cambios se quedan en ese navegador.

### ¿Puede procesar un boletín real del NHC o del INDOMET, o puede mi resort tener una versión privada?

Hoy no. La demo solo acepta boletines CAP con estado Exercise o Test y rechaza Actual. Una versión privada para resorts y zonas francas solo se construiría después de que cinco entrevistas confirmen el problema.

### ¿Qué es un boletín de alerta CAP 1.2?

CAP, el Protocolo Común de Alertas, es un formato XML abierto para intercambiar alertas de emergencia entre sistemas. La versión 1.2 es la que lee esta demo, usando sus campos estructurados en vez de texto libre.

### ¿Qué diferencia hay entre los estados Actual, Exercise y Test de una alerta CAP?

Actual marca una alerta real para el público, Exercise sirve para simulacros y Test para comprobaciones técnicas que no deben generar acción. Esta demo solo acepta Exercise o Test.

### ¿Por qué la demo rechaza los boletines CAP marcados como Actual?

Para que nunca pueda convertir una alerta real en un mensaje listo para enviar. La regla está en el código, no solo en las instrucciones.

### ¿Qué diferencia hay entre una vigilancia y un aviso de tormenta tropical?

En el uso del NHC, la vigilancia indica que las condiciones de tormenta tropical son posibles en la zona, por lo general en 48 horas, y el aviso que se esperan, por lo general en 36 horas. Siga siempre el boletín oficial.

### ¿Qué boletines incluye el escenario ficticio de huracán?

Cuatro boletines de simulacro de la tormenta inventada EJEMPLO: vigilancia de tormenta tropical, aviso de tormenta tropical, aviso de huracán y fin de los avisos. Entre todos generan 12 borradores, uno por idioma.

### ¿La tormenta EJEMPLO de la demo es una tormenta real?

No. EJEMPLO es inventada, igual que sus boletines, fechas e identificadores. No se reprodujo ningún huracán histórico real para no confundir.

### ¿Los refugios del mapa son refugios reales de huracán en República Dominicana?

No. Los ocho refugios son ficticios y llevan la marca demo; las coordenadas solo ubican un punto en la provincia. Los refugios oficiales los publica el COE.

### ¿Qué es el INDOMET y es lo mismo que la ONAMET?

El INDOMET es el Instituto Dominicano de Meteorología. La Ley 19-24 lo creó para sustituir a la ONAMET, por eso la página dice INDOMET, antes ONAMET.

### ¿Qué mostró la lectura real del NHC que aparece en la página?

El 2 de diciembre de 2026, los feeds del NHC mostraban 0 ciclones activos en el Atlántico y el mensaje de que la temporada de huracanes va del 1 de junio al 30 de noviembre.

### ¿Qué feeds del NHC lee la demo de alertas de huracán?

CurrentStorms.json y el RSS del Atlántico index-at.xml, ambos públicos y sin registro. La lectura es pasiva y se guarda una copia fechada en el repositorio.

### ¿Los datos del NHC de la página se actualizan en vivo?

No, es una copia leída una vez el 2 de diciembre de 2026. Un script puede volver a leer los feeds, pero la página no los actualiza por su cuenta.

### ¿El bot de alertas de huracán usa ChatGPT u otra IA para redactar los mensajes?

No. Usa plantillas deterministas por idioma sin modelo de lenguaje, porque una frase inventada o una traducción errónea es un riesgo real en una alerta.

### ¿Qué información lleva cada mensaje de alerta de huracán?

El nivel de alerta, las provincias, el identificador y la hora del boletín, y los refugios que aún tienen espacio. Cada mensaje dice además DEMO y remite al COE, al INDOMET y al NHC.

### ¿La alerta le dice a la gente que evacúe o adónde ir?

No. No da instrucciones de seguridad propias que puedan contradecir a las autoridades; remite al COE, al INDOMET y al NHC. Una prueba rechaza frases como evacúe o vaya a.

### ¿Para qué se guarda un hash SHA-256 del texto aprobado?

Porque cualquier cambio en el texto, aunque sea de un carácter, da un hash distinto. Al compararlos, el código puede bloquear un mensaje que se editó después de aprobarse.

### ¿Qué es un registro encadenado por hash y se puede alterar?

Cada entrada incluye el hash de la anterior, así que cambiar o borrar una entrada vieja rompe la cadena y se nota al verificarla. Delata la manipulación más que impedirla; en la demo la cadena salió íntegra.

### ¿Qué roles puedo elegir en la consola del operador?

Gerente de crisis, operador autorizado, redactor y visor. Solo los dos primeros aprueban; redactor y visor están para mostrar que el código los bloquea.

### ¿Qué pasa si alguien con rol de redactor intenta enviar una alerta?

El envío se rechaza. En la comprobación en el navegador, un envío con rol de redactor dejó 0 filas en la bandeja simulada.

### ¿A qué números de teléfono puede enviar la demo?

Solo al rango ficticio de prueba 809-555-0100 a 0199, que no pertenece a nadie. Cualquier otro número detiene el envío.

### ¿Qué canales de mensajería muestra la bandeja simulada?

WhatsApp, SMS y Telegram, asignados a números de prueba por provincia e idioma. Son etiquetas en una simulación: no hay ningún proveedor conectado.

### ¿Qué tan rápido se convierte un boletín en una alerta simulada?

Como máximo 0,55 ms en el proceso en Python y unos 0,5 a 0,6 segundos en el navegador contando los clics. La meta era menos de cinco minutos.

### ¿Cuándo aparece un refugio como casi lleno en el tablero?

Cuando la ocupación llega al 85 % de su capacidad. Los otros estados son con espacio, lleno y cerrado, y el color del mapa cambia con cada uno.

### ¿Quién puede actualizar la ocupación de un refugio en el tablero?

Cada coordinador actualiza solo su refugio, un coordinador provincial los de su provincia y un visor solo puede leer. En la demo el rol es un selector, no un inicio de sesión.

### ¿Qué necesidades puede reportar un coordinador de refugio en el tablero?

Agua, medicinas, alimentos, colchonetas y electricidad, junto con la ocupación actual.

### ¿Qué provincias aparecen en la demo de alertas de huracán?

La Altagracia, Samaná, Puerto Plata, Santo Domingo y el Distrito Nacional, cada una con refugios ficticios y números de prueba.

### ¿Qué pasa con los cambios hechos sin conexión cuando vuelve la red?

La cola se vacía al volver la conexión. Como la demo no tiene servidor, nada se sincroniza de verdad con otros dispositivos; una versión real necesitaría una base de datos.

### ¿Qué es un service worker y por qué lo usa el tablero de refugios?

Es un script del navegador que puede servir una copia guardada de la página cuando no hay red. El tablero lo usa para que los coordinadores puedan abrirlo y anotar cambios con mala conectividad.

### ¿Puedo instalar la demo de alertas de huracán como app en el teléfono?

Está hecha como app web instalable, con manifiesto y service worker, así que la mayoría de los navegadores del teléfono ofrecen añadirla a la pantalla de inicio.

### ¿Las alertas se pueden escuchar en lugar de leer?

Sí, cada mensaje tiene un botón para escucharlo con las voces del propio dispositivo a través del navegador. El criollo haitiano depende de las voces instaladas.

### ¿Cómo se revisó la accesibilidad de la página de alertas de huracán?

Con axe frente a WCAG 2.2 AA más buenas prácticas, en inglés y español, modo claro y oscuro, con la consola y el tablero abiertos: 0 violaciones. Además no tiene scroll horizontal en un móvil de 390 px.

### ¿El bot de alertas de huracán es de código abierto?

Sí, el código tiene licencia MIT. Las fuentes están bajo SIL Open Font License y el contorno de la isla viene de datos de dominio público de Natural Earth.

### ¿Cómo corro la demo de alertas de huracán en mi computadora?

Instala los requisitos, ejecuta leer_nhc.py, demo_pipeline.py y build_site.py de la carpeta scripts, y luego las pruebas unitarias. El README trae los comandos exactos.

### ¿Cuántas pruebas automáticas pasa el proyecto de alertas de huracán?

18 de 18. Cubren, entre otras cosas, el rechazo de boletines Actual, la compuerta de aprobación y que los borradores del navegador coincidan con los de Python.

### ¿Por qué la lógica de alertas está escrita en Python y también en el navegador?

Python es la referencia y el navegador necesita la misma lógica para funcionar sin servidor. Las pruebas comparan ambas y los borradores coincidieron en 12 casos más el del navegador.

### ¿Por qué el mapa de refugios no usa Google Maps ni teselas en línea?

La página debe abrir sin conexión y su política de seguridad bloquea recursos de terceros. Por eso el contorno de la isla se dibuja en SVG con datos de Natural Earth, sin teselas externas.

### ¿La demo de alertas de huracán guarda números de teléfono reales o datos personales?

No. Solo usa números de prueba ficticios y refugios inventados, y los cambios del tablero se quedan en tu navegador.

### ¿El bot habla en nombre del COE, del INDOMET o del NHC?

No. Nunca habla en nombre de ninguna autoridad ni usa sus logos; solo remite a ellas como fuentes oficiales.

### ¿Qué incluiría una versión privada para resorts y zonas francas?

La idea es aprobación del gerente de crisis, lista de cierre y estado de instalaciones. No está construida y depende de que cinco entrevistas confirmen el problema.

### ¿Qué haría falta para que este sistema de alertas se usara de verdad?

Autorización escrita de la institución responsable, un proveedor de mensajería con consentimiento, una base de datos y una autenticación de verdad. Nada de eso existe en la demo.

### ¿Cómo pruebo paso a paso la consola del operador?

Cargue un boletín de simulacro, escriba su nombre y elija un rol, apruebe cada idioma y envíe. Pruebe a enviar antes de aprobar o a editar un texto aprobado para ver el bloqueo.

### ¿Aprobar la alerta en español también aprueba las versiones en inglés y criollo?

No. Cada idioma tiene sus propios botones de aprobar y enviar, así que cada versión necesita su propia aprobación.

### ¿Qué significa experimento, oleada 3 en la página de alertas de huracán?

Es la tercera oleada del plan de proyectos de Jeremy, construida como experimento de impacto. Aún no hay un comprador probado, así que no se publica precio.

### ¿Quién hizo la demo de alertas de huracán y qué experiencia declara?

Jeremy López, de Jeiperd Solutions, consultor independiente en Santo Domingo Este. Su nota de capacidades dice que aún no tiene contratos con organismos multilaterales ni una acreditación formal en gestión de emergencias.

### ¿Hay una nota de capacidades que pueda compartir con mi organización?

Sí, hay una nota de capacidades de una página en inglés y en español enlazada desde la página, que solo enumera lo que se puede comprobar en repositorios públicos.
