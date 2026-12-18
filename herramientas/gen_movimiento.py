"""Genera el reloj de la portada y lo pega en index.html,
entre los marcadores <!--MAQUINA--> y <!--/MAQUINA-->.

Está dibujado como el logo de Prix: la aguja grande de pala hace el trazo de la "P",
el aro de tinta queda abierto del lado de la aguja y la esfera es de papel envejecido.
Por la ventana del centro se ve la maquinaria (barrilete, ruedas, escape y volante),
todo en tinta, sin color. El volante late y las agujas marcan la hora real.

Uso, desde la carpeta del sitio:  python herramientas/gen_movimiento.py index.html
Para otra relojería, cambiá GRABADO y volvé a correrlo."""
import math, sys

GRABADO = "CLUB PRIX"   # va grabado en el puente del barrilete

TINTA = "#151410"
CLARO = "#ece6d1"   # papel claro de ruedas y puentes
PAPEL = "#d9d3b4"   # papel del logo
SOMBRA = "#bfb791"  # manchas del papel

def f(x): return f"{x:.2f}".rstrip("0").rstrip(".")

def polar(r, grados):
    a = math.radians(grados - 90)
    return r * math.cos(a), r * math.sin(a)

def rueda(r_ext, r_int, n):
    """Contorno de rueda dentada con dientes redondeados de reloj."""
    pts = []
    paso = 360 / n
    for i in range(n):
        a = i * paso
        pts += [(r_int, a), (r_int, a + paso * .18), (r_ext, a + paso * .3), (r_ext, a + paso * .5), (r_int, a + paso * .62), (r_int, a + paso)]
    return "M " + " L ".join(f"{f(polar(r, t)[0])},{f(polar(r, t)[1])}" for r, t in pts) + " Z"

def escape(n=15, r=15):
    pts = []
    paso = 360 / n
    for i in range(n):
        a = i * paso
        pts += [(r * .6, a), (r, a + paso * .2), (r * .88, a + paso * .32), (r * .6, a + paso)]
    return "M " + " L ".join(f"{f(polar(rr, t)[0])},{f(polar(rr, t)[1])}" for rr, t in pts) + " Z"

def calado(r1, r2, n, hueco=.72):
    """Ventanas entre los rayos de una rueda (se pintan con el color de la platina)."""
    out = []
    paso = 360 / n
    for i in range(n):
        a1 = i * paso + paso * (1 - hueco) / 2
        a2 = a1 + paso * hueco
        p = lambda r, a: f"{f(polar(r, a)[0])},{f(polar(r, a)[1])}"
        out.append(f"M {p(r1, a1)} L {p(r2, a1)} A {r2} {r2} 0 0 1 {p(r2, a2)} L {p(r1, a2)} A {r1} {r1} 0 0 0 {p(r1, a1)} Z")
    return " ".join(out)

def espiral(r0, r1, vueltas):
    pts = []
    total = int(vueltas * 48)
    for i in range(total + 1):
        t = i / total
        x, y = polar(r0 + (r1 - r0) * t, t * vueltas * 360)
        pts.append(f"{f(x)},{f(y)}")
    return "M " + " L ".join(pts)

def ruedita(id_, x, y, r, n, rayos=4):
    return f'''<g transform="translate({f(x)} {f(y)})"><g id="{id_}">
      <path d="{rueda(r, r - max(2.2, r * .09), n)}" fill="{CREMA}" stroke="{TINTA}" stroke-width="1.3"/>
      <path d="{calado(r * .26, r * .78, rayos)}" fill="{PLACA}" stroke="{TINTA}" stroke-width="1"/>
      <circle r="{f(r * .84)}" fill="none" stroke="{TINTA}" stroke-width=".6"/>
    </g></g>'''

def joya(x, y, s=1):
    return f'<g transform="translate({f(x)} {f(y)}) scale({s})"><circle r="5" fill="{CREMA}" stroke="{TINTA}" stroke-width="1.4"/><circle r="2.7" fill="{RUBI}"/></g>'

