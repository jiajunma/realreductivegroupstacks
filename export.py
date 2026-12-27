"""Split a Blueprint reader into static tag pages without reserializing MathML."""
import os
from preview import render, source_digest
from tex_source import snippets
from check import read_book, SRC
from site_ui import CONTROL, NOTICE, LEAN_MAP, REPO, pair, tools, source_url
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
if pdf['tex_sha256'] != source_digest(SRC):
    raise ValueError('Rebuild PDFs before exporting the updated manuscript')
book = read_book(SRC)
tex = snippets()
if not LEAN_MAP.keys() <= tex.keys():
    raise ValueError("unknown tag in Lean map")
render(os.environ.get('PANDOC', 'pandoc'), out / 'book.html')
reader = (out / 'book.html').read_text(encoding='utf8')
doc = html.fromstring(reader)
digest = doc.xpath('//meta[@name="blueprint-source"]/@content')[0]
anchors = set(doc.xpath('//@id'))
if re.search(r'file://|/public/home/|/Users/|localhost:', reader):
    raise ValueError('local path in book')


def plain(node):
    return ' '.join(node.text_content().split())


def link(url, label):
    return f'<a href="{escape(url)}">{escape(label)}</a>'


def page(path, title, body, scripts=''):
    prefix = '../' if '/' in path else ''
    menu = link(prefix+'index.html', '实约化群') + link(prefix+'index.html#search', '检索')
    menu += link(prefix+'book.html#study-guide', '专题') + link(prefix+'book.html#reader-sources', '来源索引')
    menu += link(prefix+'pdf/book.pdf', 'PDF')
    menu += f'<a href="{REPO}">GitHub</a>'+CONTROL
    if prefix:
        menu += ('<form action="../index.html#search" role="search"><input type="search" '
                 'name="q" aria-label="Search / 检索" placeholder="编号、关键词或作者"></form>')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · 实约化群</title><link rel="stylesheet" href="{prefix}style.css"><link rel="stylesheet" href="{prefix}language.css"></head>
<body><nav class="top">{menu}</nav><main>{body}</main>
<footer>研究书稿 · 证明状态沿用 Blueprint，未表示 Lean 验证。 {link(prefix+'book.html','全书连读')}</footer>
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
for path in sorted((root/'source-snapshots').glob('*.lean')):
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
parts = dict((slug, title) for title, slug in re.findall(
    r'\\part\{([^}]+)\}\s*\\input\{chapters/([^}]+)\}', (SRC/'content.tex').read_text()))
