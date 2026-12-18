/* Agujas del Omega de la portada: marcan la hora actual.
   El segundero avanza 6 pasitos por segundo, como un calibre automático de 21.600 alternancias por hora. */
(function () {
  const CX = 270.42, CY = 543.62; // centro del eje, medido en la foto
  const hora = document.getElementById("aguja-hora");
  const min = document.getElementById("aguja-min");
  const seg = document.getElementById("aguja-seg");
  if (!hora || !min || !seg) return;

  const girar = (el, grados) => el.setAttribute("transform", `rotate(${grados} ${CX} ${CY})`);
  let pedido = 0;

  function cuadro() {
    const d = new Date();
    const s = d.getSeconds(), m = d.getMinutes();
    const msMinuto = s * 1000 + d.getMilliseconds();
    girar(hora, ((d.getHours() % 12) + m / 60) * 30);
    girar(min, (m + s / 60) * 6);
    girar(seg, Math.floor(msMinuto * 6 / 1000) % 360);
    pedido = requestAnimationFrame(cuadro);
  }

  // En el celular el reloj va dentro de la presentación, después del seguro de aburrimiento;
  // en la compu vuelve a su columna, a la derecha.
  const reloj = document.querySelector(".portada-reloj");
  const ancla = document.querySelector(".seguro-portada");
  const portada = document.querySelector(".portada");
  const celular = window.matchMedia("(max-width: 900px)");
  function ubicar() {
    if (!reloj || !ancla || !portada) return;
    if (celular.matches) { if (reloj.previousElementSibling !== ancla) ancla.after(reloj); }
    else if (reloj.parentElement !== portada) portada.append(reloj);
  }
  ubicar();
  celular.addEventListener("change", ubicar);

  cuadro();
  if (reloj && "IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => {
      cancelAnimationFrame(pedido);
      if (e.isIntersecting) cuadro();
    }).observe(reloj);
  }
})();
