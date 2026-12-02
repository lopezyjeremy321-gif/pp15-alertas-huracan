// PP15 · DEMO. Consola del operador (boletín → borradores ES/EN/HT → aprobación humana → envío SIMULADO) y tablero de refugios
// con roles y modo sin conexión. La lógica pura repite alerta/redaccion.py, alerta/aprobacion.py y alerta/tablero.py (los tests
// comparan con node). No hay ningún proveedor de mensajería: nada sale del navegador.
"use strict";
const PP15 = {
  NECESIDADES: ["agua", "medicinas", "alimentos", "colchonetas", "electricidad"],
  CASI_LLENO: 0.85,
  estado(r) {
    if (!r.abierto) return "cerrado";
    if (r.ocupacion >= r.capacidad) return "lleno";
    if (r.ocupacion >= PP15.CASI_LLENO * r.capacidad) return "casi_lleno";
    return "disponible";
  },
  conEspacio(refugios, provincias) {
    return refugios.filter((r) => provincias.includes(r.provincia) && ["disponible", "casi_lleno"].includes(PP15.estado(r)));
  },
  puedeEditar(rol, r) {
    const i = (rol || "").indexOf(":");
    const tipo = i < 0 ? rol || "" : rol.slice(0, i);
    const ambito = i < 0 ? "" : rol.slice(i + 1);
    return (tipo === "coordinador" && ambito === r.id) || (tipo === "provincial" && ambito === r.provincia);
  },
  actualizar(refugios, rol, rid, cambios) {
    const nuevos = JSON.parse(JSON.stringify(refugios));
    const r = nuevos.find((x) => x.id === rid);
    const no = (error) => ({ ok: false, error, refugios });
    if (!r) return no("no_existe");
    if (!PP15.puedeEditar(rol, r)) return no("sin_permiso");
    if ("ocupacion" in cambios) {
      const o = cambios.ocupacion;
      if (typeof o !== "number" || !Number.isInteger(o) || o < 0) return no("ocupacion_invalida");
      if (o > r.capacidad) return no("excede_capacidad");
      r.ocupacion = o;
    }
    if ("necesidades" in cambios) {
      const n = cambios.necesidades;
      if (n.some((x) => !PP15.NECESIDADES.includes(x))) return no("necesidad_desconocida");
      r.necesidades = PP15.NECESIDADES.filter((x) => n.includes(x));
    }
    if ("abierto" in cambios) r.abierto = Boolean(cambios.abierto);
    return { ok: true, error: null, refugios: nuevos };
  },
  redactar(textos, boletin, idioma, refugios, provincias) {
    const nombres = PP15.conEspacio(refugios, boletin.provincias).map((r) => r.nombre);
    const v = {
      nivel: textos.NIVEL[idioma][boletin.nivel],
      provincias: boletin.provincias.map((p) => provincias[p][idioma]).join(", "),
      id: boletin.id,
      hora: boletin.hora,
      refugios: nombres.length ? nombres.join("; ") : textos.NINGUNO[idioma],
    };
    return textos.PLANTILLA[idioma].replace(/\{(\w+)\}/g, (_, k) => v[k]);
  },
  motivoBloqueo(aprobacion, texto, roles) {
    if (!aprobacion) return "sin_aprobacion";
    if (!roles.includes(aprobacion.rol)) return "rol_no_autorizado";
    if (aprobacion.texto !== texto) return "texto_cambio";
    return null;
  },
};
if (typeof module !== "undefined") module.exports = PP15;

