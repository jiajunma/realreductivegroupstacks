(() => {
  'use strict';
  const query = document.getElementById('query');
  const term = new URLSearchParams(location.search).get('q');
  if (term) query.value = term;
  const hits = document.getElementById('hits');
  const count = document.getElementById('count');
  const normalize = text => text.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g, '').replace(/œ/g, 'oe').replace(/\s+/g, ' ').trim();
  const folded = entries.map(row => normalize(row.join(' ')));
  function search() {
    const q = normalize(query.value).replace(/^#/, '').trim();
    hits.replaceChildren();
    count.textContent = '';
    if (!q) return;
    const terms = q.split(' ');
    const matches = entries.filter((row, i) => terms.every(t => folded[i].includes(t)));
    function rank([tag, title]) {
      if (tag.toLowerCase() === q) return 0;
      if (tag.toLowerCase().startsWith(q)) return 1;
      return normalize(title).includes(q) ? 2 : 3;
    }
    matches.sort((a, b) => rank(a) - rank(b));
    count.textContent = matches.length + (document.documentElement.lang === 'zh'
      ? ' 项匹配' : (matches.length === 1 ? ' match' : ' matches'));
    const fragment = document.createDocumentFragment();
    for (const [tag, title, caption] of matches) {
      const item = document.createElement('li');
      const a = document.createElement('a');
      a.href = 'tag/' + tag + '.html';
      a.textContent = title;
      item.append(a, document.createElement('br'), window.rrgCaption(caption));
      fragment.append(item);
    }
    hits.append(fragment);
  }
  document.addEventListener('rrg-language', search);
  query.addEventListener('input', search);
  search();
})();
