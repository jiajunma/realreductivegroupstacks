"""Render the checked TeX manuscript as an offline HTML/MathML reader."""
import argparse
from site_ui import CONTROL, NOTICE, bilingual_html, lean_links
from collections import defaultdict
from hashlib import sha256
from html import escape
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile

from check import BLOCK, INPUT, KINDS, PROOF, PROVABLE, SECTION, SRC, arguments, metadata, read_book, uncomment

ASSETS = Path(__file__).resolve().parent
STATES = {"complete": "完整证明", "draft": "证明草案", "reference": "文献证明"}
EVIDENCE = dict(source="有原文定位", derived="推导所得", conditional="条件命题", conjecture="猜想", unverified="原文待核", gap="缺口")
REF = re.compile(r"\\(?:auto|page|eq)?ref\{([\w:-]+)\}")
HREF = re.compile(r"\\hyperref\[([\w:-]+)\]")


def source_digest(src):
    """Bind the page to the exact TeX files used as its manuscript."""
    paths = [src / "common.tex", src / "content.tex", *sorted((src / "chapters").glob("*.tex"))]
    digest = sha256()
    for path in paths:
        data = path.read_bytes()
        digest.update(path.relative_to(src).as_posix().encode() + b"\\0")
        digest.update(len(data).to_bytes(8, "big") + data)
    return digest.hexdigest()


def link(target, caption, rel=None):
    attr = ' rel="' + rel + '"' if rel else ""
    return '<a href="#' + escape(target, quote=True) + '"' + attr + '>' + escape(caption) + '</a>'


def citation_id(source):
    return "source-" + sha256(source.encode()).hexdigest()[:20]


def link_row(label, tags, relation):
    if not tags:
        return ""
    links = "、".join(link(t, t) for t in tags)
    return '<p class="' + relation + '"><b>' + label + '</b> ' + links + '</p>'


class HtmlFragments:
    """Preserve reader structure around Pandoc's typesetting of the mathematical prose."""

    def __init__(self):
        self.parts = []

    def add(self, html):
        index = len(self.parts)
        self.parts.append(html)
        return "\n\\par BPREADERFRAGMENT" + str(index) + "END\\par\n"

    def replace(self, html):
        seen = []

        def restore(match):
            index = int(match[1])
            seen.append(index)
            return self.parts[index]

        html = re.sub(r"<p>\s*BPREADERFRAGMENT(\d+)END\s*</p>", restore, html)
        if sorted(seen) != list(range(len(self.parts))):
            raise ValueError("Pandoc did not preserve all reader markers")
        return html


def reading_guide(book):
    routes = [
        ("特征标", [("C-traceConventions", "从迹到函数"), ("C-linearDictionary", "Cartan 取值与重数"),
                        ("C-slTwoCharacterBasis", "SL₂ 的全部情形"), ("C-osborneRecovery", "同调指数")]),
        ("上同调诱导", [("Q-AqDefinition", "一维 Levi 输入"), ("Q-AqGood", "好范围"),
                       ("Q-AqFundamental", "特征标公式"), ("Q-AqCohomology", "反向分类")]),
        ("几何比较", [("Q-geoAdjoint", "右伴随"), ("Q-geometricAveraging", "几何积分"), ("Q-standardCohomology", "标准层"),
                       ("Q-partialFlagComparison", "部分旗簇"), ("Q-su21PartialCharacter", "SU(2,1) 验算")]),
        ("实 Howe 对偶", [("T-oscillator", "振子模型"), ("T-graph", "代数对应"),
                         ("T-auto", "自动连续性"), ("T-oStarSixStandard", "六维算例")]),
    ]
    items = []
    for title, route in routes:
        available = [link(tag, caption) for tag, caption in route if tag in book.entries]
        if available:
            items.append("<li><strong>" + title + "</strong><span>" + " · ".join(available) + "</span></li>")
    stats = (f"{len(book.sections)} 章　{sum(map(len, book.sections.values()))} 节　"
             f"{len(book.entries)} 条目　{len(book.proofs)} 份论证")
    return (f'<div id="study-guide"><p class="statistics">{stats}</p>'
            '<h2>专题阅读</h2><ul>' + "".join(items) + '</ul>'
            '<p class="edition-note">研究书稿 · 完整证明依赖各条列明的前提。文献证明和未决问题分别标记。'
            '点击编号可取得永久链接。</p></div>')