def tornillo(x, y, giro=0):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({giro})"><circle r="4.4" fill="{CREMA}" stroke="{TINTA}" stroke-width="1.3"/><path d="M -3.4,0 H 3.4" stroke="{TINTA}" stroke-width="1.6"/></g>'


CX, CY = 26, -40          # centro de la esfera
R_ARO, R_ESF = 186, 170   # aro de tinta y esfera de papel
K = 0.78                  # escala de la maquinaria dentro de la ventana

def ruedita(id_, x, y, r, n, rayos=4):
    return f"""<g transform="translate({f(x)} {f(y)})"><g id="{id_}">
      <path d="{rueda(r, r - max(2.2, r * .09), n)}" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.4"/>
      <path d="{calado(r * .26, r * .78, rayos)}" fill="{TINTA}"/>
      <circle r="{f(r * .84)}" fill="none" stroke="{TINTA}" stroke-width=".7"/>
    </g></g>"""

def joya(x, y, s=1):
    return f'<g transform="translate({f(x)} {f(y)}) scale({s})"><circle r="5.2" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.6"/><circle r="2.2" fill="{TINTA}"/></g>'

def tornillo(x, y, giro=0):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({giro})"><circle r="4.4" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.4"/><path d="M -3.4,0 H 3.4" stroke="{TINTA}" stroke-width="1.6"/></g>'

romanos = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
numeros = "".join(
    f'<text transform="translate({f(polar(142, i * 30)[0])} {f(polar(142, i * 30)[1])}) rotate({i * 30}) scale(.82 1)">{n}</text>'
    for i, n in enumerate(romanos))
puntos = "".join(
    f'<circle cx="{f(polar(160, i * 6)[0])}" cy="{f(polar(160, i * 6)[1])}" r="{1.3 if i % 5 else 0}"/>' for i in range(60))
tornillos_volante = "".join(
    f'<circle cx="{f(polar(37, i * 30)[0])}" cy="{f(polar(37, i * 30)[1])}" r="2.4" fill="{TINTA}"/>' for i in range(12))

puente_barrilete = "M -122,-22 C -116,-74 -66,-118 0,-123 C 52,-121 86,-102 100,-80 C 72,-70 52,-50 44,-28 C 22,-16 -22,-16 -44,-30 C -72,-22 -100,-14 -122,-22 Z"
puente_tren = "M 123,-30 C 96,-22 70,4 52,22 C 44,32 50,42 60,38 C 82,28 104,8 124,4 Z"
puente_escape = "M -123,8 C -104,-4 -80,-9 -64,-6 C -55,2 -55,14 -64,20 C -84,26 -104,28 -122,26 Z"
puente_volante = "M 124,40 C 100,52 64,64 30,68 C 22,70 22,80 30,81 C 66,80 100,70 122,58 Z"

# Aro de tinta como pincelada: abierto del lado de la aguja, más grueso abajo a la derecha
ax, ay = CX, CY
def arco(r, a1, a2):
    x1, y1 = polar(r, a1); x2, y2 = polar(r, a2)
    grande = 1 if (a2 - a1) % 360 > 180 else 0
    return f"M {f(ax + x1)},{f(ay + y1)} A {r} {r} 0 {grande} 1 {f(ax + x2)},{f(ay + y2)}"
R_MED = (R_ARO + R_ESF) / 2
def pincelada(t0=298, t1=592, pico=17, donde=.62, pasos=160):
    """Trazo de pincel: fino en las puntas y más grueso en `donde` (0 a 1 del recorrido)."""
    afuera, adentro = [], []
    for i in range(pasos + 1):
        u = i / pasos
        t = t0 + (t1 - t0) * u
        ancho = 1.2 + pico * math.sin(math.pi * u) ** .7 * (1 - .55 * abs(u - donde))
        afuera.append(polar(R_MED + ancho / 2, t)); adentro.append(polar(R_MED - ancho / 2, t))
    pts = afuera + adentro[::-1]
    return "M " + " L ".join(f"{f(ax + x)},{f(ay + y)}" for x, y in pts) + " Z"

