// Página Consulta: filtra a lista de normas (assets/consulta.json, gerada por scripts/consulta/gerar.py) pelos campos do
// formulário. Os filtros ficam no endereço da página, para o resultado poder ser enviado a outra pessoa.
(function () {
  var POR_VEZ = 50;
  var RAIZ = new URL("..", document.currentScript.src); // docs/ no site: o script fica em javascripts/
  var dados; // promessa com a lista, baixada só quando a página é aberta

  function simples(t) {
    return t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  }

  function carregar() {
    if (!dados) {
      dados = fetch(new URL("assets/consulta.json", RAIZ))
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          return r.json();
        })
        .then(function (d) {
          d.normas = d.normas.map(function (n) {
            return {
              link: n[0], titulo: n[1], tipo: d.tipos[n[2]], numero: n[3], ano: n[4], data: n[5], orgao: d.orgaos[n[6]],
              assuntos: n[7].map(function (i) { return d.assuntos[i]; }), ementa: n[8], busca: simples(n[1] + " " + n[8])
            };
          });
          return d;
        });
      dados.catch(function () { dados = null; });
    }
    return dados;
  }

  function opcoes(select, valores) {
    valores.forEach(function (v) { select.add(new Option(v, v)); });
  }

  function iniciar() {
    var raiz = document.getElementById("consulta-normas");
    if (!raiz || raiz.dataset.pronta) return;
    raiz.dataset.pronta = "1";
    var form = raiz.querySelector("form");
    var total = raiz.querySelector(".consulta-total");
    var lista = raiz.querySelector(".consulta-lista");
    var mais = raiz.querySelector(".consulta-mais");
    var achadas = [], mostradas = 0, espera;

    function elemento(nome, classe, texto) {
      var e = document.createElement(nome);
      if (classe) e.className = classe;
      if (texto) e.textContent = texto;
      return e;
    }

    function mostrar() {
      achadas.slice(mostradas, mostradas + POR_VEZ).forEach(function (n) {
        var li = elemento("li");
        var a = elemento("a", "consulta-titulo", n.titulo);
        a.href = new URL(n.link, RAIZ);
        li.appendChild(a);
        var data = n.data ? n.data.split("-").reverse().join("/") : String(n.ano || "");
        li.appendChild(elemento("span", "consulta-data", data));
        if (n.ementa) li.appendChild(elemento("p", "consulta-ementa", n.ementa));
        var temas = elemento("p", "consulta-temas");
        n.assuntos.forEach(function (t) {
          var b = elemento("button", "", t);
          b.type = "button";
          b.title = "Ver todas as normas deste assunto";
          b.dataset.assunto = t;
          temas.appendChild(b);
        });
        li.appendChild(temas);
        lista.appendChild(li);
      });
      mostradas = Math.min(mostradas + POR_VEZ, achadas.length);
      mais.hidden = mostradas >= achadas.length;
      if (!mais.hidden) mais.textContent = "Mostrar mais (" + (achadas.length - mostradas).toLocaleString("pt-BR") + " restantes)";
    }

    function filtrar(normas) {
      var f = {};
      new FormData(form).forEach(function (v, k) { f[k] = v.trim(); });
      var palavras = simples(f.q).split(/\s+/).filter(Boolean);
      var num = f.numero.replace(/\.(?=\d{3})/g, "").match(/^\D*0*(\d+)(?:\s*\/\s*(\d{4}|\d{2}))?/);
      var anoNum = num && num[2] ? num[2] : "";
      achadas = normas.filter(function (n) {
        return (!f.tipo || n.tipo === f.tipo) &&
          (!f.numero || (num && n.numero === +num[1] && (!anoNum || String(n.ano).slice(-anoNum.length) === anoNum))) &&
          (!f.ano || n.ano === +f.ano) &&
          (!f.assunto || n.assuntos.indexOf(f.assunto) >= 0) &&
          (!f.orgao || n.orgao === f.orgao) &&
          (!f.de || (n.data && n.data >= f.de)) &&
          (!f.ate || (n.data && n.data <= f.ate)) &&
          palavras.every(function (p) { return n.busca.indexOf(p) >= 0; });
      });
      // a lista já vem das mais recentes para as mais antigas
      if (f.ordem === "antigas") achadas.reverse();
      if (f.ordem === "numero") achadas.sort(function (a, b) { return a.numero - b.numero || a.ano - b.ano; });
      total.textContent = achadas.length === 0 ? "Nenhuma norma encontrada com esses filtros."
        : achadas.length === 1 ? "1 norma encontrada" : achadas.length.toLocaleString("pt-BR") + " normas encontradas";
      lista.textContent = "";
      mostradas = 0;
      mostrar();

      var p = new URLSearchParams();
      Object.keys(f).forEach(function (k) { if (f[k]) p.set(k, f[k]); });
      history.replaceState(history.state, "", location.pathname + (p.toString() ? "?" + p : "") + location.hash);
    }

    carregar().then(function (d) {
      var anos = {}, porAssunto = d.assuntos.slice();
      d.normas.forEach(function (n) { if (n.ano) anos[n.ano] = 1; });
      opcoes(form.elements.tipo, d.tipos);
      opcoes(form.elements.ano, Object.keys(anos).sort().reverse());
      opcoes(form.elements.assunto, porAssunto);
      opcoes(form.elements.orgao, d.orgaos.filter(Boolean));
      new URLSearchParams(location.search).forEach(function (v, k) {
        if (form.elements[k]) form.elements[k].value = v;
      });
      function aplicar() { filtrar(d.normas); }

      form.addEventListener("submit", function (e) { e.preventDefault(); aplicar(); });
      form.addEventListener("input", function (e) {
        clearTimeout(espera);
        espera = setTimeout(aplicar, e.target.matches("input[type=search], input[type=text]") ? 200 : 0);
      });
      mais.addEventListener("click", mostrar);
      raiz.addEventListener("click", function (e) {
        var b = e.target.closest("button");
        if (!b) return;
        if (b.dataset.assunto) {
          form.elements.assunto.value = b.dataset.assunto;
          aplicar();
          raiz.scrollIntoView({ block: "start" });
        } else if (b.dataset.acao === "limpar") {
          form.reset();
          aplicar();
          form.elements.q.focus();
        } else if (b.dataset.acao === "copiar") {
          navigator.clipboard.writeText(location.href).then(function () {
            b.textContent = "Link copiado";
          }, function () {
            b.textContent = "Copie o endereço no navegador";
          }).then(function () {
            setTimeout(function () { b.textContent = "Copiar link da consulta"; }, 2500);
          });
        }
      });
      aplicar();
    }).catch(function () {
      total.textContent = "Não foi possível carregar a lista de normas. Recarregue a página ou use os menus do site.";
    });
  }

  if (window.document$ && window.document$.subscribe) {
    window.document$.subscribe(iniciar);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", iniciar);
  } else {
    iniciar();
  }
})();
