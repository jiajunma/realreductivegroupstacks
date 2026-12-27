"""Check generated links and compare tag pages with the full reader."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import hashlib
from lxml import html
from preview import source_digest, SRC
from tex_source import snippets
from site_ui import LEAN, LEAN_MAP, REPO, source_url

root = Path(__file__).resolve().parent/'docs'
manifest = json.loads((root/'tags.json').read_text(encoding='utf8'))
assert source_digest(SRC) == manifest['tex_sha256']
assert hashlib.sha256((root/"book.html").read_bytes()).hexdigest() == manifest["reader_sha256"]
tags = manifest['tags']
tex = snippets()
assert tags.keys() == tex.keys()
pdf = json.loads((root/'pdf/pages.json').read_text())
assert pdf['tex_sha256'] == manifest['tex_sha256']
assert set(pdf['tags']) == set(tags)
for filename, checksum in pdf['files'].items():
    data = (root/'pdf'/filename).read_bytes()
    assert data.startswith(b'%PDF-') and hashlib.sha256(data).hexdigest() == checksum
anchors = {}
links = []
content = {}
for path in sorted(root.rglob('*.html')):
    raw = path.read_text(encoding='utf8')
    doc = html.fromstring(raw)
    assert doc.get('lang') == 'en'
    if path.parent.name != 'lean':
        assert doc.xpath('//*[@data-set]/@data-set') == ['en','zh']
    anchors[path] = set(doc.xpath('//@id'))
    for url in doc.xpath('//@href | //@src'):
        target = urlsplit(url)
        if url.startswith((LEAN,REPO+"/")) or url == REPO:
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
for key, copies in content.items():
    assert len(copies)==2 and copies[0]==copies[1], key
print(len(anchors),'pages,',len(links),'links,',len(content),'matched statements and proofs')

from verify_pdf import verify_pdfs
verify_pdfs()
