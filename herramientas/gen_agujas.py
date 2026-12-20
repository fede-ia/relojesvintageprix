"""Agujas del reloj del logo de Prix, en la portada.

Genera el SVG de las agujas (horario y minutero de pala como las del logo, segundero fino
con contrapeso y tapita central) sobre img/marca/logo-reloj.webp, y lo pega en index.html
entre <!--AGUJAS--> y <!--/AGUJAS-->. Las agujas se dibujan apuntando a las 12;
js/reloj.js las gira alrededor del centro medido del reloj.

Con --prueba guarda un cuadro a las 10:08:30 dibujado con PIL para revisar centro y largos.
Uso, desde la carpeta del sitio:  python herramientas/gen_agujas.py index.html [--prueba salida.png]"""
import math, sys

FOTO = "img/marca/logo-reloj.webp"
W, H = 710, 1040            # tamaño del logo recortado
CX, CY = 363.7, 374.1       # centro del reloj del logo, medido sobre las marcas de las horas
MIN = 132                   # minutero: hasta el borde interno de las marcas
HORA = round(MIN * .65)     # horario: 65% del minutero
SEG, COLA = 140, 30         # segundero y su contrapeso
TINTA = "#141311"

def pala(largo, ancho, eje, cola):
    """Aguja de pala como las del logo, apuntando a las 12 (coords locales): eje fino,
    pala alargada y punta de aguja. Se parte en dos mitades para el facetado."""
    a, b, c = -largo * .5, -largo * .66, -largo * .84
    izq = f"M 0,{cola} L {-eje},{cola} L {-eje},{a:.1f} C {-ancho * .8:.1f},{a - 4:.1f} {-ancho:.1f},{b:.1f} {-eje * .6:.1f},{c:.1f} L 0,{-largo} Z"
    der = f"M 0,{cola} L {eje},{cola} L {eje},{a:.1f} C {ancho * .8:.1f},{a - 4:.1f} {ancho:.1f},{b:.1f} {eje * .6:.1f},{c:.1f} L 0,{-largo} Z"
    return izq, der

AGUJAS = {
    "aguja-hora": pala(HORA, 17, 3.6, 16),
    "aguja-min": pala(MIN, 14, 3, 18),
}

def svg():
    partes = []
    for id_, (izq, der) in AGUJAS.items():
        partes.append(f'''  <g id="{id_}" transform="rotate(0 {CX} {CY})"><g transform="translate({CX} {CY})">
      <path d="{izq}" fill="url(#ag-claro)"/>
      <path d="{der}" fill="url(#ag-oscuro)"/>
    </g></g>''')
    partes.append(f'''  <g id="aguja-seg" transform="rotate(0 {CX} {CY})"><g transform="translate({CX} {CY})">
      <rect x="-1.1" y="-{SEG}" width="2.2" height="{SEG + COLA}" rx="1.1" fill="{TINTA}"/>
      <rect x="-2" y="{COLA - 18}" width="4" height="16" rx="2" fill="{TINTA}"/>
    </g></g>''')
    return f'''<svg class="agujas" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">
  <defs>
    <linearGradient id="ag-claro" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3833"/><stop offset="1" stop-color="#22211d"/></linearGradient>
    <linearGradient id="ag-oscuro" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#141311"/><stop offset="1" stop-color="#050505"/></linearGradient>
    <filter id="ag-sombra" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="1.2" dy="1.8" stdDeviation="1.2" flood-color="#2a2014" flood-opacity=".3"/></filter>
  </defs>
  <g filter="url(#ag-sombra)">
{chr(10).join(partes)}
    <circle cx="{CX}" cy="{CY}" r="10" fill="{TINTA}"/>
    <circle cx="{CX}" cy="{CY}" r="2.6" fill="#c8c29c"/>
  </g>
</svg>'''

def prueba(salida, h=10, m=8, s=30):
    """Cuadro de prueba a las 10:08:30 dibujado con PIL (las palas aproximadas con polígonos)."""
    from PIL import Image, ImageDraw
    base = Image.open(FOTO).convert("RGBA")
    k = 3
    capa = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    def giro(p, grados):
        a = math.radians(grados)
        return [((CX + x * math.cos(a) - y * math.sin(a)) * k, (CY + x * math.sin(a) + y * math.cos(a)) * k) for x, y in p]
    def contorno(largo, ancho, eje, cola):
        a, b, c = -largo * .5, -largo * .66, -largo * .84
        mitad = [(eje, cola), (eje, a), (ancho * .75, (a + b) / 2), (ancho * .7, b), (eje * .6, c), (0, -largo)]
        return mitad + [(-x, y) for x, y in reversed(mitad)]
    ang = {"aguja-hora": ((h % 12 + m / 60) * 30, (HORA, 17, 3.6, 16)), "aguja-min": ((m + s / 60) * 6, (MIN, 14, 3, 18))}
    for grados, dims in ang.values():
        d.polygon(giro(contorno(*dims), grados), fill=(20, 19, 17))
    sa = s * 6
    d.polygon(giro([(-.7, -SEG), (.7, -SEG), (.7, COLA), (-.7, COLA)], sa), fill=(20, 19, 17))
    d.polygon(giro([(-2, COLA - 18), (2, COLA - 18), (2, COLA - 2), (-2, COLA - 2)], sa), fill=(20, 19, 17))
    d.ellipse([(CX - 7.5) * k, (CY - 7.5) * k, (CX + 7.5) * k, (CY + 7.5) * k], fill=(20, 19, 17))
    d.ellipse([(CX - 2) * k, (CY - 2) * k, (CX + 2) * k, (CY + 2) * k], fill=(200, 194, 156))
    capa = capa.resize((W, H), Image.LANCZOS)
    fondo = Image.new("RGBA", (W, H), (200, 194, 156, 255))
    fondo.alpha_composite(base); fondo.alpha_composite(capa)
    fondo.convert("RGB").save(salida)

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