# Las dos agujas grandes del logo: la vertical arma la "P" y la horizontal la cierra abajo
SX, PY = -196, 214
aguja_p = (f'<path d="M {SX - 3},{PY} L {SX - 3},-120 C {SX - 17},-136 {SX - 18},-170 {SX},-198 '
           f'C {SX + 18},-170 {SX + 17},-136 {SX + 3},-120 L {SX + 3},{PY} Z"/>'
           f'<path d="M {SX - 1.6},-196 L {SX},-236 L {SX + 1.6},-196 Z"/>'
           f'<circle cx="{SX}" cy="-118" r="6"/>')
aguja_base = (f'<path d="M {SX},{PY - 3} L 104,{PY - 3} C 120,{PY - 17} 150,{PY - 17} 172,{PY} '
              f'C 150,{PY + 17} 120,{PY + 17} 104,{PY + 3} L {SX},{PY + 3} Z"/>'
              f'<path d="M 170,{PY - 1.6} L 206,{PY} L 170,{PY + 1.6} Z"/>'
              f'<circle cx="{SX}" cy="{PY}" r="12"/><circle cx="{SX}" cy="{PY}" r="3.5" fill="{PAPEL}"/>')

svg = f"""<svg class="maquina" viewBox="-236 -250 466 486" role="img" aria-labelledby="maquina-titulo">
  <title id="maquina-titulo">Reloj dibujado como el logo de Prix, con la maquinaria a la vista: el volante late y las agujas marcan la hora de ahora</title>
  <defs>
    <radialGradient id="r-papel" cx=".46" cy=".42" r=".62">
      <stop offset="0" stop-color="#e6e1c8"/><stop offset=".7" stop-color="{PAPEL}"/><stop offset="1" stop-color="#c8c19b"/>
    </radialGradient>
    <pattern id="r-placa" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="4" height="4" fill="#cfc8a6"/><path d="M 0,0 V 4" stroke="{TINTA}" stroke-width=".8" opacity=".5"/>
    </pattern>
    <filter id="r-difuso" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
    <clipPath id="r-ventana"><circle r="125"/></clipPath>
  </defs>

  <circle cx="{ax}" cy="{ay}" r="{R_MED}" fill="url(#r-papel)"/>
  <g fill="{SOMBRA}" opacity=".28" filter="url(#r-difuso)">
    <ellipse cx="{CX - 70}" cy="{CY + 90}" rx="46" ry="30"/><ellipse cx="{CX + 96}" cy="{CY - 92}" rx="34" ry="22"/><ellipse cx="{CX + 110}" cy="{CY + 70}" rx="22" ry="30"/>
  </g>
  <path d="{pincelada()}" fill="{TINTA}"/>

  <g transform="translate({ax} {ay})">
    <g fill="{TINTA}">{puntos}</g>
    <g class="r-numeros" fill="{TINTA}" font-size="25" text-anchor="middle" dominant-baseline="central">{numeros}</g>

    <g transform="scale({K})">
      <circle r="128" fill="none" stroke="{TINTA}" stroke-width="5"/>
      <g clip-path="url(#r-ventana)">
        <circle r="125" fill="url(#r-placa)"/>
        <g transform="translate(0 -60)">
          <circle r="52" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.6"/>
          <circle r="46" fill="none" stroke="{TINTA}" stroke-width=".7"/>
        </g>
        {ruedita("m-centro", 0, 0, 38, 64)}
        {ruedita("m-tercera", 54, 32, 25, 48)}
        {ruedita("m-cuarta", -64, 2, 22, 42)}
        <g transform="translate(-58 62)"><g id="m-escape">
          <path d="{escape(15, 15)}" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.1"/>
          <circle r="3" fill="{TINTA}"/>
        </g></g>

        <path d="{puente_barrilete}" fill="{CLARO}" stroke="{TINTA}" stroke-width="3"/>
        <path d="{puente_barrilete}" fill="none" stroke="{TINTA}" stroke-width=".8" transform="translate(-4 -48) scale(.9 .88) translate(4 48)" stroke-dasharray="2 2.6"/>
        <text class="r-grabado" x="-58" y="-88" font-size="9.5" letter-spacing="2.4" fill="{TINTA}" text-anchor="middle" transform="rotate(-24 -58 -88)">{GRABADO}</text>
        <g transform="translate(0 -60)"><g id="m-trinquete">
          <path d="{rueda(40, 36.5, 60)}" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.2"/>
          <circle r="30" fill="none" stroke="{TINTA}" stroke-width=".7"/>
          <g fill="none" stroke="{TINTA}" stroke-width=".6">{"".join(f'<path d="M {f(polar(12, a)[0])},{f(polar(12, a)[1])} L {f(polar(29, a)[0])},{f(polar(29, a)[1])}"/>' for a in range(0, 360, 10))}</g>
          <circle r="12" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.4"/>
          {tornillo(0, 0, 25)}
        </g></g>

        <path d="{puente_tren}" fill="{CLARO}" stroke="{TINTA}" stroke-width="2.8"/>
        <path d="{puente_escape}" fill="{CLARO}" stroke="{TINTA}" stroke-width="2.8"/>

        <g transform="translate(-26 70) rotate(8)"><g id="m-ancora">
          <path d="M -16,-3 L 22,-3 L 22,3 L -16,3 Z M -16,-3 L -24,-11 M -16,3 L -24,11" fill="{CLARO}" stroke="{TINTA}" stroke-width="1.6" stroke-linecap="round"/>
          <circle r="2.6" fill="{TINTA}"/>
        </g></g>

        <g transform="translate(16 74)">
          <g id="m-espiral"><path d="{espiral(4, 23, 9)}" fill="none" stroke="{TINTA}" stroke-width=".9"/></g>
          <g id="m-volante">
            <circle r="37" fill="none" stroke="{TINTA}" stroke-width="6"/>
            <path d="M 0,-35 V 35 M -30.3,17.5 L 0,0 L 30.3,17.5" stroke="{TINTA}" stroke-width="3" fill="none"/>
            {tornillos_volante}
          </g>
        </g>
        <path d="{puente_volante}" fill="{CLARO}" stroke="{TINTA}" stroke-width="2.8"/>
        <circle cx="16" cy="74" r="10" fill="{CLARO}" stroke="{TINTA}" stroke-width="2"/>
        {joya(16, 74, 1.1)}
        {joya(54, 32)}{joya(-64, 2)}{joya(-58, 62, .9)}
        {tornillo(-104, -30, 30)}{tornillo(-22, -104, 70)}{tornillo(78, -92, 10)}{tornillo(112, -14, 55)}{tornillo(-104, 14, 80)}{tornillo(104, 66, 20)}
      </g>
    </g>

    <!-- Agujas de pala, como las del logo -->
    <g fill="{TINTA}" stroke="{PAPEL}" stroke-width="4" stroke-linejoin="round" paint-order="stroke">
      <g id="h-hora">
        <path d="M -3,16 L -3,-38 C -14,-48 -15,-64 0,-80 C 15,-64 14,-48 3,-38 L 3,16 Z"/><circle cy="-36" r="5"/>
        <path d="M -1.8,-78 L 0,-96 L 1.8,-78 Z"/>
        <circle cy="17" r="7.5"/>
      </g>
      <g id="h-min">
        <path d="M -2.2,26 L -2.2,-92 C -11,-100 -12,-112 0,-124 C 12,-112 11,-100 2.2,-92 L 2.2,26 Z"/><circle cy="-90" r="4"/>
        <path d="M -1.3,-122 L 0,-138 L 1.3,-122 Z"/>
        <circle cy="26" r="6.5"/>
      </g>
    </g>
    <circle r="8" fill="{TINTA}"/><circle r="2.6" fill="{PAPEL}"/>
  </g>

  <g fill="{TINTA}">{aguja_p}{aguja_base}</g>
</svg>"""

dest = sys.argv[1]
html = open(dest, encoding="utf-8").read()
inicio, fin = "<!--MAQUINA-->", "<!--/MAQUINA-->"
a, b = html.index(inicio) + len(inicio), html.index(fin)
html = html[:a] + "\n" + svg + "\n" + html[b:]
open(dest, "w", encoding="utf-8", newline="").write(html)
print("ok", len(svg))
