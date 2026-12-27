"""Split a Blueprint reader into static tag pages without reserializing MathML."""
import os
from preview import render
from tex_source import snippets
import hashlib
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote

from lxml import html

root = Path(__file__).resolve().parent
out = root / 'docs'
tex = snippets()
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
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · 实约化群</title><link rel="stylesheet" href="{prefix}style.css"></head>
<body><nav class="top">{menu}</nav><main>{body}</main>
<footer>研究书稿 · 证明状态沿用 Blueprint，未表示 Lean 验证。 {link(prefix+'book.html','全书连读')}</footer>
{scripts}</body></html>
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
catalog = []
search = []
graph = {}
chapters = []
sections = 0
for node in doc.xpath('//span[@class="reader-scope"] | //article'):
    if node.tag == 'span':
        label = node.get('data-title')
        anchor = node.get('id')
        if node.get('data-kind') == '章':
            chapter = f'{len(chapters)+1:02}　{label}'
            chapter_id = anchor
            chapters.append(link('#'+anchor, chapter))
            catalog.append(f'<h2 id="{anchor}">{link("book.html#"+anchor, chapter)}</h2>')
            section = ''
        else:
            sections += 1
            section = label
            catalog.append(f'<h3 id="{anchor}">{link("book.html#"+anchor, section)}</h3>')
        continue
    tag = node.get('id')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', tag):
        raise ValueError(tag)
    heading = node.find('header/div')
    title = ' '.join(''.join(heading.xpath('.//text()[not(ancestor::annotation)]')).split())
    rendered = escape(title)
    if heading.xpath('.//math'):
        rendered = re.search(r'class="entry-title"[^>]*>\s*<p>(.*?)</p>', articles[tag], re.S)[1]
    caption = plain(node.find('header/p'))
    catalog.append(f'<div class="row"><code>{tag}</code><a href="tag/{tag}.html">{rendered}</a></div>')
    trail = link('../index.html#'+chapter_id, chapter)
    if section:
        trail += ' / ' + link('../book.html#'+anchor, section)
    trail += ' / ' + link('../book.html#'+tag,'在原文中阅读')
    statement, footer = articles[tag].split('<footer>')
    block = statement + proofs.get(tag, '') + '<footer>' + footer
    block = re.sub(r'href="#([^"]+)"', route, block)
    block += '<details><summary>查看 TeX 源码</summary><pre><code>'+escape(tex[tag])+'</code></pre></details>'
    files['tag/'+tag+'.html'] = page('tag/'+tag+'.html', tag+' '+title, '<nav>'+trail+'</nav>'+block)
    search.append([tag, title, caption, ' '.join([node.get('data-name'),node.get('data-source'),
                    chapter,section,plain(node.find('div')),plain(html.fromstring(proofs[tag])) if tag in proofs else ''])])
    graph[tag] = dict(title=title, chapter=chapter, section=section, source=node.get('data-source'),
                      status=caption, proof=tag in proofs)
    for field in ['prerequisites','dependents','mentions']:
        graph[tag][field] = [a[1:] for a in node.xpath(f'footer/p[@class="{field}"]/a/@href')]

edges = {(d,t) for t,g in graph.items() for d in g['prerequisites']}
if edges != {(t,d) for t,g in graph.items() for d in g['dependents']}:
    raise ValueError('inconsistent dependency links')
stats = f'{len(chapters)} 章　{sections} 节　{len(graph)} 条目　{len(proofs)} 份论证　{len(edges)} 条直接依赖'
intro = f'''<h1>实约化群的结构、特征标与表示</h1><p>{stats}</p>
<div id="search"><label for="query">按永久编号、题名、作者或证明文字检索</label>
<input type="search" id="query" placeholder="G-lie　或　Cartan" autocomplete="off">
<p id="count" role="status"></p><ol id="hits"></ol></div>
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
