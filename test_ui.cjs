// Run with Node and jsdom. Evaluate only the repository's local interface scripts.
const { JSDOM } = require('jsdom');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = file => fs.readFileSync('docs/' + file, 'utf8');
const cjk = /[\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff01-\uff60\u{20000}-\u{323af}]/u;
const series = ['SX-rank', 'SX-boundary', 'SX-classification', 'SX-hyperboloidSpectrum', 'SX-dkks'];

function assertEnglish(doc) {
  // Check the static edition before any interface script runs.
  assert.equal(doc.documentElement.lang, 'en');
  assert.equal(doc.querySelector('[data-set=en]').getAttribute('aria-pressed'), 'true');
  const copy = doc.documentElement.cloneNode(true);
  for (const el of copy.querySelectorAll('[data-set=zh],[data-version=zh],script,style')) el.remove();
  assert.doesNotMatch(copy.textContent, cjk);
  for (const el of copy.querySelectorAll('[aria-label],[placeholder],[title],[alt]')) {
    for (const name of ['aria-label', 'placeholder', 'title', 'alt'])
      assert.doesNotMatch(el.getAttribute(name) || '', cjk);
  }
}
function setup(path, lang) {
  const dom = new JSDOM(read(path), {runScripts: 'outside-only', url: 'https://example.org/' + path});
  const {window: w} = dom;
  assertEnglish(w.document);
  if (lang) w.localStorage.setItem('rrg.language', lang);
  w.eval(read('language.js'));
  return w;
}
const w = setup('index.html');
const doc = w.document;
assert.match(doc.querySelector('h1 [data-version=en]').textContent, /Real Reductive Groups/);
assert.match(doc.querySelector('.top').textContent, /Bibliography/);
assert.match(doc.querySelector('label[for=query]').textContent, /Search by tag/);
assert.match(doc.querySelector('.editions a[href="archive/book.html"]').textContent, /Chinese archive/);
assert.match(doc.querySelector('.editions a[href="pdf/book.pdf"]').textContent, /Download/);
const pages = JSON.parse(read('pdf/pages.json'));
const chapterPdfs = Array.from(doc.querySelectorAll('.chapters a.pdf'), el => el.getAttribute('href'));
assert.ok(chapterPdfs.length > 0);
assert.deepEqual(chapterPdfs.sort(), Object.keys(pages.chapters).map(slug => 'pdf/' + slug + '.pdf').sort());
const route = Array.from(doc.querySelectorAll('#symmetric-series-guide > span a'), el => el.getAttribute('href'));
assert.deepEqual(route, series.map(tag => 'tag/' + tag + '.html'));

const data = read('index-data.js');
assert.doesNotMatch(data, cjk);
assert.doesNotMatch(read('tags.json'), cjk);
w.eval(data + '\n' + read('search.js'));
const q = doc.querySelector('#query');
function search(value) {
  q.value = value;
  q.dispatchEvent(new w.Event('input'));
}
search('#SX-hyperboloidSpectrum');
assert.equal(doc.querySelector('#hits a').getAttribute('href'), 'tag/SX-hyperboloidSpectrum.html');
search('G-cover');
assert.equal(doc.querySelector('#hits a').getAttribute('href'), 'tag/G-cover.html');
assert.match(doc.querySelector('#hits li').textContent, /Definition/);
assert.match(doc.querySelector('#count').textContent, /match/);
doc.querySelector('[data-set=zh]').click();
assert.equal(doc.documentElement.lang, 'zh');
assert.equal(doc.querySelector('[data-set=zh]').getAttribute('aria-pressed'), 'true');
assert.match(doc.querySelector('#hits li').textContent, /定义/);
assert.match(doc.querySelector('.top').textContent, /实约化群/);
assert.match(doc.querySelector('label[for=query]').textContent, /检索/);
assert.match(q.placeholder, /或/);
const t = setup('tag/G-cover.html', w.localStorage.getItem('rrg.language'));
const d = t.document;
assert.equal(d.documentElement.lang, 'zh');
assert.match(d.querySelector('article header p').textContent, /定义/);
assert.match(d.querySelector('input').getAttribute('aria-label'), /检索/);
const original = d.querySelector('.statement p').textContent;
d.querySelector('[data-set=en]').click();
assertEnglish(d);
assert.match(d.querySelector('article header p').textContent, /Definition/);
assert.equal(d.querySelector('.statement p').textContent, original);
assert.match(d.querySelector('.statement').textContent, /Scope and open checks/);
assert.match(d.querySelector('.lean a[href*="DoubleCover.lean"]').href, /DoubleCover.lean#L17$/);
assert.match(d.querySelector('#cite code').textContent, /tag\/G-cover.html/);
d.querySelector('a[href="#cite"]').click();
assert.equal(d.querySelector('#cite').open, true);
assert.match(d.querySelector('footer nav').textContent, /Next/);
assert.match(d.querySelector('.top').textContent, /Bibliography/);
assert.equal(d.querySelector('input').getAttribute('aria-label'), 'Search');
assert.equal(d.querySelector('details:not([id]) code').textContent.includes('\\label{G-cover}'), true);
assert.ok(d.querySelector('a[href^="../archive/"][href$="#G-cover"]'));
const sx = setup('tag/SX-rank.html').document;
assert.match(sx.querySelector('.reading a').href, /edha\.pdf#page=9$/);
assert.ok(doc.querySelector('a[href="archive/mixed.html"]'));
assert.ok(doc.querySelector('#symmetric-series-guide a[href="pdf/symmetric-series.pdf"]'));
search('Delorme Knop Krotz');
assert.ok(doc.querySelector('#hits a[href="tag/SX-dkks.html"]'));
search('Oshima Matsuki');
assert.ok(doc.querySelector('#hits a[href="tag/SX-rank.html"]'));
const [chapter, local] = pages.tags['G-cover'];
assert.equal(d.querySelector('.tools a.pdf').getAttribute('href'), '../pdf/' + chapter + '.pdf#page=' + local);
console.log('English HTML, language switching, symmetric spaces, search, archive, PDF, citation, Lean and TeX checks passed.');
