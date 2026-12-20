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

def svg():
    x, y = CX - EJE_X, CY - EJE_Y
    agujas = "\n".join(
        f'  <g id="{id_}" transform="rotate(0 {CX} {CY})"><image href="img/marca/{id_}.webp" x="{x:.1f}" y="{y:.1f}" width="{SPRITE_W}" height="{SPRITE_H}"/></g>'
        for id_ in ("aguja-hora", "aguja-min"))
    return f'''<svg class="agujas" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">
  <defs><filter id="ag-sombra" x="-30%" y="-10%" width="160%" height="120%"><feDropShadow dx="1.5" dy="2" stdDeviation="1.4" flood-color="#2a2014" flood-opacity=".28"/></filter></defs>
  <g filter="url(#ag-sombra)">
{agujas}
  <g id="aguja-seg" transform="rotate(0 {CX} {CY})"><g transform="translate({CX} {CY})">
    <rect x="-1.2" y="-{SEG}" width="2.4" height="{SEG + COLA}" rx="1.2" fill="{TINTA}"/>
    <rect x="-2.6" y="{COLA - 20}" width="5.2" height="18" rx="2.6" fill="{TINTA}"/>
  </g></g>
    <circle cx="{CX}" cy="{CY}" r="12" fill="none" stroke="{TINTA}" stroke-width="7"/>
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
    if "--prueba" in sys.argv:
        prueba(sys.argv[sys.argv.index("--prueba") + 1])
    print("ok")
