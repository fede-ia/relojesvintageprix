# Club Prix (Relojes Vintage Prix): web y panel

Sitio estático (HTML, CSS y JS sin compilar) con Supabase como base. No paga hosting ni mensualidad: el sitio va en un hosting estático gratuito y la base en el plan gratis de Supabase.

| Archivo | Qué es |
|---|---|
| `index.html` | La web pública: portada con el logo de Prix, cuyo reloj marca la hora actual, el club, la colección, beneficios, cómo comprar, garantía y contacto |
| `panel.html` | El panel del dueño para el celular: cargar piezas con foto y marcarlas disponible, reservada o con dueño |
| `js/config.js` | Datos del negocio, la promo del momento (se apaga sola en su fecha) y las dos claves de Supabase |
| `js/stock-inicial.js` | Las 22 piezas tomadas de @relojesvintageprix (17/12/2026) |
| `supabase/esquema.sql` | Tabla, seguridad, carpeta de fotos y carga inicial |

## Cómo funciona sin la base

Mientras `supabaseUrl` y `supabaseAnonKey` estén vacíos en `js/config.js`, la web muestra el stock de `js/stock-inicial.js` y el panel funciona en **modo prueba**: guarda solo en el navegador donde se usa. Sirve para mostrarlo, no para producción.

## Ponerlo en producción (unos 20 minutos)

1. **Base:** crear un proyecto gratis en supabase.com. En *SQL Editor* pegar todo `supabase/esquema.sql` y tocar *Run*.
2. **Usuario del dueño:** en *Authentication > Users > Add user*, crear su usuario con mail y contraseña (tildar *Auto Confirm User*). Después correr en *SQL Editor* la última línea del esquema con su mail, para darle permiso de editar.
3. **Cerrar registros:** en *Authentication > Sign In / Providers*, desactivar *Allow new users to sign up*. Así nadie más puede crearse una cuenta.
4. **Claves:** en *Project Settings > API* copiar la *Project URL* y la clave *anon public* a `js/config.js`. La clave anon es pública por diseño: la seguridad la dan las reglas del esquema.
5. **Publicar:** hoy está en GitHub Pages (ver `PLANTILLA.md`). También sirve Vercel, Netlify o Cloudflare Pages, todos gratis. Con dominio propio, cambiar el `<base href>` de `404.html` a `/`. Para usar `404.html` como página de error, en Vercel y Netlify alcanza con que esté en la raíz.
6. **Dominio:** comprar `clubprix.com.ar` (o el que elija) en NIC Argentina **a nombre del dueño** y apuntarlo al hosting. Después sumar en `index.html` la etiqueta `<link rel="canonical">` y la imagen `og:image` con la dirección definitiva.

## Para tener en cuenta

- **Plan gratis de Supabase:** hasta donde sabemos, pausa los proyectos que pasan una semana sin actividad. Con visitas diarias no debería pasar; si pasa, se reactiva desde el panel de Supabase. Revisar las condiciones vigentes antes de entregar.
- **Fotos:** el panel las optimiza solas en el celular antes de subirlas, sea cual sea el tamaño original: una grande de 870 × 990 para la ficha y una miniatura de 500 × 569 (la colección usa `srcset`: cada pantalla baja la que le alcanza) (misma ruta con `-m`) para la colección, en WebP (JPEG si el navegador no sabe hacer WebP). Pesan entre 20 y 100 KB, así que 400 relojes entran de sobra en el plan gratis y la colección carga liviana. Las fotos del stock inicial tienen su miniatura en `img/piezas/pNN-m.webp`.
- **Contacto:** Prix no publica WhatsApp; vende por mensaje directo de Instagram. Los botones abren `ig.me/m/relojesvintageprix` y copian la consulta al portapapeles. Si el dueño pasa un WhatsApp, se carga en `js/config.js` y los botones abren WhatsApp con el mensaje escrito.
- **Lenguaje:** el dueño pidió que no se hable de "clientes" ni "vendedores": Prix es un club de relojes de colección, "un museo de relojes con acceso a compra"; con el primer reloj, el que compra se hace socio. El seguro de aburrimiento va destacado en rojo, "único en el mundo". En la web y el panel, lo vendido se llama "Con dueño". Mantenerlo en cualquier texto nuevo.
- **No publicar:** que se atiende en su casa (lo pidió él). La web dice solo "Showroom en Belgrano".
- **Datos a confirmar con el dueño:** condiciones finas de los beneficios (hasta cuándo va el 20%, qué es gama alta, cuotas en qué moneda, cómo es el cambio del seguro de aburrimiento, qué toma como parte de pago), qué piezas siguen disponibles, los precios de Longines dama, Eterna-Matic y Certina DS, dominio, mail del panel y WhatsApp.
