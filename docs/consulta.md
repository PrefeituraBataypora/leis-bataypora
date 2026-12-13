---
title: Consulta
description: Consulta à legislação de Batayporã com filtros por tipo, número, ano, assunto, órgão e período
hide:
  - toc
  - navigation
---

# Consulta

Encontre uma norma pelo tipo, número, ano, assunto, órgão ou período. Os filtros podem ser combinados. Para procurar
dentro do texto das normas, use o campo **Pesquisar**, no topo da página.

<div id="consulta-normas" class="consulta">
<form class="consulta-filtros" role="search" aria-label="Filtros da consulta">
<label class="consulta-largo">Palavras na ementa ou no título
<input type="search" name="q" autocomplete="off" placeholder="Ex.: doação de imóvel"></label>
<label>Tipo
<select name="tipo"><option value="">Todos</option></select></label>
<label>Número
<input type="text" name="numero" autocomplete="off" placeholder="Ex.: 1234 ou 1234/2020"></label>
<label>Ano
<select name="ano"><option value="">Todos</option></select></label>
<label>Assunto
<select name="assunto"><option value="">Todos</option></select></label>
<label>Órgão
<select name="orgao"><option value="">Todos</option></select></label>
<label>De
<input type="date" name="de"></label>
<label>Até
<input type="date" name="ate"></label>
<label>Ordem
<select name="ordem">
<option value="">Mais recentes primeiro</option>
<option value="antigas">Mais antigas primeiro</option>
<option value="numero">Número</option>
</select></label>
</form>
<div class="consulta-barra">
<p class="consulta-total" role="status" aria-live="polite">Carregando a lista de normas…</p>
<button type="button" class="consulta-botao" data-acao="copiar">Copiar link da consulta</button>
<button type="button" class="consulta-botao" data-acao="limpar">Limpar filtros</button>
</div>
<ol class="consulta-lista"></ol>
<button type="button" class="consulta-botao consulta-mais" hidden>Mostrar mais</button>
<noscript>A consulta precisa do JavaScript ligado no navegador. As normas também estão nos menus do site.</noscript>
</div>

!!! info "Sobre o assunto"
    O assunto foi atribuído automaticamente, pela ementa, e serve só para facilitar a busca: uma norma pode estar em
    mais de um assunto ou faltar em algum. A consulta traz apenas as normas publicadas neste site e não informa se elas
    continuam em vigor.