if (typeof document !== "undefined" && document.getElementById("datos")) {
  const D = JSON.parse(document.getElementById("datos").textContent);
  const L = D.i18n;
  const $ = (id) => document.getElementById(id);
  const leer = (k, def) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : def; } catch (e) { return def; } };
  const guardar = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* sin almacenamiento */ } };
  let refugios = leer("pp15-refugios", D.refugios);
  let cola = leer("pp15-cola", []);
  const hora = () => new Date().toLocaleTimeString(document.documentElement.lang, { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  const el = (tag, props = {}, hijos = []) => { const e = document.createElement(tag); Object.assign(e, props); hijos.forEach((h) => e.append(h)); return e; };

  // ---------- Consola ----------
  let boletin = null, t0 = 0, primerEnvio = false;
  let aprobaciones = {};
  const registrar = (evento, quien, detalle) => {
    $("registro").prepend(el("tr", {}, [el("td", { textContent: hora() }), el("td", { textContent: evento }), el("td", { textContent: quien || "—" }), el("td", { textContent: detalle || "" })]));
  };
  const pintarEstado = (idioma) => {
    const p = $("est-" + idioma), a = aprobaciones[idioma];
    const m = PP15.motivoBloqueo(a, $("txt-" + idioma).value, D.roles_aprobadores);
    p.className = "estado " + (m ? "bloq" : "ok");
    p.textContent = m ? L.motivo[m] : L.aprobado.replace("{q}", a.quien).replace("{h}", a.hora);
  };
  const cargar = () => {
    boletin = D.boletines.find((b) => b.id === $("boletin").value);
    aprobaciones = {};
    primerEnvio = false;
    t0 = performance.now();
    $("crono").textContent = "—";
    $("b-titular").textContent = boletin.titular;
    $("b-desc").textContent = boletin.descripcion;
    $("b-meta").textContent = `${boletin.id} · status=${boletin.status} · ${boletin.evento} · ${boletin.hora} · ${boletin.provincias.join(", ")}`;
    $("boletin-card").hidden = false;
    $("borradores").hidden = false;
    D.idiomas.forEach((i) => { $("txt-" + i).value = PP15.redactar(D.textos, boletin, i, refugios, D.provincias); pintarEstado(i); });
    registrar(L.ev.borrador, L.redactor, boletin.id + " ×3");
  };
  const aprobar = (idioma) => {
    const quien = $("operador").value.trim();
    const rol = $("rol").value;
    if (!quien) { $("est-" + idioma).className = "estado bloq"; $("est-" + idioma).textContent = L.falta_nombre; $("operador").focus(); return; }
    if (!D.roles_aprobadores.includes(rol)) {
      registrar(L.ev.rechazada, quien, `${idioma} · ${L.rol[rol]}`);
      $("est-" + idioma).className = "estado bloq"; $("est-" + idioma).textContent = L.motivo.rol_no_autorizado; return;
    }
    aprobaciones[idioma] = { rol, texto: $("txt-" + idioma).value, quien, hora: hora() };
    registrar(L.ev.aprobacion, quien, `${idioma} · ${L.rol[rol]}`);
    pintarEstado(idioma);
  };
  const enviar = (idioma) => {
    const m = PP15.motivoBloqueo(aprobaciones[idioma], $("txt-" + idioma).value, D.roles_aprobadores);
    if (m) { registrar(L.ev.bloqueado, $("operador").value.trim(), `${idioma} · ${L.motivo[m]}`); pintarEstado(idioma); return 0; }
    const destinos = boletin.provincias.flatMap((p) => (D.listas[p] || []).filter((d) => d.idioma === idioma).map((d) => ({ ...d, p })));
    destinos.forEach((d) => $("bandeja").prepend(el("tr", {}, [el("td", { textContent: d.num }), el("td", { textContent: d.canal }), el("td", { textContent: D.provincias[d.p][document.documentElement.lang] || d.p }), el("td", { textContent: idioma }), el("td", { textContent: L.simulado })])));
    registrar(L.ev.envio, aprobaciones[idioma].quien, `${idioma} · ${destinos.length} ${L.destinos}`);
    $("n-envios").textContent = String(Number($("n-envios").textContent) + destinos.length);
    if (!primerEnvio) { primerEnvio = true; $("crono").textContent = ((performance.now() - t0) / 1000).toFixed(1) + " s"; }
    $("est-" + idioma).textContent = L.enviado.replace("{n}", destinos.length);
    return destinos.length;
  };
  $("cargar").addEventListener("click", cargar);
  document.querySelectorAll(".aprobar").forEach((b) => b.addEventListener("click", () => aprobar(b.dataset.idioma)));
  document.querySelectorAll(".enviar").forEach((b) => b.addEventListener("click", () => enviar(b.dataset.idioma)));
  document.querySelectorAll(".borrador textarea").forEach((t) => t.addEventListener("input", () => pintarEstado(t.dataset.idioma)));
  $("enviar-todo").addEventListener("click", () => D.idiomas.forEach(enviar));
  const voces = { es: "es-DO", en: "en-US", ht: "ht-HT" };
  document.querySelectorAll(".escuchar").forEach((b) => b.addEventListener("click", () => {
    const i = b.dataset.idioma;
    if (!("speechSynthesis" in window)) { $("est-" + i).textContent = L.sin_audio; return; }
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance($("txt-" + i).value);
    u.lang = voces[i];
    window.speechSynthesis.speak(u);
  }));

  // ---------- Tablero ----------
  const pintarRed = () => {
    const on = navigator.onLine;
    $("red").className = "red " + (on ? "on" : "off");
    $("red").textContent = (on ? L.en_linea : L.sin_conexion) + " · " + L.cola.replace("{n}", cola.length);
  };
  const pintarMapa = () => refugios.forEach((r) => { const c = document.querySelector(`.isla circle[data-id="${r.id}"]`); if (c) c.setAttribute("class", PP15.estado(r)); });
  const pintarTablero = () => {
    const rol = $("rol-tablero").value;
    const ul = $("refugios");
    ul.replaceChildren();
    refugios.forEach((r) => {
      const est = PP15.estado(r);
      const li = el("li", { className: "ref" }, [
        el("h3", { textContent: r.nombre }),
        el("p", { className: "k", textContent: `${r.id} · ${D.provincias[r.provincia][document.documentElement.lang]}` }),
        el("meter", { min: 0, max: r.capacidad, value: r.ocupacion, low: Math.floor(r.capacidad * 0.6), high: Math.floor(r.capacidad * PP15.CASI_LLENO), optimum: 0, title: `${r.ocupacion} / ${r.capacidad}` }),
        el("p", {}, [el("span", { className: "est " + est, textContent: L.estado[est] }), ` · ${L.ocupacion}: ${r.ocupacion} / ${r.capacidad}`]),
        el("p", { textContent: `${L.necesidades}: ${r.necesidades.length ? r.necesidades.map((n) => L.nec[n]).join(", ") : L.ninguna}` }),
      ]);
      li.querySelector("meter").setAttribute("aria-label", `${L.ocupacion} ${r.nombre}`);
      if (PP15.puedeEditar(rol, r)) {
        const num = el("input", { type: "number", min: 0, max: r.capacidad, value: r.ocupacion, id: "oc-" + r.id, inputMode: "numeric" });
        const fs = el("fieldset", {}, [el("legend", { textContent: L.editar }), el("label", { htmlFor: "oc-" + r.id, textContent: L.ocupacion }), num]);
        const chk = el("div", { className: "chk" });
        PP15.NECESIDADES.forEach((n) => { const c = el("input", { type: "checkbox", id: `n-${r.id}-${n}`, value: n, checked: r.necesidades.includes(n) }); chk.append(el("label", { htmlFor: c.id }, [c, L.nec[n]])); });
        const ab = el("input", { type: "checkbox", id: "ab-" + r.id, checked: r.abierto });
        chk.append(el("label", { htmlFor: ab.id }, [ab, L.abierto]));
        const btn = el("button", { type: "button", className: "cta", textContent: L.guardar });
        btn.dataset.id = r.id;
        btn.addEventListener("click", () => {
          const cambios = { ocupacion: Number(num.value), necesidades: [...chk.querySelectorAll("input[value]:checked")].map((x) => x.value), abierto: ab.checked };
          if (num.value.trim() === "" || !Number.isInteger(cambios.ocupacion)) cambios.ocupacion = num.value;
          const res = PP15.actualizar(refugios, rol, r.id, cambios);
          if (!res.ok) { $("tablero-msg").textContent = `${r.nombre}: ${L.err[res.error]}`; return; }
          refugios = res.refugios;
          guardar("pp15-refugios", refugios);
          if (!navigator.onLine) { cola.push({ id: r.id, cambios, cuando: new Date().toISOString() }); guardar("pp15-cola", cola); }
          $("tablero-msg").textContent = `${r.nombre}: ${navigator.onLine ? L.guardado : L.en_cola}`;
          pintarTablero(); pintarRed(); pintarMapa();
        });
        fs.append(chk, btn);
        li.append(fs);
      }
      ul.append(li);
    });
    pintarMapa();
  };
  $("rol-tablero").addEventListener("change", pintarTablero);
  $("reiniciar").addEventListener("click", () => { refugios = JSON.parse(JSON.stringify(D.refugios)); cola = []; guardar("pp15-refugios", refugios); guardar("pp15-cola", cola); $("tablero-msg").textContent = L.reiniciado; pintarTablero(); pintarRed(); });
  window.addEventListener("online", () => { const n = cola.length; cola = []; guardar("pp15-cola", cola); pintarRed(); if (n) $("tablero-msg").textContent = L.sincronizado.replace("{n}", n); });
  window.addEventListener("offline", pintarRed);
  pintarTablero(); pintarRed();
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
}
