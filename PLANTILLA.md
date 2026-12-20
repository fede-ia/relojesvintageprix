# Adaptar este sitio a otra relojería

Esta web nació para Relojes Vintage Salta y esta copia es la versión de Relojes Vintage Prix. Está armada para reusarse. Esta guía sirve para una persona o para una sesión de Claude a la que le pasás el link del repo y la cuenta de Instagram de la otra relojería.

## Para pedírselo a otra sesión

Copiá y completá:

> Cloná https://github.com/USUARIO/relojesvintageprix y seguí `PLANTILLA.md` para hacer la versión de **@cuenta_de_la_relojeria**. Tenés su Instagram abierto en Chrome. Repo nuevo: **nombre-del-repo**.

## Qué tomar de su Instagram

Todo sale de la cuenta real del negocio. No inventar nada: si falta un dato, se saca la sección.

- **Logo:** la foto de perfil, recortada a 240 × 240, en `img/marca/`.
- **Piezas:** una foto por reloj, 580 × 660 en `.webp`, en `img/piezas/`. Marca, modelo, medida, movimiento, precio y si ya está vendido salen de la descripción de cada posteo.
- **Contacto:** el WhatsApp del link de la bio (si aparece otro número en un posteo, preguntarle al dueño cuál vale), la dirección y el Instagram.
- **Tono:** el lema o la frase que usa en su bio y en sus placas, las formas de pago que menciona y los colores de su marca.

## Qué archivo cambiar para cada cosa

| Qué | Dónde |
|---|---|
| WhatsApp, Instagram, dirección, claves de la base | `js/config.js` |
| El stock inicial | `js/stock-inicial.js` (el formato está en las piezas que ya tiene) |
| Nombre, lema, textos de portada, formas de pago, pie, título y descripción para Google | `index.html` |
| Los mensajes que se arman ("Hola Prix, …") y el canal (WhatsApp o mensaje directo de Instagram) | `js/catalogo.js` (busca "Hola Prix") y `whatsapp` / `usuarioInstagram` en `js/config.js` |
| El saludo del panel ("Hola, Prix") | `panel.html` |
| Colores | las variables al principio de `css/sitio.css` |
| El reloj de la portada | Imagen sin agujas en `img/marca/` (hoy el logo) y centro del eje en `herramientas/gen_agujas.py` y `js/reloj.js`; después correr `python herramientas/gen_agujas.py index.html --prueba prueba.png` |
| Favicon | `favicon.svg` (cambiar las iniciales) |
| Página de error | `404.html`: el `<base href>` tiene que ser `/nombre-del-repo/` |
| Guía para el dueño | `guia/index.html` |
| Marcas que reconoce "pegá el texto del posteo" | la lista `MARCAS` en `js/leer-posteo.js` |

## Antes de mostrarlo

- Buscar que no quede nada del negocio anterior: `grep -rni "prix\|belgrano" .`
- Probar en el celular (375 px): sin scroll horizontal y sin errores en la consola.
- Probar el panel: cargar una pieza pegando el texto de un posteo real, marcarla vendida y ver que cambie en la web.
- La maquinaria tiene que marchar sola, sin scrollear.

## Publicarlo

Repo nuevo en GitHub, subir esta carpeta y activar **Settings > Pages > Deploy from a branch > main / (root)**. Queda en `https://USUARIO.github.io/nombre-del-repo/`. Sin base de datos funciona como vista previa; para producción seguir `LEEME.md`.
