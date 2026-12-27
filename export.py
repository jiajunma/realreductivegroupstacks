"""Split a Blueprint reader into static tag pages without reserializing MathML."""
import os
from preview import render, source_digest, symmetric_guide
from tex_source import snippets
from sx_sources import SOURCES
from check import read_book, SRC
from site_ui import CONTROL, NOTICE, LEAN_MAP, REPO, SNAPSHOTS, pair, statistics, tools, source_url, ui
import hashlib
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote

from lxml import html

root = Path(__file__).resolve().parent
out = root / 'docs'
pdf = json.loads((out/'pdf/pages.json').read_text(encoding='utf8'))
if (pdf['tex_sha256'] != source_digest(SRC) or
        pdf.get('layout_sha256') != hashlib.sha256((SRC/'print.tex').read_bytes()).hexdigest()):
    raise ValueError('Rebuild PDFs before exporting the updated manuscript')
book = read_book(SRC)
tex = snippets()
if not SOURCES.keys() <= tex.keys():
    raise ValueError("unknown tag in references")
if not LEAN_MAP.keys() <= tex.keys():
    raise ValueError("unknown tag in Lean map")
render(os.environ.get('PANDOC', 'pandoc'), out / 'book.html')
reader = (out / 'book.html').read_text(encoding='utf8')
doc = html.fromstring(reader)
digest = doc.xpath('//meta[@name="blueprint-source"]/@content')[0]
anchors = set(doc.xpath('//@id'))
if re.search(r'file://|/public/home/|/Users/|localhost:', reader):
    raise ValueError('local path in book')


def plain(node, *, title=False):
    # Keep both versions in the reader, but publish English-only search data.
    query = './/text()[not(ancestor::*[@data-version="zh"])]'
    if title:
        query += '[not(ancestor::annotation)]'
    return ' '.join(''.join(node.xpath(query)).split())


def link(url, label, *, localize=False):
    text = ui(label) if localize else escape(label)
    return f'<a href="{escape(url)}">{text}</a>'


def page(path, title, body, scripts=''):
    prefix = '../' if '/' in path else ''
    menu = link(prefix+'index.html', 'Real Reductive Groups', localize=True)
    menu += link(prefix+'index.html#search', 'Search', localize=True)
    menu += link(prefix+'book.html#study-guide', 'Topics', localize=True)
    menu += link(prefix+'book.html#reader-sources', 'Bibliography', localize=True)
    menu += link(prefix+'pdf/book.pdf', 'PDF')
    menu += f'<a href="{REPO}">GitHub</a>'+CONTROL
    if prefix:
        menu += ('<form action="../index.html#search" role="search"><input type="search" '
                 'name="q" aria-label="Search" placeholder="Tag, keyword or author"></form>')
    note = pair('Research draft. Proof labels describe the manuscript. Lean verification is separate.',
                '研究书稿。证明状态沿用 Blueprint，未表示 Lean 验证。')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Real Reductive Groups</title><link rel="stylesheet" href="{prefix}style.css"><link rel="stylesheet" href="{prefix}language.css"></head>
