"""Agujas del reloj del logo de Prix, en la portada.

La base (img/marca/logo-reloj.webp) es el logo sin agujas. El horario y el minutero son las
agujas del mismo logo, recortadas y paradas apuntando a las 12 (img/marca/aguja-hora.webp y
aguja-min.webp, con el eje en EJE_X, EJE_Y del recorte). Este script genera el SVG que las
monta sobre el centro del reloj, más un segundero fino y el aro central, y lo pega en
index.html entre <!--AGUJAS--> y <!--/AGUJAS-->. js/reloj.js las gira.

Con --prueba guarda un cuadro a las 10:08:30 para revisar el centro.
Uso, desde la carpeta del sitio:  python herramientas/gen_agujas.py index.html [--prueba salida.png]"""
import sys

FOTO = "img/marca/logo-reloj.webp"
W, H = 600, 872             # tamaño del logo recortado
CX, CY = 303.9, 341.5       # centro del reloj: el aro de las agujas del logo
SPRITE_W, SPRITE_H = 48, 240
EJE_X, EJE_Y = 23.9, 231.5  # eje dentro de cada recorte de aguja
SEG, COLA = 196, 34         # segundero y su contrapeso
TINTA = "#141311"

PAPEL_CEL = (243, 241, 234)  # crema de la placa de la portada (--tabaco)

def imagenes():
    """Segundero, aro central y la versión del logo para el celular, todo como imágenes:
    el modo oscuro que fuerzan algunos celulares cambia los colores del SVG y del CSS,
    pero no toca las imágenes, así que el reloj se ve igual siempre."""
    from PIL import Image, ImageDraw
    k = 6
    # segundero con el aro central (redondo, así que gira con él sin notarse): eje en (18, 200)
    # de un recorte de 36 x 240. Va en una sola imagen grande a propósito: Chrome invierte en
    # modo oscuro las imágenes muy chicas, como sería un aro suelto.
    sg = Image.new("RGBA", (36 * k, 240 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(sg)
    tinta = (20, 19, 17, 255)
    d.rounded_rectangle([(18 - 1.2) * k, (200 - SEG) * k, (18 + 1.2) * k, (200 + COLA) * k], radius=1.2 * k, fill=tinta)
    d.rounded_rectangle([(18 - 2.6) * k, (200 + COLA - 20) * k, (18 + 2.6) * k, (200 + COLA - 2) * k], radius=2.6 * k, fill=tinta)
    d.ellipse([(18 - 15.5) * k, (200 - 15.5) * k, (18 + 15.5) * k, (200 + 15.5) * k], fill=tinta)
    d.ellipse([(18 - 8.5) * k, (200 - 8.5) * k, (18 + 8.5) * k, (200 + 8.5) * k], fill=(0, 0, 0, 0))
    sg.resize((36, 240), Image.BOX).save("img/marca/aguja-seg.webp", "WEBP", lossless=True)
    # celular: el logo sobre su placa crema en arco, con el resplandor ya pintado
    import numpy as np
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    r = np.hypot(xx - CX, yy - CY) / 280
    a = np.interp(r, [0, .55, 1], [.55, .18, 0])
    placa = np.zeros((H, W, 4))
    for i, (c0, c1) in enumerate(zip(PAPEL_CEL, (236, 214, 158))):
        placa[..., i] = c0 * (1 - a) + c1 * a
    placa[..., 3] = 255
    ry = W * .5  # arco de medio punto
    fuera = (yy < ry) & (((xx - W / 2) / (W / 2)) ** 2 + ((yy - ry) / ry) ** 2 > 1)
    placa[..., 3][fuera] = 0
    cel = Image.fromarray(placa.astype("uint8"), "RGBA")
    from PIL import ImageFilter  # borde del arco difuminado: en modo claro no se nota ningún contorno
    cel.putalpha(cel.getchannel("A").filter(ImageFilter.GaussianBlur(2.5)))
    cel.alpha_composite(Image.open(FOTO).convert("RGBA"))
    cel.save("img/marca/logo-reloj-cel.webp", "WEBP", quality=90, method=6, exact=True)

def svg():
    x, y = CX - EJE_X, CY - EJE_Y
    capa = lambda id_, href, x, y, w, h: f'  <g id="{id_}" transform="rotate(0 {CX} {CY})"><image href="{href}" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}"/></g>'
    partes = [capa(id_, f"img/marca/{id_}.webp", x, y, SPRITE_W, SPRITE_H) for id_ in ("aguja-hora", "aguja-min")]
    partes.append(capa("aguja-seg", "img/marca/aguja-seg.webp", CX - 18, CY - 200, 36, 240))
    return f'''<svg class="agujas" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">
  <defs><filter id="ag-sombra" x="-30%" y="-10%" width="160%" height="120%"><feDropShadow dx="1.5" dy="2" stdDeviation="1.4" flood-color="#2a2014" flood-opacity=".28"/></filter></defs>
  <g filter="url(#ag-sombra)">
{chr(10).join(partes)}
  </g>
</svg>'''

def prueba(salida, h=10, m=8, s=30):
    """Cuadro de prueba a las 10:08:30 con los mismos recortes de agujas."""
    from PIL import Image, ImageDraw
    k = 2
    fondo = Image.new("RGBA", (W, H), (200, 194, 156, 255))
    fondo.alpha_composite(Image.open(FOTO).convert("RGBA"))
    fondo = fondo.resize((W * k, H * k), Image.LANCZOS)
    for id_, grados in (("aguja-hora", (h % 12 + m / 60) * 30), ("aguja-min", (m + s / 60) * 6)):
        capa = Image.new("RGBA", fondo.size, (0, 0, 0, 0))
        sp = Image.open(f"img/marca/{id_}.webp").convert("RGBA").resize((SPRITE_W * k, SPRITE_H * k))
        capa.alpha_composite(sp, (round((CX - EJE_X) * k), round((CY - EJE_Y) * k)))
        fondo.alpha_composite(capa.rotate(-grados, resample=Image.BICUBIC, center=(CX * k, CY * k)))
    d = ImageDraw.Draw(fondo)
    d.ellipse([(CX - 15.5) * k, (CY - 15.5) * k, (CX + 15.5) * k, (CY + 15.5) * k], outline=(20, 19, 17), width=7 * k)
    fondo.resize((W, H), Image.LANCZOS).convert("RGB").save(salida)

if __name__ == "__main__":
    dest = sys.argv[1]
    html = open(dest, encoding="utf-8").read()
    ini, fin = "<!--AGUJAS-->", "<!--/AGUJAS-->"
    if ini in html:
        a, b = html.index(ini) + len(ini), html.index(fin)
        html = html[:a] + "\n" + svg() + "\n" + html[b:]
        open(dest, "w", encoding="utf-8", newline="").write(html)
    imagenes()
    if "--prueba" in sys.argv:
        prueba(sys.argv[sys.argv.index("--prueba") + 1])
    print("ok")
