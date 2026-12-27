const query = document.getElementById('query');
const term = new URLSearchParams(location.search).get('q');
if (term) query.value = term;
const hits = document.getElementById('hits');
const count = document.getElementById('count');
const folded = entries.map(row => row.join(' ').toLowerCase());
function search() {
  const q = query.value.trim().toLowerCase();
  hits.replaceChildren();
  count.textContent = '';
  if (!q) return;
  const terms = q.split(/\s+/);
  const matches = entries.filter((row,i) => terms.every(t => folded[i].includes(t)));
  function rank([tag,title]) {
    if (tag.toLowerCase() === q) return 0;
    if (tag.toLowerCase().startsWith(q)) return 1;
    return title.toLowerCase().includes(q) ? 2 : 3;
  }
  matches.sort((a,b) => rank(a)-rank(b));
  count.textContent = matches.length + (document.documentElement.lang === 'en' ? ' matches' : ' 项匹配');
  const fragment = document.createDocumentFragment();
  for (const [tag,title,caption] of matches) {
    const item = document.createElement('li');
    const a = document.createElement('a');
    a.href = 'tag/' + tag + '.html';
    a.textContent = title;
    item.append(a,document.createElement('br'),window.rrgCaption(caption));
    fragment.append(item);
  }
  hits.append(fragment);
}
document.addEventListener('rrg-language',search);
query.addEventListener('input',search);
search();