<body><nav class="top">{menu}</nav><main>{body}</main>
<footer>{note} {link(prefix+'book.html','Read the book',localize=True)}</footer>
<script src="{prefix}language.js"></script>{scripts}</body></html>
'''


def extract(kind, prefix):
    pattern = rf'<{kind} class="[^"]+" id="{prefix}([^"]+)".*?</{kind}>'
    parts = {m[1]: m[0] for m in re.finditer(pattern, reader, re.S)}
    if len(parts) != len(doc.xpath('//'+kind)):
        raise ValueError('reader format changed: '+kind)
    return parts


articles = extract('article', '')
proofs = extract('aside', 'proof:')
if articles.keys() != tex.keys():
    raise ValueError('TeX and rendered tag sets differ')
if not proofs.keys() <= articles.keys() or len(set(k.lower() for k in articles)) != len(articles):
    raise ValueError('orphan proof or tag collision')


def route(match):
    key = unquote(match[1])
    if key not in anchors:
        raise ValueError('missing anchor '+key)
    if key in articles:
        return f'href="{key}.html"'
    if key.startswith('proof:') and key[6:] in proofs:
        return f'href="{key[6:]}.html#{key}"'
    if key == 'reader-contents':
        return 'href="../index.html"'
    return 'href="../book.html#' + match[1] + '"'


files = {}
(out/'lean').mkdir(exist_ok=True)
snapshots = sorted((root/'source-snapshots').glob('*.lean'))
if {file.name for file in snapshots} != SNAPSHOTS:
    raise ValueError("Missing or unregistered Lean snapshot")
for path in snapshots:
    raw = path.read_bytes()
    lines = raw.decode('utf8').splitlines()
    for refs in LEAN_MAP.values():
        for file, number, name in refs:
            if path.name == file and name not in lines[number-1]:
                raise ValueError(f'Stale source link: {file}:{number} {name}')
    rows = ''.join(f'<span id="L{i}"><a href="#L{i}">{i:4}</a> {escape(line)}</span>\n'
                   for i,line in enumerate(lines,1))
    listing_digest = hashlib.sha256(raw).hexdigest()
    filename = source_url(path.name,1).split('#')[0]
    files[filename] = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{path.name} · Lean source snapshot</title><link rel="stylesheet" href="../style.css">
<style>pre span:target {{background:#ffebad}} pre span {{scroll-margin-top:5rem}}</style></head>
<body><a href="../index.html">Real Reductive Groups</a><h1>{path.name}</h1>
<p>Lean source snapshot from the upstream working tree. This listing does not certify a proof of the linked entry.</p>
<p>SHA-256 <code>{listing_digest}</code></p><pre>{rows}</pre></body></html>"""
catalog = []
search = []
graph = {}
chapters = []
# The previous Chinese text is a dated edition, never a replacement proof.
archived = set(re.findall(r'<article class="entry" id="([^"]+)"',
                         (out/'archive/book.html').read_text()))
mixed = (out/'archive/mixed.html').read_text()
chinese = set(re.search(r'<meta name="archive-chinese-tags" content="([^"]+)">', mixed)[1].split())
if not chinese <= set(re.findall(r'<article class="entry" id="([^"]+)"', mixed)):
    raise ValueError("missing Chinese archive target")
del mixed
parts = dict((slug, title) for title, slug in re.findall(
    r'\\part\{([^}]+)\}\s*\\input\{chapters/([^}]+)\}', (SRC/'content.tex').read_text()))
chapter_no = 0
sections = 0
for node in doc.xpath('//span[@class="reader-scope"] | //article'):
    if node.tag == 'span':
        label = node.get('data-title')
        anchor = node.get('id')
        if node.get('data-kind') == 'Chapter':
            chapter_no += 1
            chapter = f'{chapter_no:02} {label}'
            chapter_id = anchor
            chapter_ui = escape(chapter)
            slug = anchor.removeprefix('reader-chapter-')
            if slug in parts:
                part = escape(parts[slug])
                chapters.append(f'<h2>{part}</h2>')
                catalog.append(f'<p class="part">{part}</p>')
            first,last = pdf['chapters'][slug]
            download = f'<a class="pdf" href="pdf/{slug}.pdf" aria-label="Chapter {chapter_no} PDF">PDF</a>'
            chapters.append(f'<div><a href="#{anchor}">{chapter_ui}</a>{download}</div>')
            catalog.append(f'<h2 id="{anchor}"><a href="book.html#{anchor}">{chapter_ui}</a> {download}</h2>')
            local_section = 0
            section = ''
        else:
            sections += 1
            local_section += 1
            section = label
            number = f'{chapter_no}.{local_section}'
            catalog.append(f'<h3 id="{anchor}">{number} {link("book.html#"+anchor, section)}</h3>')
        continue
    tag = node.get('id')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', tag):
        raise ValueError(tag)
    heading = node.find('header/div')
    title = plain(heading, title=True)
    rendered = escape(title)
    if heading.xpath('.//math | .//*[@data-version]'):
        rendered = re.search(r'class="entry-title"[^>]*>\s*<p>(.*?)</p>', articles[tag], re.S)[1]
    caption = plain(node.find('header/p'))
    catalog.append(f'<div class="row"><code>{tag}</code><a href="tag/{tag}.html">{rendered}</a></div>')
    trail = link('../index.html', 'Contents', localize=True)+' / '+f'<a href="../index.html#{chapter_id}">{chapter_ui}</a>'
    if section:
        trail += ' / ' + link('../book.html#'+anchor, number+' '+section)
    trail += ' / ' + link('../book.html#'+tag, 'Read in context', localize=True)
    statement, footer = articles[tag].split('<footer>')
    refs = set(node.xpath('footer/p[@class="dependents" or @class="mentions"]/a/@href'))
    actions, citation = tools(tag, book.entries[tag], len(refs))
    neighbors = []
    for a in node.xpath('footer/nav/a[@rel]'):
        other = a.get('href')[1:]
        label = pair('← Previous','← 上一项') if a.get('rel') == 'prev' else pair('Next →','下一项 →')
        neighbors.append(f'<a href="{other}.html">{label}</a>')
    name, local_page = pdf['tags'][tag]
    assert name == slug and 1 <= local_page <= last-first+1
    pdf_link = f'pdf/{name}.pdf#page={local_page}'
    page_number = first + local_page - 1
    jump = f'<a class="pdf" href="../{pdf_link}">PDF · {pair(f"p. {page_number}", f"第 {page_number} 页")}</a>'
    if tag in chinese or tag in archived:
        edition = 'mixed' if tag in chinese else 'book'
        jump += f'<a href="../archive/{edition}.html#{tag}">'+pair('Earlier Chinese text','旧版中文原文')+'</a>'
    actions = actions[:-6] + jump + ''.join(neighbors) + '</div>'
    block = statement + proofs.get(tag, '') + '<footer id="references">' + footer
    block = block.replace('href="lean/', 'href="../lean/')
    block = block.replace('<div class="lean">','<div class="lean" id="lean">')
    block = re.sub(r'href="#([^"]+)"', route, block)
    block += citation + '<details><summary data-ui>View TeX source</summary><pre><code>'+escape(tex[tag])+'</code></pre></details>'
    files['tag/'+tag+'.html'] = page('tag/'+tag+'.html', tag+' '+title, '<nav class="trail">'+trail+'</nav>'+actions+block)
    search.append([tag, title, caption, ' '.join([node.get('data-name'),node.get('data-source'),
                    chapter,section,plain(node.find('div')),plain(html.fromstring(proofs[tag])) if tag in proofs else ''])])
    graph[tag] = dict(pdf=pdf_link, lean=[{'name':name, 'url':source_url(file,line)}
                            for file,line,name in LEAN_MAP.get(tag,[])], title=title, chapter=chapter, section=section, source=node.get('data-source'),
                      status=caption, proof=tag in proofs,
                      proof_status=book.proofs[tag].status if tag in proofs else None,
                      kind=book.entries[tag].kind, evidence=book.entries[tag].evidence,
                      proposed=book.entries[tag].proposed)
    if tag in chinese or tag in archived:
        graph[tag]['archive'] = f'archive/{edition}.html#{tag}'
    if tag in SOURCES:
        graph[tag]['reading'] = [dict(label=label, url=url) for label,url in SOURCES[tag]]
    for field in ['prerequisites','dependents','mentions']:
        graph[tag][field] = [a[1:] for a in node.xpath(f'footer/p[@class="{field}"]/a/@href')]

edges = {(d,t) for t,g in graph.items() for d in g['prerequisites']}
if edges != {(t,d) for t,g in graph.items() for d in g['dependents']}:
    raise ValueError('inconsistent dependency links')
stats = statistics(chapter_no, sections, len(graph), len(proofs), len(edges))
lean_index = ' · '.join(link('tag/'+tag+'.html#lean', tag) for tag in LEAN_MAP)
title = pair(escape(plain(doc.find('head/title'))), '实约化群的结构、特征标与表示')
guide = symmetric_guide(book.entries, reader=False)
intro = f'''<h1>{title}</h1><p>{stats}</p>{NOTICE}
<div class="editions"><a href="book.html">{pair('Read online','在线阅读')}</a><a href="archive/book.html" data-ui>Chinese archive</a>
<a href="archive/mixed.html">{pair('Previous bilingual edition','上一版中英书稿')}</a>
<a href="pdf/book.pdf">{pair("Download the book","下载全书")} · PDF · {pdf['pages']} {pair('pages','页')}</a></div>
<div id="search"><label for="query" data-ui>Search by tag, title, author or proof text</label>
<input type="search" id="query" placeholder="G-lie or Cartan" autocomplete="off">
<p id="count" role="status"></p><ol id="hits"></ol></div>
<section id="symmetric-series-guide">{guide}
<p><a href="book.html#reader-chapter-symmetric-series">{pair('Read the chapter','阅读本章')}</a>
 · <a href="pdf/symmetric-series.pdf">{pair('Chapter PDF','本章 PDF')}</a></p></section>
