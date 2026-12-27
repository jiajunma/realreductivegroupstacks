(() => {
  "use strict";
  const input = document.querySelector("#entry-query");
  const list = document.querySelector("#entry-matches");
  const count = document.querySelector("#entry-count");
  const normalize = text => text.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g, '').replace(/œ/g, 'oe').replace(/\s+/g, " ").trim();
  const toggle = document.getElementById("proof-switch");
  const setStatements = on => {
    document.body.classList.toggle("statements-only", on);
    toggle.setAttribute("aria-pressed", String(on));
    toggle.textContent = document.documentElement.lang === 'en'
      ? (on ? 'Show proofs' : 'Hide proofs') : (on ? '显示证明' : '只看陈述');
  };
  setStatements(false);
  toggle.hidden = false;
  toggle.addEventListener("click", () => setStatements(!document.body.classList.contains("statements-only")));
  const shelf = document.getElementById("shelf");
  function updateTarget() {
    const hash = location.hash.slice(1);
    if (hash.startsWith("proof:") && document.body.classList.contains("statements-only")) {
      setStatements(false);
      document.getElementById(hash)?.scrollIntoView();
    }
    if (["shelf", "reader-contents", "TOC"].includes(hash)) shelf.scrollTop = 0;
    if (!hash || !window.matchMedia("(min-width: 72rem)").matches) return;
    const id = hash.replace(/^proof:/, "");
    if (!document.getElementById(id)) return;
    const item = Array.from(shelf.querySelectorAll("a")).find(a => a.hash.slice(1) === id);
    if (!item) return;
    const previous = shelf.querySelector("[aria-current]");
    if (previous) previous.removeAttribute("aria-current");
    item.setAttribute("aria-current", "location");
    const group = item.closest("details");
    if (group) group.open = true;
    if (!input.value) shelf.scrollTop += item.getBoundingClientRect().top - shelf.getBoundingClientRect().top - 155;
  }
  window.addEventListener("hashchange", updateTarget);
  document.querySelector('#bookbar a[href="#shelf"]').addEventListener("click", () => {
    shelf.scrollTop = 0;
    input.focus({preventScroll: true});
  });
  document.addEventListener("keydown", event => {
    if (event.key === "/" && event.target !== input && !event.ctrlKey && !event.altKey && !event.metaKey) {
      event.preventDefault();
      input.focus();
      input.select();
    }
    if (event.key === "Escape" && event.target === input) {
      input.value = "";
      search();
    }
  });
  const entries = Array.from(document.querySelectorAll("article.entry"), node => {
    const id = node.id;
    const titleNode = node.querySelector(".entry-title").cloneNode(true);
    titleNode.querySelectorAll("annotation").forEach(a => a.remove());
    let chineseTitle;
    if (titleNode.querySelector('[data-version="zh"]')) {
      const chinese = titleNode.cloneNode(true);
      chinese.querySelectorAll('[data-version="en"]').forEach(el => el.remove());
      chineseTitle = chinese.textContent.trim();
      titleNode.querySelectorAll('[data-version="zh"]').forEach(el => el.remove());
    }
    const title = titleNode.textContent.trim();
    const proof = document.getElementById("proof:" + id);
    const text = normalize([id, title, chineseTitle, node.querySelector(".statement").textContent,
      node.dataset.source, node.dataset.name, node.dataset.section,
      proof ? proof.textContent : ""].join(" "));
    return { id, title, chineseTitle, text };
  });
  let scope;
  const outside = document.querySelectorAll(".reader-scope, p, ul, ol, blockquote, table, math[display=block]");
  for (const node of outside) {
    if (node.matches(".reader-scope")) {
      scope = { id: node.dataset.permalink, kind: node.dataset.kind, title: node.dataset.title,
        text: normalize([node.id, node.dataset.permalink, node.dataset.title].join(" ")) };
      entries.push(scope);
    } else if (scope && !node.closest("article, aside, nav, header, #reader-sources, #entry-search")) {
      scope.text += " " + normalize(node.textContent);
    }
  }
  function search() {
    list.replaceChildren();
    count.textContent = "";
    const query = normalize(input.value.trim().replace(/^#/, ""));
    if (!query) return;
    const terms = query.split(/\s+/);
    const hits = entries.filter(e => terms.every(term => e.text.includes(term)));
    hits.sort((a, b) => Number(normalize(b.id) === query) - Number(normalize(a.id) === query));
    const zh = document.documentElement.lang === "zh";
    count.textContent = hits.length + (zh ? " 项匹配" : (hits.length === 1 ? " match" : " matches"));
    const fragment = document.createDocumentFragment();
    for (const hit of hits) {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = "#" + hit.id;
      const kind = hit.kind ? window.rrgCaption(hit.kind) + " · " : "";
      const title = zh && hit.chineseTitle ? hit.chineseTitle : hit.title;
      a.textContent = hit.id + " · " + kind + title;
      li.append(a);
      fragment.append(li);
    }
    list.append(fragment);
  }
  document.getElementById("entry-search").hidden = false;
  document.addEventListener('rrg-language', () => {
    setStatements(document.body.classList.contains('statements-only'));
    search();
  });
  input.addEventListener("input", search);
  search();
  updateTarget();
})();
