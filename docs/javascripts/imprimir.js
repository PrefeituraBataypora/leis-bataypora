// Impressão da página (Ctrl+P ou Cmd+P): sai como no site, com os avisos, os links e o texto riscado. Antes de imprimir, as
// tabelas que não cabem no papel são reduzidas, e a página sai deitada quando a redução em pé deixaria a letra pequena
// demais. No fim do texto entra o endereço da página.
(function () {
  var MM = 96 / 25.4;
  var EM_PE = 180 * MM; // A4 menos as margens de 15 mm
  var DEITADA = 267 * MM;
  var LETRA_MINIMA = 0.75; // redução menor que esta: folha deitada
  var RAIZ = 20; // letra-base do tema no papel; em telas largas ela é maior

  function desfazer() {
    document.documentElement.classList.remove("imprimindo");
    document.querySelectorAll(".so-na-impressao").forEach(function (e) {
      e.remove();
    });
    document.querySelectorAll("table[data-impressao]").forEach(function (t) {
      t.style.zoom = "";
      t.removeAttribute("data-impressao");
    });
  }

  function preparar() {
    var artigo = document.querySelector(".md-content__inner");
    if (!artigo) return;
    desfazer();
    document.documentElement.classList.add("imprimindo"); // células mais juntas, já na medição (extra.css)
    var escala = RAIZ / parseFloat(getComputedStyle(document.documentElement).fontSize);
    var medidas = [];
    artigo.querySelectorAll("table").forEach(function (t) {
      var antes = t.getAttribute("style");
      t.style.cssText += ";display:table;width:min-content;min-width:0;max-width:none";
      medidas.push([t, t.offsetWidth * escala]);
      if (antes === null) t.removeAttribute("style");
      else t.setAttribute("style", antes);
    });
    var maior = Math.max.apply(null, [0].concat(medidas.map(function (m) { return m[1]; })));
    var deitada = EM_PE / maior < LETRA_MINIMA;
    var largura = deitada ? DEITADA : EM_PE;
    medidas.forEach(function (m) {
      if (m[1] > largura) {
        m[0].style.zoom = (largura / m[1]) * 0.98;
        m[0].setAttribute("data-impressao", "");
      }
    });
    var estilo = document.createElement("style");
    estilo.className = "so-na-impressao";
    estilo.textContent = "@page { size: A4 " + (deitada ? "landscape" : "portrait") + "; margin: 15mm; }";
    document.head.appendChild(estilo);
    var fonte = document.createElement("p");
    fonte.className = "so-na-impressao fonte-impressa";
    fonte.textContent = "Fonte: " + location.href.split("#")[0] + " — impresso em " + new Date().toLocaleDateString("pt-BR") + ".";
    artigo.appendChild(fonte);
  }

  window.addEventListener("beforeprint", preparar);
  window.addEventListener("afterprint", desfazer);
})();
