# Relojes Vintage Prix: web y panel

Sitio estático (HTML, CSS y JS sin compilar) con Supabase como base. No paga hosting ni mensualidad: el sitio va en un hosting estático gratuito y la base en el plan gratis de Supabase.

| Archivo | Qué es |
|---|---|
| `index.html` | La web pública: portada con la maquinaria animada, vitrina, cómo comprar, garantía y contacto |
| `panel.html` | El panel del dueño para el celular: cargar piezas con foto y marcarlas disponible, reservada o vendida |
| `js/config.js` | Datos del negocio y las dos claves de Supabase |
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
6. **Dominio:** comprar `relojesvintageprix.com.ar` (o el que elija) en NIC Argentina **a nombre del dueño** y apuntarlo al hosting. Después sumar en `index.html` la etiqueta `<link rel="canonical">` y la imagen `og:image` con la dirección definitiva.

## Para tener en cuenta

- **Plan gratis de Supabase:** hasta donde sabemos, pausa los proyectos que pasan una semana sin actividad. Con visitas diarias no debería pasar; si pasa, se reactiva desde el panel de Supabase. Revisar las condiciones vigentes antes de entregar.
- **Fotos:** el panel las achica a 870 × 990 antes de subirlas, así entran cientos en el espacio gratis.
- **Contacto:** Prix no publica WhatsApp; vende por mensaje directo de Instagram. Los botones abren `ig.me/m/relojesvintageprix` y copian la consulta al portapapeles. Si el dueño pasa un WhatsApp, se carga en `js/config.js` y los botones abren WhatsApp con el mensaje escrito.
- **Datos a confirmar con el dueño:** qué piezas siguen disponibles (se cargaron todas como disponibles), el precio de Longines dama, Eterna-Matic y Certina DS (los posteos no lo publican), movimiento y medida de caja de las que quedaron vacías, formas de pago (no aparecen en su cuenta, por eso no hay sección) y si compra o toma relojes en consignación (por eso se sacó "Vendé tu reloj").
