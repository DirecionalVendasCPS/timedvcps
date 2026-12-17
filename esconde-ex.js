// Não mostrar ex-corretores no site (pedido de 17/12/2026 18:13).
// Os números deles continuam nos totais (decisão de 15/12); só o nome/linha/cartão some da tela.
// Procura textos "Ex-corretor N" e esconde o item da lista (linha da tabela, cartão, etiqueta, opção).
(function () {
  const RE = /^\s*Ex-corretor \d+\s*$/;
  const RE_IN = /Ex-corretor \d+/;
  function item(el) {
    // sobe até o elemento que é "um item entre irmãos parecidos" (tr, li, card, pill...)
    let e = el;
    for (let i = 0; i < 8 && e && e.parentElement && e !== document.body; i++) {
      if (/^(TR|LI|OPTION)$/.test(e.tagName)) return e;
      const p = e.parentElement;
      const irmaos = [...p.children].filter(x => x !== e && x.tagName === e.tagName && x.className === e.className);
      if (irmaos.length) return e;
      e = p;
    }
    return el;
  }
  function limpa(raiz) {
    const w = document.createTreeWalker(raiz || document.body, NodeFilter.SHOW_TEXT, {
      acceptNode: n => RE_IN.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT
    });
    const alvo = [];
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      const el = n.parentElement; if (!el || el.closest("[data-ex-oculto]")) continue;
      if (RE.test(n.nodeValue) || RE.test(el.textContent)) alvo.push(item(el));
      else n.nodeValue = n.nodeValue.replace(/,?\s*Ex-corretor \d+( · \d+)?/g, "");
    }
    for (const a of alvo) {
      a.style.display = "none"; a.setAttribute("data-ex-oculto", "");
      // gráfico de barras em grade (rótulo + barra lado a lado): esconde também a barra do mesmo corretor
      if (a.parentElement && a.parentElement.classList.contains("hbar") && a.classList.contains("hn"))
        for (let s = a.nextElementSibling; s && !s.classList.contains("hn"); s = s.nextElementSibling) { s.style.display = "none"; s.setAttribute("data-ex-oculto", ""); }
    }
    document.querySelectorAll("option").forEach(o => { if (RE_IN.test(o.textContent)) o.remove(); });
  }
  let t = null;
  const roda = () => { clearTimeout(t); t = setTimeout(() => limpa(document.body), 30); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", roda); else roda();
  window.addEventListener("load", roda);
  new MutationObserver(roda).observe(document.documentElement, {childList: true, subtree: true, characterData: true});
})();
