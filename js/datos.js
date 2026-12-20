/* Capa de datos: Supabase si está configurado, si no el navegador (modo prueba). */
(function () {
  const C = window.RVS_CONFIG;
  const CLAVE = "prix-stock-v1"; // distinta de la de otras copias: en github.io comparten el mismo almacenamiento
  const conBase = Boolean(C.supabaseUrl && C.supabaseAnonKey && window.supabase);
  const sb = conBase ? window.supabase.createClient(C.supabaseUrl, C.supabaseAnonKey) : null;
  const PESO = { disponible: 0, reservado: 1, vendido: 2 };

  const ordenar = (l) => l.sort((a, b) => (PESO[a.estado] - PESO[b.estado]) || (b.orden - a.orden));
  const copiaBase = () => window.RVS_STOCK.map((p) => ({ ...p, detalles: [...p.detalles] }));

  function leerLocal() {
    try {
      const s = JSON.parse(localStorage.getItem(CLAVE));
      if (Array.isArray(s) && s.length) return s;
    } catch (e) { /* sin almacenamiento o datos rotos: se usa el stock de arranque */ }
    return copiaBase();
  }
  function escribirLocal(l) {
    try { localStorage.setItem(CLAVE, JSON.stringify(l)); }
    catch (e) { throw new Error("No hay espacio en este navegador para guardar otra foto. Probá con una más liviana."); }
  }

  const desdeFila = (r) => ({
    id: r.id, marca: r.marca, modelo: r.modelo, movimiento: r.movimiento || "", origen: r.origen,
    caja: r.caja || "", calibre: r.calibre || "", precio: r.precio === null ? null : Number(r.precio), moneda: r.moneda,
    estado: r.estado, detalles: r.detalles || [], foto: r.foto_url || "", orden: Number(r.orden) || 0,
  });
  const aFila = (p) => ({
    marca: p.marca, modelo: p.modelo, movimiento: p.movimiento || null, origen: p.origen,
    caja: p.caja || null, calibre: p.calibre || null, precio: p.precio, moneda: p.moneda,
    estado: p.estado, detalles: p.detalles, foto_url: p.foto || null, orden: p.orden,
  });
  const fallar = (error) => { if (error) throw new Error(error.message); };

  window.RVS = {
    modo: conBase ? "base" : "prueba",

    async listar() {
      if (!sb) return ordenar(leerLocal());
      const { data, error } = await sb.from("piezas").select("*");
      fallar(error);
      return ordenar(data.map(desdeFila));
    },

    async guardar(p) {
      if (!p.orden) p.orden = Math.floor(Date.now() / 1000);
      if (!sb) {
        const l = leerLocal();
        const i = l.findIndex((x) => x.id === p.id);
        if (i >= 0) l[i] = p; else { p.id = "p" + Date.now(); l.push(p); }
        escribirLocal(l);
        return p;
      }
      const q = p.id ? sb.from("piezas").update(aFila(p)).eq("id", p.id) : sb.from("piezas").insert(aFila(p));
      const { data, error } = await q.select().single();
      fallar(error);
      return desdeFila(data);
    },

    async cambiarEstado(id, estado) {
      if (!sb) {
        const l = leerLocal();
        const p = l.find((x) => x.id === id);
        if (p) { p.estado = estado; escribirLocal(l); }
        return;
      }
      const { error } = await sb.from("piezas").update({ estado }).eq("id", id);
      fallar(error);
    },

    async borrar(id) {
      if (!sb) { escribirLocal(leerLocal().filter((x) => x.id !== id)); return; }
      const { error } = await sb.from("piezas").delete().eq("id", id);
      fallar(error);
    },

    /* Recibe la foto ya optimizada ({ grande, mini }) y devuelve la dirección de la grande.
       La miniatura se guarda al lado con "-m" en el nombre (ver miniatura()). */
    async subirFoto({ grande: blob, mini }) {
      if (!sb) {
        return await new Promise((ok, mal) => {
          const r = new FileReader();
          r.onload = () => ok(r.result);
          r.onerror = () => mal(new Error("No se pudo leer la foto."));
          r.readAsDataURL(blob);
        });
      }
      const ext = blob.type === "image/webp" ? "webp" : "jpg";
      const nombre = `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      const subir = (ruta, b) => sb.storage.from("piezas").upload(ruta, b, { contentType: b.type, cacheControl: "31536000" });
      const [g, m] = await Promise.all([subir(`${nombre}.${ext}`, blob), mini ? subir(`${nombre}-m.${ext}`, mini) : { error: null }]);
      fallar(g.error); fallar(m.error);
      return sb.storage.from("piezas").getPublicUrl(`${nombre}.${ext}`).data.publicUrl;
    },

    async sesion() {
      if (!sb) return { prueba: true };
      const { data } = await sb.auth.getSession();
      return data.session;
    },
    async entrar(email, clave) {
      const { error } = await sb.auth.signInWithPassword({ email, password: clave });
      if (error) throw new Error("El mail o la contraseña no coinciden.");
    },
    async salir() { if (sb) await sb.auth.signOut(); },

    /* Dirección de la miniatura de una foto: misma foto con "-m" antes de la extensión.
       Las fotos guardadas en el navegador (modo prueba) no tienen miniatura aparte. */
    miniatura(foto) {
      if (!foto || foto.startsWith("data:")) return foto || "";
      return foto.replace(/\.(webp|jpg)$/, "-m.$1");
    },

    reiniciarPrueba() { try { localStorage.removeItem(CLAVE); } catch (e) { /* nada que borrar */ } },
    alCambiar(fn) { window.addEventListener("storage", (e) => { if (e.key === CLAVE) fn(); }); },

    precio(p) {
      if (!Number(p.precio)) return "Precio a consultar";
      const n = Number(p.precio).toLocaleString("es-AR");
      return p.moneda === "ARS" ? `$ ${n}` : `USD ${n}`;
    },
    /* Con WhatsApp cargado abre el chat con el texto escrito; si no, abre el mensaje directo de Instagram
       (Instagram no deja precargar texto: catalogo.js lo copia al portapapeles al tocar el botón). */
    porWhatsapp: Boolean(C.whatsapp),
    contacto(texto) {
      if (C.whatsapp) return `https://wa.me/${C.whatsapp}?text=${encodeURIComponent(texto)}`;
      return `https://ig.me/m/${C.usuarioInstagram}`;
    },
    whatsapp(texto) { return this.contacto(texto); },
  };
})();
