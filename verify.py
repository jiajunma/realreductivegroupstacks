"""Check generated links and compare tag pages with the full reader."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import hashlib
from lxml import html
from preview import source_digest, SRC
from tex_source import snippets
from check import read_book
from sx_sources import SOURCES
from site_ui import LEAN, LEAN_MAP, REPO, source_url

root = Path(__file__).resolve().parent/'docs'
manifest = json.loads((root/'tags.json').read_text(encoding='utf8'))
assert source_digest(SRC) == manifest['tex_sha256']
assert hashlib.sha256((root/"book.html").read_bytes()).hexdigest() == manifest["reader_sha256"]
tags = manifest['tags']
tex = snippets()
book = read_book(SRC)
assert tags.keys() == book.entries.keys()
assert {k for k,v in tags.items() if v['proof']} == book.proofs.keys()
for tag, entry in book.entries.items():
    item = tags[tag]
    assert item['kind'] == entry.kind and item['evidence'] == entry.evidence
    assert item['proposed'] == entry.proposed and item['source'] == entry.source
    assert item['prerequisites'] == list(entry.deps)
    assert item['proof_status'] == (book.proofs[tag].status if tag in book.proofs else None)
    assert item['lean'] == [dict(name=name, url=source_url(file,line))
                            for file,line,name in LEAN_MAP.get(tag,[])]
assert tags.keys() == tex.keys()
pdf = json.loads((root/'pdf/pages.json').read_text())
assert pdf['tex_sha256'] == manifest['tex_sha256']
assert set(pdf['tags']) == set(tags)
assert pdf['layout_sha256'] == hashlib.sha256((SRC/'print.tex').read_bytes()).hexdigest()
assert {p.name for p in (root/'pdf').glob('*.pdf')} == pdf['files'].keys()
assert {p.stem for p in (root/'tag').glob('*.html')} == tags.keys()
for filename, checksum in pdf['files'].items():
    data = (root/'pdf'/filename).read_bytes()
    assert data.startswith(b'%PDF-') and hashlib.sha256(data).hexdigest() == checksum
papers = {url for refs in SOURCES.values() for _,url in refs}
assert all(urlsplit(url).scheme == 'https' for url in papers)
anchors = {}
links = []
content = {}
for path in sorted(root.rglob('*.html')):
    raw = path.read_text(encoding='utf8')
    doc = html.fromstring(raw)
    assert doc.get('lang') == 'en'
    if path.parent.name != 'lean':
        assert doc.xpath('//*[@data-set]/@data-set') == ['en','zh']
    ids = doc.xpath('//@id')
    anchors[path] = set(ids)
    assert len(anchors[path]) == len(ids), f'Duplicate anchor in {path.name}'
    for url in doc.xpath('//@href | //@src'):
        target = urlsplit(url)
        if url.startswith((LEAN,REPO+"/")) or url == REPO or url in papers:
            continue
        if target.scheme or target.netloc:
            raise ValueError(url)
        dest = (path.parent/unquote(target.path)).resolve() if target.path else path
        links.append((path,dest,unquote(target.fragment)))
    if path.parent.name in ('archive','lean'):
        continue
    if path.name == 'index.html':
        listed = doc.xpath('//div[@class="row"]/a/@href')
        assert listed == [f'tag/{tag}.html' for tag in tags]
        continue
    if path.name != 'book.html':
        archive = tags[path.stem].get('archive')
        assert doc.xpath('//div[@class="tools"]/a[starts-with(@href, "../archive/")]/@href') == (
            ['../'+archive] if archive else [])
        reading = doc.xpath('//div[@class="reading"]//a')
        assert [(a.text_content(), a.get('href')) for a in reading] == list(SOURCES.get(path.stem, ())), path
        assert tags[path.stem].get('reading', []) == [dict(label=a.text_content(), url=a.get('href')) for a in reading]
        assert doc.xpath('//div[@class="lean"]/a/@href') == [
            url if url.startswith('https:') else '../'+url for file,line,_ in LEAN_MAP.get(path.stem,[]) for url in [source_url(file,line)]]
        assert doc.xpath('string(//details[not(@id)]/pre/code)') == tex[path.stem], path
        name, local = pdf['tags'][path.stem]
        first,last = pdf['chapters'][name]
        assert 1 <= local <= last-first+1
        assert doc.xpath('//div[@class="tools"]/a[@class="pdf"]/@href') == [f'../pdf/{name}.pdf#page={local}']
        assert doc.xpath('//article/@id') == [path.stem]
        assert doc.xpath('//aside/@id') == (['proof:'+path.stem] if tags[path.stem]['proof'] else [])
    for node in doc.xpath('//article | //aside'):
        key = node.get('id')
        if node.tag == "article":
            for proof in node.xpath("./aside"):
                node.remove(proof)
        text = node.text_content()
        math = node.xpath('.//math//annotation/text()')
        content.setdefault(key,[]).append((text,math))
for path,dest,fragment in links:
    if dest.suffix == '.pdf' and dest.name in pdf['files']:
        if fragment:
            start,end = pdf['chapters'][dest.stem]
            assert fragment.startswith('page=') and 1 <= int(fragment[5:]) <= end-start+1
        continue
    if not dest.is_file() or (fragment and fragment not in anchors.get(dest,set())):
        raise ValueError((path,dest,fragment))
assert content.keys() == tags.keys() | {'proof:'+tag for tag in book.proofs}
for key, copies in content.items():
    assert len(copies)==2 and copies[0]==copies[1], key
print(len(anchors),'pages,',len(links),'links,',len(content),'matched statements and proofs')

from verify_pdf import verify_pdfs
verify_pdfs()
