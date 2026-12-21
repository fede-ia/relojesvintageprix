/* Datos del negocio y conexión a la base.
   Mientras supabaseUrl y supabaseAnonKey estén vacíos, el sitio usa el stock de js/stock-inicial.js
   y el panel guarda en el navegador (modo prueba). Para conectarlo de verdad, seguí LEEME.md.

   Contacto: Prix vende por mensaje directo de Instagram (así lo dice su destacada "Cómo comprar").
   Si el dueño quiere sumar WhatsApp, se carga el número en "whatsapp" (formato 549 + característica + número)
   y todos los botones pasan a abrir WhatsApp con el mensaje ya escrito. */
window.RVS_CONFIG = {
  supabaseUrl: "https://hnlyzhkesgvbdjmoqtgx.supabase.co",
  supabaseAnonKey: "sb_publishable_rfbeAylyD6YwNnBkxnqIgg_YTkZQ6xB", // clave pública (publishable): la seguridad la dan las reglas de la base

  whatsapp: "",
  usuarioInstagram: "relojesvintageprix",
  instagram: "https://www.instagram.com/relojesvintageprix/",
  direccion: "Belgrano, C.A.B.A.",
  referencia: "Coordinamos el encuentro por mensaje",

  /* Promoción del momento. Se muestra en la portada, en los beneficios y en cada ficha
     (con el precio ya descontado) hasta el día "hasta" inclusive; después se oculta sola.
     Para otra promo, cambiá los textos, el porcentaje y la fecha. Para no mostrar ninguna, dejá promo: null. */
  promo: {
    titulo: "20% de descuento en efectivo",
    texto: "Durante diciembre, pagando en efectivo, tenés un 20% de descuento.",
    portada: "Diciembre: 20% de descuento en efectivo",
    descuento: 20,
    hasta: "2026-12-31",
  },
};
