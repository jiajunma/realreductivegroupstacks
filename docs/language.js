(() => {
  'use strict';
  const storageKey = 'rrg.language';
  const root = document.documentElement;
  // Only generated interface labels belong here. The manuscript is supplied by TeX.
  const labels = {
    'Real Reductive Groups': '实约化群',
    'Search': '检索', 'Topics': '专题', 'Bibliography': '来源索引',
    'Contents': '目录', 'Chinese archive': '旧版中文书稿', 'Language': '语言',
    'Search by tag, title, author or proof text': '按永久编号、题名、作者或证明文字检索',
    'Search text or tag': '检索全书或稳定编号', 'G-lie or Cartan': 'G-lie 或 Cartan',
    'Tag, keyword or author': '编号、关键词或作者', 'Read the book': '全书连读',
    'Read in context': '在原文中阅读', 'Read chapter': '阅读本章', 'View TeX source': '查看 TeX 源码',
    'Navigation': '阅读导航', 'Tag navigation': '条目导航',
    'Scope and open checks.': '适用边界与待核项。', 'Source': '来源', 'Proposed name': '拟用名',
    'Prerequisites': '直接前项', 'Used by': '用作前项的条目', 'Cited by': '文中引用者',
    'Chapter': '章', 'Section': '节', 'Previous': '上一项', 'Next': '下一项',
    'Definition': '定义', 'Theorem': '定理陈述', 'Problem': '比较任务', 'Lemma': '引理',
    'Proposition': '命题', 'Corollary': '推论', 'Example': '例', 'Remark': '注记',
    'Source located': '有原文定位', 'Derived': '推导所得', 'Conditional': '条件命题',
    'Conjecture': '猜想', 'Source pending': '原文待核', 'Gap': '缺口', 'Evidence pending': '证据待分级',
    'Full proof': '完整证明', 'Proof sketch': '证明草案', 'Proof by reference': '文献证明',
    'Statement only': '仅有陈述'
  };
  function chinese(en) {
    if (Object.hasOwn(labels, en)) return labels[en];
    const nav = /^(Previous|Next) (\S+)$/.exec(en);
    if (nav) return labels[nav[1]] + ' ' + nav[2];
    const pdf = /^Chapter (\d+) PDF$/.exec(en);
    if (pdf) return '第 ' + pdf[1] + ' 章 PDF';
    return en;
  }

  // The index contains English captions, e.g. "G-cover · Definition 4.3 · Derived".
  // Leave permanent tags and ordinals untouched in both languages.
  window.rrgCaption = text => {
    if (root.lang !== 'zh') return text;
    const fields = text.split(' · ');
    if (fields.length === 1) return chinese(text);
    return fields.map((field, index) => {
      if (!index) return field;
      const kind = /^(\w+) (\d+\.\d+)$/.exec(field);
      return kind ? chinese(kind[1]) + ' ' + kind[2] : chinese(field);
    }).join(' · ');
  };

  const updates = [];
  function bind(obj, key, zh = chinese(obj[key])) {
    const en = obj[key];
    if (zh === en) return;
    updates.push(lang => {
      const value = lang === 'zh' ? zh : en;
      if (obj[key] !== value) obj[key] = value;
    });
  }
  for (const el of document.querySelectorAll('[data-ui]')) bind(el, 'textContent');
  for (const el of document.querySelectorAll('.statement > p:last-child > strong:first-child')) {
    if (el.textContent === 'Scope and open checks.') bind(el, 'textContent');
  }
  for (const attr of ['aria-label', 'placeholder']) {
    for (const el of document.querySelectorAll('[' + attr + ']')) bind(el.getAttributeNode(attr), 'value');
  }
  const title = document.querySelector('title');
  if (title) {
    const home = 'Contents · Real Reductive Groups';
    const zh = title.textContent === home ? '目录 · 实约化群'
      : title.textContent.replace(/ · Real Reductive Groups$/, ' · 实约化群');
    bind(title, 'textContent', zh);
  }

  function apply(lang) {
    root.lang = lang;
    for (const update of updates) update(lang);
    for (const button of document.querySelectorAll('[data-set]'))
      button.setAttribute('aria-pressed', String(button.dataset.set === lang));
    document.dispatchEvent(new Event('rrg-language'));
  }
  let lang = 'en';
  try { if (localStorage.getItem(storageKey) === 'zh') lang = 'zh'; } catch {}
  for (const button of document.querySelectorAll('[data-set]')) {
    button.addEventListener('click', () => {
      lang = button.dataset.set;
      try { localStorage.setItem(storageKey, lang); } catch {}
      apply(lang);
    });
  }
  const cite = document.getElementById('cite');
  if (cite) {
    const showCitation = () => { if (location.hash === '#cite') cite.open = true; };
    window.addEventListener('hashchange', showCitation);
    document.querySelector('a[href="#cite"]')?.addEventListener('click', () => { cite.open = true; });
    showCitation();
  }
  apply(lang);
})();
