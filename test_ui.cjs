// Run with Node and jsdom. Only evaluate the repository's local interface scripts.
const { JSDOM } = require('jsdom');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = file => fs.readFileSync('docs/'+file, 'utf8');
function setup(path, lang) {
  const dom = new JSDOM(read(path), {runScripts:'outside-only',url:'https://example.org/'+path});
  const {window:w} = dom;
  if (lang) w.localStorage.setItem('rrg.language',lang);
  w.eval(read('language.js'));
  return w;
}
const w = setup('index.html');
const doc = w.document;
assert.equal(doc.documentElement.lang,'en');
assert.match(doc.querySelector('h1').textContent,/Real Reductive Groups/);
w.eval(read('index-data.js')+'\n'+read('search.js'));
const q = doc.querySelector('#query');
q.value = 'G-cover';
q.dispatchEvent(new w.Event('input'));
assert.equal(doc.querySelector('#hits a').getAttribute('href'),'tag/G-cover.html');
assert.match(doc.querySelector('#hits li').textContent,/Definition/);
doc.querySelector('[data-set=zh]').click();
assert.match(doc.querySelector('#hits li').textContent,/定义/);
assert.match(doc.querySelector('h1').textContent,/实约化群/);
const t = setup('tag/G-cover.html',w.localStorage.getItem('rrg.language'));
const d = t.document;
assert.equal(d.documentElement.lang,'zh');
const original = d.querySelector('.statement p').textContent;
d.querySelector('[data-set=en]').click();
assert.match(d.querySelector('article header p').textContent,/Definition/);
assert.equal(d.querySelector('.statement p').textContent, original);
assert.match(d.querySelector('.lean a').href,/DoubleCover.lean#L17$/);
assert.match(d.querySelector('#cite code').textContent,/tag\/G-cover.html/);
assert.match(d.querySelector('footer nav').textContent,/Next/);
assert.match(d.querySelector('.top').textContent,/Bibliography/);
assert.equal(d.querySelector('details:not([id]) code').textContent.includes('指定核'),true);
console.log('Language, search, citation, Lean and TeX checks passed.');