def render(pandoc, output):
    version = source_digest(SRC)
    book = read_book(SRC)
    entries = book.entries
    chapters = INPUT.findall(uncomment((SRC / "content.tex").read_text()))
    by_file = defaultdict(list)
    for tag, item in entries.items():
        by_file[item.file.resolve()].append(tag)
    ordinals = {}
    for chapter_number, name in enumerate(chapters, 1):
        tags = by_file[(SRC / (name + ".tex")).resolve()]
        tags.sort(key=lambda tag: entries[tag].line)
        ordinals.update((tag, f"{chapter_number}.{i}") for i, tag in enumerate(tags, 1))
    paths = [(SRC / (name + ".tex")).resolve() for name in chapters]
    ids = [tag for path in paths for tag in by_file[path]]
    positions = {tag: i for i, tag in enumerate(ids)}
    children, mentions, by_source = defaultdict(list), defaultdict(list), defaultdict(list)
    for tag in ids:
        item = entries[tag]
        by_source[item.source].append(tag)
        for dep in item.deps:
            children[dep].append(tag)
        text = item.body + (book.proofs[tag].body if tag in book.proofs else "")
        for dst in dict.fromkeys(REF.findall(text) + HREF.findall(text)):
            if dst != tag:
                mentions[dst].append(tag)
    fragments = HtmlFragments()

    def statement(match):
        kind, title, raw = match.groups()
        fields, body = metadata(raw)
        tag = fields["label"][0]
        item = entries[tag]
        i = positions[tag]
        proof = book.proofs.get(tag)
        attrs = " ".join('data-' + key + '="' + escape(value or "", quote=True) + '"'
                         for key, value in [("source", item.source), ("name", item.proposed), ("section", item.section)])
        labels = [link(tag, tag), KINDS[kind] + " " + ordinals[tag], EVIDENCE.get(item.evidence, "证据待分级")]
        if proof:
            labels.append(link("proof:" + tag, STATES[proof.status]))
        elif kind in PROVABLE:
            labels.append("仅有陈述")
        header = '<article class="entry" id="' + tag + '" ' + attrs + '><header><p>' + " · ".join(labels)
        header += '</p><div class="entry-title" role="heading" aria-level="3">'
        footer = "<footer>" + lean_links(tag) + "<p>来源 " + link(citation_id(item.source), item.source)
        footer += " · 拟用名 <code>" + escape(item.proposed) + "</code></p>"
        footer += link_row("直接前项", item.deps, "prerequisites")
        footer += link_row("用作前项的条目", children[tag], "dependents")
        footer += link_row("文中引用者", mentions[tag], "mentions")
        nav = []
        if i:
            nav.append(link(ids[i - 1], "上一项 " + ids[i - 1], "prev"))
        if i + 1 < len(ids):
            nav.append(link(ids[i + 1], "下一项 " + ids[i + 1], "next"))
        nav.extend([link("reader-contents", "条目目录"), link("reader-sources", "来源索引")])
        footer += '<nav aria-label="条目导航">' + " · ".join(nav) + "</nav></footer></article>"
        audit = r"\par \textbf{适用边界与待核项：}" + item.audit
        return (fragments.add(header) + title + fragments.add('</div></header><div class="statement">')
                + body + audit + fragments.add("</div>" + footer))

    def proofnote(match):
        tag, state, raw = match.groups()
        _, body = metadata(raw)
        header = '<aside class="proof" id="proof:' + tag + '"><h3>'
        header += STATES[state] + " · " + link(tag, tag) + "</h3>"
        return fragments.add(header) + body + fragments.add("</aside>")

    catalog = []
    macros = (SRC / "common.tex").read_text()
    macros = '\n'.join(line for line in macros.splitlines() if not line.startswith(r"\newcommand{\bilingual}"))
    macros += r"\newcommand{\bilingual}[2]{RRGSTARTEN#1RRGSWITCHZH#2RRGENDPAIR}"
    tex = [r"\documentclass{report}", macros, r"\begin{document}", r"\maketitle"]
    search = ('<section id="entry-search" hidden><label for="entry-query">检索全书或稳定编号</label> '
              '<input type="search" id="entry-query" placeholder="编号、关键词或作者" autocomplete="off"><p aria-live="polite" id="entry-count"></p>'
              '<ol id="entry-matches"></ol></section>')
    tex.append(fragments.add(""))
    for path in paths:
        text = uncomment(path.read_text())
        chapter_head = re.search(r"\\chapter\*?\s*\{", text)
        chapter_title = arguments(text, chapter_head.end() - 1, 1)[0][0]
        chapter_anchor = "reader-chapter-" + path.stem
        sections = [(0, "", chapter_anchor)]
        occurrences = defaultdict(int)

        def scope_marker(anchor, name, kind, permalink):
            attrs = ' data-kind="' + kind + '" data-title="' + escape(name, quote=True)
            attrs += '" data-permalink="' + escape(permalink, quote=True) + '"'
            return fragments.add('<span class="reader-scope" id="' + anchor + '"' + attrs + '></span>')

        def section_marker(match):
            title = match[1]
            occurrences[title] += 1
            slug = sha256(title.encode()).hexdigest()[:12]
            anchor = f"reader-section-{path.stem}-{slug}-{occurrences[title]}"
            permalink = match[2] or anchor
            line = text.count("\n", 0, match.start()) + 1
            sections.append((line, title, permalink))
            return scope_marker(anchor, title, "节", permalink) + match[0]

        text = scope_marker(chapter_anchor, chapter_title, "章", chapter_anchor) + SECTION.sub(section_marker, text)
        groups = ["<p>" + link(chapter_anchor, "阅读本章") + "</p>"]
        lists = [[] for _ in sections]
        section_index = 0
        for tag in by_file[path]:
            item = entries[tag]
            while section_index + 1 < len(sections) and sections[section_index + 1][0] <= item.line:
                section_index += 1
            lists[section_index].append("<li>" + link(tag, tag + " · " + item.title) + "</li>")
        for (_, title, anchor), items in zip(sections, lists):
            heading = "<h3>" + link(anchor, title) + "</h3>" if title else ""
            groups.append(heading + ("<ol>" + "".join(items) + "</ol>" if items else ""))
        catalog.append("<details><summary>" + escape(chapter_title) + "</summary>" + "".join(groups) + "</details>")
        text = PROOF.sub(proofnote, BLOCK.sub(statement, text))
        tex.append(REF.sub(lambda m: r"\hyperref[" + m[1] + "]{" + m[1] + "}", text))
    fragments.parts[0] = (
        '<div id="shelf">' + search +
        '<nav id="reader-contents"><span id="TOC"></span><h2>全书目录</h2>'
        + "".join(catalog) + '</nav></div>' + reading_guide(book))
    citations = []
    for source, tags in sorted(by_source.items()):
        links = "、".join(link(tag, tag) for tag in tags)
        citations.append('<dt id="' + citation_id(source) + '">' + escape(source) + "</dt><dd>" + links + "</dd>")
    tex.append(fragments.add('<section id="reader-sources"><h2>来源定位</h2><dl>' + "".join(citations) + "</dl></section>"))
    tex.append(r"\end{document}")
    # Expand legacy TeX only for Pandoc. Preserve original TeX in source views.
    document = re.sub(r"\{\\rm\s+([^{}]+)\}", r"{\\mathrm{\1}}", "\n".join(tex))
    document = document.replace(r"\varprojlim", r"\mathop{\underset{\leftarrow}{\mathrm{lim}}}")
    result = subprocess.run([pandoc, "-f", "latex", "-t", "html5", "--standalone", "--mathml", "--wrap=none",
                             "-V", "lang=zh-CN"], input=document, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, check=True, env={**os.environ, "GHCRTS": "-N1"})
    if result.stderr.strip():
        raise ValueError("Pandoc diagnostics: " + result.stderr.strip())
    if source_digest(SRC) != version:
        raise ValueError("manuscript changed during rendering; regenerate from the settled sources")
    html = bilingual_html(fragments.replace(result.stdout))
    # Use the typeset title in the contents too, without duplicating anchors.
    for tag, item in entries.items():
        if "$" not in item.title and r"\bilingual" not in item.title:
            continue
        start = html.index('<article class="entry" id="' + tag + '"')
        heading = html.index('class="entry-title"', start)
        title = html[html.index(">", heading) + 1:html.index("</div>", heading)].strip()
        title = re.sub(r"^<p>|</p>$", "", title)
        if re.search(r'<a\b|\bid="', title):
            raise ValueError("entry title cannot be nested in contents link: " + tag)
        old = link(tag, tag + " · " + item.title)
        new = '<a href="#' + tag + '">' + tag + " · " + title + "</a>"
        html = html.replace(old, new, 1)
    # Older Pandoc templates add a network-loaded shim for obsolete versions of IE.
    html = re.sub(r"<!--\[if lt IE 9\]>.*?<!\[endif\]-->", "", html, flags=re.S | re.I)
    html = html.replace("</head>", '<meta name="blueprint-source" content="' + version + '"></head>')
    html = html.replace("</head>", "<style>" + (ASSETS / "reader.css").read_text() + "</style></head>")
    toolbar = ('<nav id="bookbar" aria-label="阅读导航">'
               '<a class="wordmark" href="#title-block-header">实约化群</a>'
               '<a href="#shelf">目录与检索</a><a href="#study-guide">专题</a>'
               '<a href="#reader-sources">来源</a>'
               '<button hidden type="button" id="proof-switch" aria-pressed="false">只看陈述</button></nav>')
    toolbar = toolbar.replace('</nav>','<a href="pdf/book.pdf">PDF</a>'+CONTROL+'</nav>')
    html = html.replace('<html xmlns="http://www.w3.org/1999/xhtml" lang="zh-CN" xml:lang="zh-CN">','<html lang="en">')
    html = html.replace('<body>', '<body>'+toolbar+NOTICE)
    html = html.replace('</head>', '<style>'+(ASSETS/'docs/language.css').read_text()+'</style></head>')
    html = html.replace('</body>', '<script>'+(ASSETS/'docs/language.js').read_text()+'</script></body>')
    html = html.replace("</body>", "<script>" + (ASSETS / "reader.js").read_text() + "</script></body>")
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=output.parent, delete=False, encoding="utf-8") as f:
        temp = Path(f.name)
        try:
            f.write(html)
            f.flush()
            temp.chmod(0o644)
            temp.replace(output)
        finally:
            temp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pandoc", default="pandoc")
    parser.add_argument("--output", type=Path, default=SRC.parent / "build" / "book.html")
    config = parser.parse_args()
    render(config.pandoc, config.output)
