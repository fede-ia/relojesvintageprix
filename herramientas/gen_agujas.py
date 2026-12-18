"""Agujas del Omega de la portada.

Genera el SVG de las agujas (horario y minutero tipo dauphine facetado, segundero fino
con contrapeso y tapita central) sobre la foto img/marca/omega-seamaster.webp, y lo pega
en index.html entre <!--AGUJAS--> y <!--/AGUJAS-->. Las agujas se dibujan apuntando a las 12;
js/reloj.js las gira alrededor del centro medido del eje.

Con --prueba guarda un cuadro a las 10:08:30 dibujado con PIL para revisar centro y largos.
Uso, desde la carpeta del sitio:  python herramientas/gen_agujas.py index.html [--prueba salida.png]"""
import math, sys

W, H = 540, 1090            # tamaño de la foto
CX, CY = 270.42, 543.62     # centro del eje, medido en la foto
MIN = 150                   # minutero: hasta el borde interno de los índices
HORA = round(MIN * .65)     # horario: 65% del minutero
SEG, COLA = 176, 34         # segundero y su contrapeso

def dauphine(largo, ancho, cola, ancho_cola):
    """Mitades izquierda y derecha de una aguja dauphine apuntando a las 12 (coords locales)."""
    medio = -largo * .17
    izq = [(0, -largo), (-ancho, medio), (-ancho_cola, cola), (0, cola)]
    der = [(0, -largo), (ancho, medio), (ancho_cola, cola), (0, cola)]
    return izq, der

AGUJAS = {
    "aguja-hora": dauphine(HORA, 5.6, 16, 2.8),
    "aguja-min": dauphine(MIN, 4.4, 18, 2.4),
}

def pts(p): return " ".join(f"{x:g},{y:g}" for x, y in p)

def svg():
    partes = []
    for id_, (izq, der) in AGUJAS.items():
        partes.append(f'''  <g id="{id_}" transform="rotate(0 {CX} {CY})"><g transform="translate({CX} {CY})">
      <polygon points="{pts(izq)}" fill="url(#ag-claro)"/>
      <polygon points="{pts(der)}" fill="url(#ag-oscuro)"/>
    </g></g>''')
    partes.append(f'''  <g id="aguja-seg" transform="rotate(0 {CX} {CY})"><g transform="translate({CX} {CY})">
      <rect x="-.7" y="-{SEG}" width="1.4" height="{SEG + COLA}" rx=".7" fill="#1c1d20"/>
      <rect x="-2" y="{COLA - 18}" width="4" height="16" rx="2" fill="#1c1d20"/>
    </g></g>''')
    return f'''<svg class="agujas" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">
  <defs>
    <linearGradient id="ag-claro" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8d939b"/><stop offset="1" stop-color="#565b62"/></linearGradient>
    <linearGradient id="ag-oscuro" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2b2e33"/><stop offset="1" stop-color="#141519"/></linearGradient>
    <radialGradient id="ag-tapa" cx=".35" cy=".35" r=".8"><stop offset="0" stop-color="#d9dcdf"/><stop offset="1" stop-color="#5d6268"/></radialGradient>
    <filter id="ag-sombra" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="1.6" dy="2.4" stdDeviation="1.6" flood-color="#2a2014" flood-opacity=".38"/></filter>
  </defs>
  <g filter="url(#ag-sombra)">
{chr(10).join(partes)}
    <circle cx="{CX}" cy="{CY}" r="9" fill="url(#ag-tapa)" stroke="#3a3d42" stroke-width=".8"/>
    <circle cx="{CX}" cy="{CY}" r="2.2" fill="#1c1d20"/>
  </g>
</svg>'''

def prueba(salida, h=10, m=8, s=30):
    from PIL import Image, ImageDraw
    base = Image.open("img/marca/omega-seamaster.webp").convert("RGBA")
    k = 3
    capa = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    def giro(p, grados):
        a = math.radians(grados)
        return [((CX + x * math.cos(a) - y * math.sin(a)) * k, (CY + x * math.sin(a) + y * math.cos(a)) * k) for x, y in p]
    ang = {"aguja-hora": (h % 12 + m / 60) * 30, "aguja-min": (m + s / 60) * 6}
    for id_, (izq, der) in AGUJAS.items():
        d.polygon(giro(izq, ang[id_]), fill=(110, 116, 124))
        d.polygon(giro(der, ang[id_]), fill=(28, 30, 34))
    sa = s * 6
    d.polygon(giro([(-.7, -SEG), (.7, -SEG), (.7, COLA), (-.7, COLA)], sa), fill=(28, 29, 32))
    d.polygon(giro([(-2, COLA - 18), (2, COLA - 18), (2, COLA - 2), (-2, COLA - 2)], sa), fill=(28, 29, 32))
    d.ellipse([(CX - 9) * k, (CY - 9) * k, (CX + 9) * k, (CY + 9) * k], fill=(160, 164, 170), outline=(58, 61, 66))
    d.ellipse([(CX - 1.8) * k, (CY - 1.8) * k, (CX + 1.8) * k, (CY + 1.8) * k], fill=(28, 29, 32))
    capa = capa.resize((W, H), Image.LANCZOS)
    fondo = Image.new("RGBA", (W, H), (200, 194, 156, 255))
    fondo.alpha_composite(base); fondo.alpha_composite(capa)
    fondo.convert("RGB").crop((20, 290, 520, 800)).save(salida)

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