<details class="lean"><summary>{pair('Related Lean code','相关 Lean 代码')} · {len(LEAN_MAP)} {pair('tags','条目')}</summary><p>{lean_index}</p></details>
<nav class="chapters">{''.join(chapters)}</nav>'''
files['index.html'] = page('index.html','Contents',intro+'\n'.join(catalog),
                           '<script src="index-data.js"></script><script src="search.js"></script>')
files['index-data.js'] = 'const entries = '+json.dumps(search,ensure_ascii=False)+';\n'
files['tags.json'] = json.dumps(dict(tex_sha256=digest, reader_sha256=hashlib.sha256(reader.encode()).hexdigest(),
                                     tags=graph),ensure_ascii=False,indent=2)+'\n'
for name in ('index-data.js', 'tags.json'):
    match = re.search(r'[\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff01-\uff60\U00020000-\U000323af]', files[name])
    if match:
        raise ValueError(f'Non-English character in {name} at offset {match.start()}: {match[0]}')
(out/'tag').mkdir(exist_ok=True)
for path in (out/'tag').glob('*.html'):
    if 'tag/'+path.name not in files:
        raise ValueError('permanent tag removed: '+path.name)
for path, data in files.items():
    (out/path).write_text(data,encoding='utf8')
print(plain(html.fragment_fromstring(stats, create_parent=True)), digest)
