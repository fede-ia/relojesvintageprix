"""Genera el reloj de la portada y lo pega en index.html,
entre los marcadores <!--MAQUINA--> y <!--/MAQUINA-->.

Es un reloj de bolsillo antiguo, con la tapa abierta y la esfera calada:
se ve la maquinaria (barrilete, tren de ruedas, escape y volante) dibujada
como un grabado a tinta, en los colores de la marca. Las agujas marcan la hora real.

Uso, desde la carpeta del sitio:  python herramientas/gen_movimiento.py index.html
Para otra relojería, cambiá GRABADO y volvé a correrlo."""
import math, sys

GRABADO = "CLUB PRIX"   # va grabado en el puente del barrilete

TINTA = "#141414"
CREMA = "#f4f2ea"
PAPEL = "#e2dccb"
RUBI = "#b3121b"
PLACA = "#24211b"  # fondo de la maquinaria: oscuro para que resalten ruedas y puentes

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

# Esfera: aro de capítulos con números romanos (IIII, como en los relojes antiguos)
romanos = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
numeros = "".join(
    f'<text transform="translate({f(polar(141, i * 30)[0])} {f(polar(141, i * 30)[1])}) rotate({i * 30})">{n}</text>'
    for i, n in enumerate(romanos))
minutos = "".join(
    (lambda a, largo, ancho: f'<path d="M {f(polar(162, a)[0])},{f(polar(162, a)[1])} L {f(polar(162 - largo, a)[0])},{f(polar(162 - largo, a)[1])}" stroke-width="{ancho}"/>')
    (i * 6, 10 if i % 5 == 0 else 5, 3 if i % 5 == 0 else 1.1) for i in range(60))
moleteado = "".join(
    f'<path d="M {f(polar(171.5, i * 2.5)[0])},{f(polar(171.5, i * 2.5)[1])} L {f(polar(181, i * 2.5)[0])},{f(polar(181, i * 2.5)[1])}"/>'
    for i in range(144))
tornillos_volante = "".join(
    f'<circle cx="{f(polar(37, i * 30)[0])}" cy="{f(polar(37, i * 30)[1])}" r="2.6" fill="{RUBI}" stroke="{CREMA}" stroke-width=".8"/>' for i in range(12))
guilloche = "".join(
    f'<ellipse cx="-222" rx="{f(36 * k)}" ry="{f(164 * k)}"/>' for k in (.86, .7, .55, .4, .26, .13))

puente_barrilete = "M -122,-22 C -116,-74 -66,-118 0,-123 C 52,-121 86,-102 100,-80 C 72,-70 52,-50 44,-28 C 22,-16 -22,-16 -44,-30 C -72,-22 -100,-14 -122,-22 Z"
puente_tren = "M 123,-30 C 96,-22 70,4 52,22 C 44,32 50,42 60,38 C 82,28 104,8 124,4 Z"
puente_escape = "M -123,8 C -104,-4 -80,-9 -64,-6 C -55,2 -55,14 -64,20 C -84,26 -104,28 -122,26 Z"
puente_volante = "M 124,40 C 100,52 64,64 30,68 C 22,70 22,80 30,81 C 66,80 100,70 122,58 Z"

