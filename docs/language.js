(() => {
  const storageKey = 'rrg.language';
  const labels = {
    '实约化群的结构、特征标与表示':'Structure, Characters and Representations of Real Reductive Groups',
    '实约化群':'Real Reductive Groups', '检索':'Search', '专题':'Topics', '来源索引':'Bibliography',
    '按永久编号、题名、作者或证明文字检索':'Search by tag, title, author or proof text',
    '研究书稿 · 证明状态沿用 Blueprint，未表示 Lean 验证。':'Research draft · Proof labels describe the manuscript. Lean verification is separate.',
    '全书连读':'Read the book', '在原文中阅读':'Read in context', '查看 TeX 源码':'View TeX source',
    '条目目录':'Contents', '适用边界与待核项：':'Scope and open checks. ', '来源':'Source',
    '直接前项':'Prerequisites', '用作前项的条目':'Used by', '文中引用者':'Cited by',
    '目录与检索':'Contents', '检索全书或稳定编号':'Search text or tag', '全书目录':'Contents',
    '阅读本章':'Read chapter', '专题阅读':'Reading guides', '来源定位':'Bibliography',
    '只看陈述':'Hide proofs', '显示证明':'Show proofs', '条目导航':'Tag navigation', '阅读导航':'Navigation',
    '研究书稿 · 完整证明依赖各条列明的前提。文献证明和未决问题分别标记。点击编号可取得永久链接。':'Research draft. Proofs rely on the stated hypotheses. References and open questions are marked separately. Select a tag for its permanent link.'
  };
  const metadata = {
    '定义':'Definition','定理陈述':'Theorem','比较任务':'Problem','引理':'Lemma','命题':'Proposition',
    '推论':'Corollary','例':'Example','注记':'Remark','有原文定位':'Source located','推导所得':'Derived',
    '条件命题':'Conditional','猜想':'Conjecture','原文待核':'Source pending','缺口':'Gap',
    '完整证明':'Full proof','证明草案':'Proof sketch','文献证明':'Proof by reference','仅有陈述':'Statement only',
    '拟用名':'Proposed name','上一项':'Previous','下一项':'Next'
  };
  const token = new RegExp(Object.keys(metadata).join('|'), 'g');
  const english = s => s.replace(token, key => metadata[key]);
  const root = document.documentElement;
  const updates = [];
  const bind = (obj,key,en) => {
    const zh = obj[key];
    if (en !== zh) updates.push(lang => {obj[key] = lang === 'zh' ? zh : en;});
  };
  // Localize interface nodes only. Never change prose, source code or MathML.
  for (const el of document.querySelectorAll('title,nav a,nav button,header>p,header>p a,footer,footer p,footer b,aside>h3,summary,label,main>h1,main>h1+p,#title-block-header h1,#study-guide h2,.edition-note,.statistics,#reader-contents h2,#reader-sources h2,.statement>p:last-child>strong:first-child')) {
    if (el.closest('[data-version],pre,math')) continue;
    for (const n of el.childNodes) {
      if (n.nodeType !== 3) continue;
      const s = n.data.trim();
      let en = Object.hasOwn(labels,s) ? labels[s] : s;
      if (el.matches('header>p,header>p a,aside>h3,footer p,footer nav a')) en = english(en);
      if (el.matches('title')) en = en.replace('条目目录','Contents').replace('实约化群','Real Reductive Groups');
      if (el.matches('.statistics,main>h1+p')) en = en.replace(' 章',' chapters').replace(' 节',' sections').replace(' 条目',' tags').replace(' 份论证',' proofs').replace(' 条直接依赖',' dependencies');
      if (s && en !== s) bind(n,'data',n.data.replace(s,en));
    }
  }
  for (const el of document.querySelectorAll('input[type=search]'))
    bind(el,'placeholder',el.id === 'query' ? 'G-lie or Cartan' : 'Tag, keyword or author');
  for (const el of document.querySelectorAll('nav[aria-label]')) {
    const attr = el.getAttributeNode('aria-label');
    if (labels[attr.value]) bind(attr,'value',labels[attr.value]);
  }
  function apply(lang) {
    root.lang = lang;
    for (const update of updates) update(lang);
    for (const button of document.querySelectorAll('[data-set]'))
      button.setAttribute('aria-pressed',String(button.dataset.set === lang));
    document.dispatchEvent(new Event('rrg-language'));
  }
  let lang = 'en';
  try { if (localStorage.getItem(storageKey) === 'zh') lang = 'zh'; } catch {}
  window.rrgCaption = text => root.lang === 'en' ? english(text) : text;
  for (const button of document.querySelectorAll('[data-set]')) {
    button.addEventListener('click', () => {
      lang = button.dataset.set;
      try { localStorage.setItem(storageKey,lang); } catch {}
      apply(lang);
    });
  }
  function showCitation() {
    if (location.hash === '#cite') {
      const cite = document.getElementById('cite');
      if (cite) cite.open = true;
    }
  }
  window.addEventListener('hashchange',showCitation);
  document.querySelector('a[href="#cite"]')?.addEventListener('click',() => {
    document.getElementById('cite').open = true;
  });
  showCitation();
  apply(lang);
})();
