/* El reloj de bolsillo de la portada.
   Volante a 2,5 Hz (18.000 alternancias por hora, la frecuencia de muchos relojes de bolsillo antiguos),
   escape que avanza en cada batida, cuarta rueda que da una vuelta por minuto
   y agujas que marcan la hora real de quien mira la página. */
{
  const $ = (id) => document.getElementById(id);
  const svg = document.querySelector(".maquina");
  const volante = $("m-volante");

  if (svg && volante) {
    const espiral = $("m-espiral");
    const escape = $("m-escape");
    const ancora = $("m-ancora");
    const cuarta = $("m-cuarta");
    const tercera = $("m-tercera");
    const centro = $("m-centro");
    const trinquete = $("m-trinquete");
    const hora = $("h-hora");
    const minuto = $("h-min");
    const HZ = 2.5;
    let visible = true;
    let pedido = 0;

    const rotar = (el, grados) => el && el.setAttribute("transform", `rotate(${grados.toFixed(2)})`);

    function agujas() {
      const d = new Date();
      const s = d.getSeconds() + d.getMilliseconds() / 1000;
      const m = d.getMinutes() + s / 60;
      const h = (d.getHours() % 12) + m / 60;
      rotar(minuto, m * 6);
      rotar(hora, h * 30);
      rotar(centro, m * 6);
      rotar(cuarta, s * 6);
      rotar(tercera, -m * 45);
      rotar(trinquete, h * 2);
    }

    function cuadro(ahora) {
      const t = ahora / 1000;
      agujas();
      const fase = Math.sin(t * HZ * 2 * Math.PI);
      rotar(volante, fase * 210);
      espiral.setAttribute("transform", `rotate(${(fase * 210).toFixed(2)}) scale(${(1 + fase * 0.04).toFixed(3)})`);
      const batidas = Math.floor(t * HZ * 2);
      rotar(escape, (batidas * 12) % 360);
      rotar(ancora, batidas % 2 ? 7 : -7);
      pedido = visible ? requestAnimationFrame(cuadro) : 0;
    }

    // Late siempre, aunque el sistema pida menos animación: es el reloj de la marca.
    // Solo descansa mientras no se ve, para no gastar batería.
    agujas();
    pedido = requestAnimationFrame(cuadro);
    new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      if (visible && !pedido) pedido = requestAnimationFrame(cuadro);
    }).observe(svg);
  }
}