svg = f'''<svg class="maquina" viewBox="-276 -272 466 462" role="img" aria-labelledby="maquina-titulo">
  <title id="maquina-titulo">Reloj de bolsillo antiguo con la tapa abierta y la esfera calada: se ve la maquinaria, con el volante latiendo, y las agujas marcan la hora de ahora</title>
  <defs>
    <pattern id="r-trama" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="4" height="4" fill="{PAPEL}"/><path d="M 0,0 V 4" stroke="{TINTA}" stroke-width=".7" opacity=".45"/>
    </pattern>
    <pattern id="r-placa" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="5" height="5" fill="{PLACA}"/><path d="M 0,0 V 5" stroke="{CREMA}" stroke-width=".6" opacity=".22"/>
    </pattern>
    <pattern id="r-trama-fina" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(-35)">
      <path d="M 0,0 V 3" stroke="{TINTA}" stroke-width=".7" opacity=".55"/>
    </pattern>
    <clipPath id="r-ventana"><circle r="125"/></clipPath>
    <clipPath id="r-tapa-sombra"><rect x="-276" y="-200" width="54" height="400"/></clipPath>
  </defs>

  <g fill="none" stroke="{TINTA}">
    <ellipse cx="0" cy="-238" rx="38" ry="29" stroke-width="8"/>
    <ellipse cx="0" cy="-238" rx="38" ry="29" stroke="{CREMA}" stroke-width="2.6"/>
  </g>
  <path d="M -13,-206 H 13 V -180 H -13 Z" fill="{CREMA}" stroke="{TINTA}" stroke-width="2.4"/>
  <rect x="-21" y="-229" width="42" height="24" rx="4" fill="{CREMA}" stroke="{TINTA}" stroke-width="2.6"/>
  <path d="{" ".join(f"M {x},-226 V -208" for x in range(-17, 18, 4))}" stroke="{TINTA}" stroke-width="1.2"/>

  <rect x="-202" y="-16" width="24" height="32" rx="5" fill="{CREMA}" stroke="{TINTA}" stroke-width="2.4"/>
  <path d="M -202,-6 H -178 M -202,6 H -178" stroke="{TINTA}" stroke-width="1.2"/>
  <ellipse cx="-222" rx="46" ry="178" fill="{CREMA}" stroke="{TINTA}" stroke-width="4"/>
  <ellipse cx="-222" rx="38" ry="166" fill="none" stroke="{TINTA}" stroke-width="1.6"/>
  <g fill="none" stroke="{TINTA}" stroke-width="1.1">{guilloche}</g>
  <ellipse cx="-222" rx="46" ry="178" fill="url(#r-trama-fina)" clip-path="url(#r-tapa-sombra)"/>

  <circle r="182" fill="{CREMA}" stroke="{TINTA}" stroke-width="6"/>
  <g stroke="{TINTA}" stroke-width="1.4">{moleteado}</g>
  <circle r="171" fill="none" stroke="{TINTA}" stroke-width="2.2"/>
  <circle r="165" fill="#f7f5ef" stroke="{TINTA}" stroke-width="1"/>
  <circle r="157" fill="none" stroke="{TINTA}" stroke-width=".8"/>
  <g stroke="{TINTA}">{minutos}</g>
  <g class="r-numeros" fill="{TINTA}" stroke="{TINTA}" stroke-width=".7" font-size="22" text-anchor="middle" dominant-baseline="central">{numeros}</g>
  <circle r="127" fill="none" stroke="{TINTA}" stroke-width="4.5"/>

  <g clip-path="url(#r-ventana)">
    <circle r="125" fill="url(#r-placa)"/>

    <g transform="translate(0 -60)">
      <circle r="52" fill="{CREMA}" stroke="{TINTA}" stroke-width="1.4"/>
      <circle r="46" fill="none" stroke="{TINTA}" stroke-width=".6"/>
    </g>
    {ruedita("m-centro", 0, 0, 38, 64)}
    {ruedita("m-tercera", 54, 32, 25, 48)}
    {ruedita("m-cuarta", -64, 2, 22, 42)}
    <g transform="translate(-58 62)"><g id="m-escape">
      <path d="{escape(15, 15)}" fill="{CREMA}" stroke="{TINTA}" stroke-width=".9"/>
      <circle r="3" fill="{TINTA}"/>
    </g></g>

    <path d="{puente_barrilete}" fill="{CREMA}" stroke="{TINTA}" stroke-width="2.8"/>
    <path d="{puente_barrilete}" fill="none" stroke="{TINTA}" stroke-width=".7" transform="translate(-4 -48) scale(.9 .88) translate(4 48)" stroke-dasharray="2 2.6"/>
    <text class="r-grabado" x="-58" y="-88" font-size="9.5" letter-spacing="2.4" fill="{TINTA}" text-anchor="middle" transform="rotate(-24 -58 -88)">{GRABADO}</text>
    <g transform="translate(0 -60)"><g id="m-trinquete">
      <path d="{rueda(40, 36.5, 60)}" fill="{CREMA}" stroke="{TINTA}" stroke-width="1"/>
      <circle r="30" fill="none" stroke="{TINTA}" stroke-width=".6"/>
      <g fill="none" stroke="{TINTA}" stroke-width=".55">{"".join(f'<path d="M {f(polar(12, a)[0])},{f(polar(12, a)[1])} L {f(polar(29, a)[0])},{f(polar(29, a)[1])}"/>' for a in range(0, 360, 10))}</g>
      <circle r="12" fill="{CREMA}" stroke="{TINTA}" stroke-width="1.2"/>
      {tornillo(0, 0, 25)}
    </g></g>

    <path d="{puente_tren}" fill="{CREMA}" stroke="{TINTA}" stroke-width="2.6"/>
    <path d="{puente_escape}" fill="{CREMA}" stroke="{TINTA}" stroke-width="2.6"/>

    <g transform="translate(-26 70) rotate(8)"><g id="m-ancora">
      <path d="M -16,-3 L 22,-3 L 22,3 L -16,3 Z M -16,-3 L -24,-11 M -16,3 L -24,11" fill="{CREMA}" stroke="{TINTA}" stroke-width="1.4" stroke-linecap="round"/>
      <circle r="2.6" fill="{RUBI}"/>
    </g></g>

    <g transform="translate(16 74)">
      <g id="m-espiral"><path d="{espiral(4, 23, 9)}" fill="none" stroke="{CREMA}" stroke-width="1"/></g>
      <g id="m-volante">
        <circle r="37" fill="none" stroke="{CREMA}" stroke-width="7"/>
        <circle r="37" fill="none" stroke="{TINTA}" stroke-width="1.4"/>
        <path d="M 0,-35 V 35 M -30.3,17.5 L 0,0 L 30.3,17.5" stroke="{CREMA}" stroke-width="3.4" fill="none"/>
        {tornillos_volante}
      </g>
    </g>
    <path d="{puente_volante}" fill="{CREMA}" stroke="{TINTA}" stroke-width="2.6"/>
    <circle cx="16" cy="74" r="10" fill="{CREMA}" stroke="{TINTA}" stroke-width="1.8"/>
    {joya(16, 74, 1.1)}
    {joya(54, 32)}{joya(-64, 2)}{joya(-58, 62, .9)}
    {tornillo(-104, -30, 30)}{tornillo(-22, -104, 70)}{tornillo(78, -92, 10)}{tornillo(112, -14, 55)}{tornillo(-104, 14, 80)}{tornillo(104, 66, 20)}
  </g>

  <g id="h-hora">
    <path d="M 0,14 V -48 M 0,-66 V -78" stroke="{CREMA}" stroke-width="7" stroke-linecap="round"/>
    <circle cy="-57" r="9" fill="none" stroke="{CREMA}" stroke-width="6"/>
    <path d="M 0,14 V -48 M 0,-66 L 0,-76" stroke="{TINTA}" stroke-width="3.6" stroke-linecap="round"/>
    <circle cy="-57" r="9" fill="none" stroke="{TINTA}" stroke-width="3"/>
    <path d="M -3.6,-76 L 0,-86 L 3.6,-76 Z" fill="{TINTA}"/>
  </g>
  <g id="h-min">
    <path d="M 0,20 V -92 M 0,-106 V -126" stroke="{CREMA}" stroke-width="6" stroke-linecap="round"/>
    <circle cy="-99" r="7" fill="none" stroke="{CREMA}" stroke-width="5.4"/>
    <path d="M 0,20 V -92 M 0,-106 V -124" stroke="{TINTA}" stroke-width="2.6" stroke-linecap="round"/>
    <circle cy="-99" r="7" fill="none" stroke="{TINTA}" stroke-width="2.4"/>
    <path d="M -2.8,-124 L 0,-136 L 2.8,-124 Z" fill="{TINTA}"/>
  </g>
  <circle r="7.5" fill="{TINTA}"/><circle r="2.4" fill="{CREMA}"/>

  <path d="M -150,-60 A 162 162 0 0 1 -70,-146" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="5" stroke-linecap="round"/>
</svg>'''

dest = sys.argv[1]
html = open(dest, encoding="utf-8").read()
inicio, fin = "<!--MAQUINA-->", "<!--/MAQUINA-->"
a, b = html.index(inicio) + len(inicio), html.index(fin)
html = html[:a] + "\n" + svg + "\n" + html[b:]
open(dest, "w", encoding="utf-8", newline="").write(html)
print("ok", len(svg))