chapter_no = 0
sections = 0
for node in doc.xpath('//span[@class="reader-scope"] | //article'):
    if node.tag == 'span':
        label = node.get('data-title')
        anchor = node.get('id')
        if node.get('data-kind') == '章':
            chapter_no += 1
            chapter = f'{chapter_no:02}　{label}'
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
            catalog.append(f'<h3 id="{anchor}">{number}　{link("book.html#"+anchor, section)}</h3>')
        continue
    tag = node.get('id')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', tag):
        raise ValueError(tag)
    heading = node.find('header/div')
    title = ' '.join(''.join(heading.xpath('.//text()[not(ancestor::annotation)]')).split())
    rendered = escape(title)
    if heading.xpath('.//math | .//*[@data-version]'):
        rendered = re.search(r'class="entry-title"[^>]*>\s*<p>(.*?)</p>', articles[tag], re.S)[1]
    fallback = re.search(r'[一-鿿]', title) and 'data-version' not in rendered
    if fallback:
        name = node.get('data-name')
        rendered = pair('<code>'+escape(name)+'</code> · '+rendered,rendered)
    caption = plain(node.find('header/p'))
    catalog.append(f'<div class="row"><code>{tag}</code><a href="tag/{tag}.html">{rendered}</a></div>')
    trail = link('../index.html', '条目目录')+' / '+f'<a href="../index.html#{chapter_id}">{chapter_ui}</a>'
    if section:
        trail += ' / ' + link('../book.html#'+anchor, number+' '+section)
    trail += ' / ' + link('../book.html#'+tag,'在原文中阅读')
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
    jump = f'<a class="pdf" href="../{pdf_link}">PDF · {pair("p. ", "第 ")}{first+local_page-1}</a>'
    if tag in archived:
        jump += f'<a href="../archive/book.html#{tag}">'+pair('Earlier Chinese text','旧版中文原文')+'</a>'
    actions = actions[:-6] + jump + ''.join(neighbors) + '</div>'
    block = statement + proofs.get(tag, '') + '<footer id="references">' + footer
    block = block.replace('href="lean/', 'href="../lean/')
    block = block.replace('<div class="lean">','<div class="lean" id="lean">')
    block = re.sub(r'href="#([^"]+)"', route, block)
    block += citation + '<details><summary>查看 TeX 源码</summary><pre><code>'+escape(tex[tag])+'</code></pre></details>'
    files['tag/'+tag+'.html'] = page('tag/'+tag+'.html', tag+' '+title, '<nav class="trail">'+trail+'</nav>'+actions+(NOTICE if fallback else '')+block)
    search.append([tag, title, caption, ' '.join([node.get('data-name'),node.get('data-source'),
                    chapter,section,plain(node.find('div')),plain(html.fromstring(proofs[tag])) if tag in proofs else ''])])
    graph[tag] = dict(pdf=pdf_link, lean=[{'name':name, 'url':source_url(file,line)}
                            for file,line,name in LEAN_MAP.get(tag,[])], title=title, chapter=chapter, section=section, source=node.get('data-source'),
                      status=caption, proof=tag in proofs)
    for field in ['prerequisites','dependents','mentions']:
        graph[tag][field] = [a[1:] for a in node.xpath(f'footer/p[@class="{field}"]/a/@href')]

edges = {(d,t) for t,g in graph.items() for d in g['prerequisites']}
if edges != {(t,d) for t,g in graph.items() for d in g['dependents']}:
    raise ValueError('inconsistent dependency links')
stats = f'{chapter_no} 章　{sections} 节　{len(graph)} 条目　{len(proofs)} 份论证　{len(edges)} 条直接依赖'
lean_index = ' · '.join(link('tag/'+tag+'.html#lean', tag) for tag in LEAN_MAP)
intro = f'''<h1>实约化群的结构、特征标与表示</h1><p>{stats}</p>{NOTICE}
<div class="editions"><a href="book.html">{pair('Read online','在线阅读')}</a><a href="archive/book.html">旧版中文书稿</a>
<a href="pdf/book.pdf">{pair("Download the book","下载全书")} · PDF · {pdf['pages']} {pair('pages','页')}</a></div>
<div id="search"><label for="query">按永久编号、题名、作者或证明文字检索</label>
<input type="search" id="query" placeholder="G-lie　或　Cartan" autocomplete="off">
<p id="count" role="status"></p><ol id="hits"></ol></div>
<p class="lean"><b>{pair('Related Lean code','相关 Lean 代码')}</b>　{lean_index}</p>
<nav class="chapters">{''.join(chapters)}</nav>'''
files['index.html'] = page('index.html','条目目录',intro+'\n'.join(catalog),
                           '<script src="index-data.js"></script><script src="search.js"></script>')
files['index-data.js'] = 'const entries = '+json.dumps(search,ensure_ascii=False)+';\n'
files['tags.json'] = json.dumps(dict(tex_sha256=digest, reader_sha256=hashlib.sha256(reader.encode()).hexdigest(),
                                     tags=graph),ensure_ascii=False,indent=2)+'\n'
(out/'tag').mkdir(exist_ok=True)
for path in (out/'tag').glob('*.html'):
    if 'tag/'+path.name not in files:
        raise ValueError('permanent tag removed: '+path.name)
for path, data in files.items():
    (out/path).write_text(data,encoding='utf8')
print(stats, digest)
