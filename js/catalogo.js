{
  const C = window.RVS_CONFIG;
  const R = window.RVS;
  const $ = (id) => document.getElementById(id);
  const grilla = $("grilla");
  const ficha = $("ficha");
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const ETIQUETA = { disponible: "Disponible", reservado: "Reservado", vendido: "Con dueño" };
  const DOLAR_REFERENCIA = 1400; // solo para ordenar por precio cuando hay piezas en pesos
  const CANAL = R.porWhatsapp ? "WhatsApp" : "Instagram";

  let piezas = [];
  let ver = "vitrina";
  let marca = "";
  let precio = "";
  let mov = "";
  let origen = "";
  let orden = "";
  let texto = "";

  /* Un enlace de consulta: lleva el mensaje en data-msg para poder copiarlo cuando el canal es Instagram. */
  const consulta = (msg, etiqueta, clase = "boton") =>
    `<a class="${clase}" href="${esc(R.contacto(msg))}" data-msg="${esc(msg)}" target="_blank" rel="noopener">${etiqueta}</a>`;

  const saludo = "Hola Prix, vi la colección en la web y quería hacerles una consulta.";
  for (const id of ["tope-wa", "cta-wa", "pie-wa"]) {
    const a = $(id);
    a.href = R.contacto(saludo);
    a.dataset.msg = saludo;
  }
  $("tope-wa").textContent = R.porWhatsapp ? "WhatsApp" : "Mensaje";
  $("pie-wa").textContent = R.porWhatsapp ? "Escribinos por WhatsApp" : "Mensaje directo en Instagram";
  $("pie-direccion").textContent = C.direccion;
  $("pie-referencia").textContent = C.referencia;

  /* Promo del momento (js/config.js): visible hasta la fecha "hasta" inclusive. */
  const promo = C.promo && new Date() <= new Date(`${C.promo.hasta}T23:59:59-03:00`) ? C.promo : null;
  if (promo) {
    $("promo-portada").textContent = promo.portada;
    $("promo-portada").hidden = false;
    $("promo-titulo").textContent = promo.titulo;
    $("promo-texto").textContent = promo.texto;
    $("promo-beneficio").hidden = false;
  }
  const conDescuento = (p) => {
    if (!promo || !Number(p.precio)) return "";
    const neto = Math.round(p.precio * (100 - promo.descuento) / 100);
    return R.precio({ ...p, precio: neto });
  };

  /* Instagram no deja precargar el texto: lo copiamos al tocar y avisamos que solo hay que pegarlo. */
  const aviso = $("aviso-copia");
  let avisoTimer;
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-msg]");
    if (!a || R.porWhatsapp) return;
    if (navigator.clipboard) {
      navigator.clipboard.writeText(a.dataset.msg).then(() => {
        aviso.hidden = false;
        clearTimeout(avisoTimer);
        avisoTimer = setTimeout(() => { aviso.hidden = true; }, 6000);
      }).catch(() => { /* sin permiso de portapapeles: igual se abre el chat */ });
    }
  });

  const enUSD = (p) => (!Number(p.precio) ? Infinity : p.moneda === "ARS" ? p.precio / DOLAR_REFERENCIA : p.precio);
  // Rangos de precio en dólares (las piezas en pesos se pasan con el dólar de referencia).
  const RANGOS = [
    { id: "200", texto: "Hasta USD 200", min: 0, max: 200 },
    { id: "400", texto: "USD 201 a 400", min: 200, max: 400 },
    { id: "800", texto: "USD 401 a 800", min: 400, max: 800 },
    { id: "mas", texto: "Más de USD 800", min: 800, max: Infinity },
  ];
  const rango = (p) => {
    const v = enUSD(p);
    if (v === Infinity) return "consultar";
    return (RANGOS.find((r) => v > r.min && v <= r.max) || RANGOS[0]).id;
  };
  const specs = (p) => [p.movimiento, p.caja, p.origen === "Otro" ? "" : p.origen].filter(Boolean).join(" · ");

  function visibles() {
    let l = piezas.filter((p) => (ver === "vendido" ? p.estado === "vendido" : p.estado !== "vendido"));
    if (marca) l = l.filter((p) => p.marca === marca);
    if (precio) l = l.filter((p) => rango(p) === precio);
    if (mov) l = l.filter((p) => p.movimiento === mov);
    if (origen) l = l.filter((p) => p.origen === origen);
    if (texto) l = l.filter((p) => `${p.marca} ${p.modelo} ${p.calibre} ${p.detalles.join(" ")}`.toLowerCase().includes(texto));
    // Las piezas sin precio publicado van al final en los dos órdenes.
    const sinPrecioAlFinal = (a, b) => (enUSD(a) === Infinity) - (enUSD(b) === Infinity);
    if (orden === "asc") l = [...l].sort((a, b) => sinPrecioAlFinal(a, b) || enUSD(a) - enUSD(b));
    if (orden === "desc") l = [...l].sort((a, b) => sinPrecioAlFinal(a, b) || enUSD(b) - enUSD(a));
    return l;
  }

  function tarjeta(p) {
    const vendido = p.estado === "vendido";
    return `<article class="pieza es-${esc(p.estado)}">
      <button type="button" class="pieza-abrir" data-id="${esc(p.id)}" aria-label="Ver la ficha del ${esc(p.marca)} ${esc(p.modelo)}">
        <span class="foto"><img src="${esc(R.miniatura(p.foto))}" ${R.miniatura(p.foto) !== p.foto ? `srcset="${esc(R.miniatura(p.foto))} 500w, ${esc(p.foto)} 870w" sizes="(max-width: 900px) 42vw, 250px"` : ""} data-grande="${esc(p.foto)}" alt="${esc(p.marca)} ${esc(p.modelo)}" width="580" height="660" loading="lazy" decoding="async"></span>
        ${p.estado !== "disponible" ? `<span class="sello">${ETIQUETA[p.estado]}</span>` : ""}
        <span class="pieza-texto">
          <span class="pieza-marca">${esc(p.marca)}</span>
          <span class="pieza-modelo">${esc(p.modelo)}</span>
          <span class="pieza-specs">${esc(specs(p))}</span>
          <span class="pieza-precio">${vendido ? `<s>${esc(R.precio(p))}</s>` : esc(R.precio(p))}</span>
        </span>
      </button>
    </article>`;
  }

  // Las marcas del filtro salen de lo que hay cargado en la vista actual (disponibles o con dueño), con cuántas piezas tiene cada una.
  function marcas() {
    const enVista = piezas.filter((p) => (ver === "vendido" ? p.estado === "vendido" : p.estado !== "vendido"));
    const cuenta = new Map();
    enVista.forEach((p) => cuenta.set(p.marca, (cuenta.get(p.marca) || 0) + 1));
    if (marca && !cuenta.has(marca)) marca = "";
    const lista = [...cuenta].sort((a, b) => a[0].localeCompare(b[0], "es"));
    $("f-marca").innerHTML = `<option value="">Todas</option>` +
      lista.map(([m, n]) => `<option value="${esc(m)}"${m === marca ? " selected" : ""}>${esc(m)} (${n})</option>`).join("");

    // Rangos de precio: solo los que tienen piezas en la vista, con cuántas hay.
    const porRango = new Map();
    enVista.forEach((p) => porRango.set(rango(p), (porRango.get(rango(p)) || 0) + 1));
    if (precio && !porRango.has(precio)) precio = "";
    const opciones = [...RANGOS, { id: "consultar", texto: "Precio a consultar" }].filter((r) => porRango.has(r.id));
    $("f-precio").innerHTML = `<option value="">Todos</option>` +
      opciones.map((r) => `<option value="${r.id}"${r.id === precio ? " selected" : ""}>${r.texto} (${porRango.get(r.id)})</option>`).join("");
  }

  function pintar() {
    marcas();
    const enVitrina = piezas.filter((p) => p.estado !== "vendido").length;
    $("n-vitrina").textContent = enVitrina;
    $("n-vendido").textContent = piezas.length - enVitrina;
    $("cta-vitrina").textContent = `Ver las ${enVitrina} piezas`;

    const l = visibles();
    $("cuenta").textContent = `${l.length} ${l.length === 1 ? "pieza" : "piezas"}`;
    if (!l.length) {
      const msg = "Hola Prix, estoy buscando una pieza que no vi en la colección. ¿Me avisan si les entra algo así?";
      grilla.innerHTML = `<div class="vacio">
        <p>${ver === "vendido" && !marca && !precio && !mov && !origen && !texto ? "Todavía no hay piezas en el archivo." : "No hay piezas con esos filtros ahora."}</p>
        ${consulta(msg, "Avisame cuando entre una", "boton boton-linea")}
      </div>`;
      return;
    }
    grilla.innerHTML = l.map(tarjeta).join("");
  }

  // Un detalle escrito como "Rubíes: 17" pasa a ser una fila de la tabla técnica; el resto queda como nota.
  const FILAS = ["Movimiento", "Calibre", "Referencia", "Código del dial", "Rubíes", "Marcha", "Funciones", "Caja", "Cristal", "Cuadrante", "Luminiscencia", "Protección", "Resistencia al agua", "Malla", "Época", "Estado", "Origen"];
  function separar(detalles) {
    const tecnica = {}, notas = [];
    detalles.forEach((d) => {
      const i = d.indexOf(": ");
      const k = d.slice(0, i);
      if (i > 0 && FILAS.includes(k) && !tecnica[k]) tecnica[k] = d.slice(i + 2);
      else notas.push(d);
    });
    return { tecnica, notas };
  }

  function abrir(id) {
    const p = piezas.find((x) => x.id === id);
    if (!p) return;
    const vendido = p.estado === "vendido";
    const conPrecio = Number(p.precio) ? ` de ${R.precio(p)}` : "";
    const msg = vendido
      ? `Hola Prix, vi en el archivo el ${p.marca} ${p.modelo}, que ya tiene dueño. ¿Tienen o les puede entrar algo parecido?`
      : `Hola Prix, me interesa el ${p.marca} ${p.modelo}${conPrecio} que vi en la web. ¿Lo puedo ver o reservar?`;
    const { tecnica, notas } = separar(p.detalles);
    const datos = { ...tecnica, Movimiento: p.movimiento, Calibre: p.calibre, Caja: p.caja, Origen: p.origen === "Otro" ? "" : p.origen };
    const filas = FILAS.map((k) => [k, datos[k]])
      .filter(([, v]) => v)
      .map(([k, v]) => `<tr><th scope="row">${k}</th><td>${esc(v)}</td></tr>`).join("");
    const etiqueta = vendido ? "Pedir uno parecido" : p.estado === "reservado" ? "Preguntar si se libera" : `Consultar por ${CANAL}`;

    ficha.innerHTML = `<div class="ficha-cuerpo es-${esc(p.estado)}">
      <div class="ficha-foto"><img src="${esc(p.foto)}" alt="${esc(p.marca)} ${esc(p.modelo)}" width="580" height="660">
        ${p.estado !== "disponible" ? `<span class="sello">${ETIQUETA[p.estado]}</span>` : ""}</div>
      <div class="ficha-texto">
        <p class="pieza-marca">${esc(p.marca)}</p>
        <h2 id="ficha-titulo">${esc(p.modelo)}</h2>
        <p class="ficha-precio">${vendido ? `<s>${esc(R.precio(p))}</s>` : esc(R.precio(p))}</p>
        ${filas ? `<table class="tabla">${filas}</table>` : ""}
        ${notas.length ? `<ul class="detalles">${notas.map((d) => `<li>${esc(d)}</li>`).join("")}</ul>` : ""}
        ${consulta(msg, etiqueta)}
        ${!vendido && conDescuento(p) ? `<p class="ficha-promo">En efectivo, con el ${promo.descuento}% de descuento: <strong>${esc(conDescuento(p))}</strong></p>` : ""}
        ${vendido ? "" : `<ul class="ficha-beneficios">
          <li>6 meses de garantía real</li>
          <li>Seguro de aburrimiento: si te aburrís, lo cambiás por otro</li>
          <li>Facilidades: 50% en efectivo y 50% en 5 cuotas sin interés, a sola firma</li>
          <li>Aceptamos tu reloj como parte de pago</li>
        </ul>`}
        ${vendido || R.porWhatsapp ? "" : `<p class="ayuda">Al tocar el botón se copia la consulta: pegala en el chat y enviala.</p>`}
      </div>
      <button type="button" class="cerrar" data-cerrar aria-label="Cerrar la ficha">×</button>
    </div>`;
    ficha.showModal();
  }

  // Si una foto vieja no tiene miniatura, se muestra la grande.
  grilla.addEventListener("error", (e) => {
    const img = e.target;
    if (img.tagName === "IMG" && img.dataset.grande && img.src !== new URL(img.dataset.grande, location.href).href) { img.removeAttribute("srcset"); img.src = img.dataset.grande; }
  }, true);

  grilla.addEventListener("click", (e) => {
    const b = e.target.closest(".pieza-abrir");
    if (b) abrir(b.dataset.id);
  });
  ficha.addEventListener("click", (e) => {
    if (e.target === ficha || e.target.closest("[data-cerrar]")) ficha.close();
  });

  document.querySelectorAll(".estados button").forEach((b) => b.addEventListener("click", () => {
    ver = b.dataset.ver;
    document.querySelectorAll(".estados button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    pintar();
  }));
  $("f-marca").addEventListener("change", (e) => { marca = e.target.value; pintar(); });
  $("f-precio").addEventListener("change", (e) => { precio = e.target.value; pintar(); });
  $("f-mov").addEventListener("change", (e) => { mov = e.target.value; pintar(); });
  $("f-origen").addEventListener("change", (e) => { origen = e.target.value; pintar(); });
  $("f-orden").addEventListener("change", (e) => { orden = e.target.value; pintar(); });
  $("f-buscar").addEventListener("input", (e) => { texto = e.target.value.trim().toLowerCase(); pintar(); });

  async function cargar() {
    try {
      piezas = await R.listar();
      pintar();
    } catch (err) {
      grilla.innerHTML = `<div class="vacio"><p>No se pudieron cargar las piezas. Revisá la conexión y volvé a intentar.</p>
        <button type="button" class="boton boton-linea" id="reintentar">Volver a intentar</button></div>`;
      $("reintentar").addEventListener("click", cargar);
    }
  }
  if (R.modo === "prueba") $("previa").hidden = false;
  R.alCambiar(cargar);
  cargar();
}
