"""Build the historical bilingual reader for docs/archive/mixed.html.

Read the historical book and snapshots from the pinned Git commit. Only run
this when reconstructing the archive. Regular exports use the checked-in file.
"""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from html import unescape
from pathlib import Path
from subprocess import check_output
from urllib.parse import unquote
import re

ROOT = Path(__file__).resolve().parent
REV = "f5174dc5f3152bb3d0c6ae5bb075f4116af21a13"
REPO = "https://github.com/jiajunma/realreductivegroupstacks"
BLOB = REPO + "/blob/" + REV + "/"
BOOK_SHA256 = "71fdc61ba445f1e3f82fb87f8283ee71ae290b1d83dd14a1b5c02be72cb31856"
HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]")
ARTICLE = re.compile(r'<article class="entry" id="([A-Za-z0-9_-]+)"[^>]*>(.*?)</article>', re.S)
PROOF = re.compile(r'<aside class="proof" id="proof:([A-Za-z0-9_-]+)"><h3>.*?</h3>(.*?)</aside>', re.S)
TITLE = re.compile(r'<div class="entry-title"[^>]*>(.*?)</div>', re.S)
STATEMENT = re.compile(r'<div class="statement">(.*?)</div><footer>', re.S)
AUDIT = '<strong>适用边界与待核项：</strong>'
LEAN = re.compile(r'href="lean/([A-Za-z0-9_]+\.lean)-([0-9a-f]{16})\.html#L([0-9]+)"')
NOTICE = '<p class="notice" data-version="en">Legacy text is shown in Chinese where an English edition is unavailable.</p>'


def git(*args):
    return check_output(["git", "-C", str(ROOT), *args])


@lru_cache(None)
def read(path):
    return git("show", REV + ":" + path)


def contains_chinese(markup):
    return bool(HAN.search(unescape(re.sub(r"<[^>]+>", "", markup))))


def chinese_tags(reader):
    """Exclude generated labels, navigation, chapter metadata and Lean controls."""
    articles = dict(ARTICLE.findall(reader))
    proofs = dict(PROOF.findall(reader))
    if len(articles) != reader.count("<article") or len(proofs) != reader.count("<aside"):
        raise ValueError("Unexpected article or proof markup")
    if not proofs.keys() <= articles.keys():
        raise ValueError("Unattached proof")
    fields = {name: set() for name in ("title", "statement", "audit", "proof")}
    for tag, body in articles.items():
        title = TITLE.search(body)[1]
        statement, audit = STATEMENT.search(body)[1].split(AUDIT)
        for name, content in (("title", title), ("statement", statement),
                              ("audit", audit), ("proof", proofs.get(tag, ""))):
            if contains_chinese(content):
                fields[name].add(tag)
    tags = set.union(*fields.values())
    if not (fields["title"] == fields["statement"] == fields["audit"] == tags):
        raise ValueError("A Chinese entry has inconsistent language across its fields")
    return tags, (len(articles), len(proofs), len(tags), len(fields["proof"]))


def source_link(match):
    name, digest, line = match.groups()
    path = "source-snapshots/" + name
    data = read(path)
    if sha256(data).hexdigest()[:16] != digest or not 1 <= int(line) <= len(data.splitlines()):
        raise ValueError("Invalid Lean snapshot or line")
    return f'href="{BLOB}{path}#L{line}"'


def replace_once(reader, old, new):
    if reader.count(old) != 1:
        raise ValueError("Unexpected archived template around " + old[:60])
    return reader.replace(old, new, 1)


def build():
    original = read("docs/book.html")
    if sha256(original).hexdigest() != BOOK_SHA256:
        raise ValueError("Historical HTML checksum mismatch")
    reader = original.decode("utf8")
    mixed, counts = chinese_tags(reader)
    older, older_counts = chinese_tags(read("docs/archive/book.html").decode("utf8"))
    if counts != (1155, 1028, 514, 472) or older_counts != (796, 698, 796, 698):
        raise ValueError((counts, older_counts))
    if (len(mixed - older), len(mixed & older), len(mixed | older)) != (39, 475, 835):
        raise ValueError("Unexpected coverage of the two historical readers")
    git("cat-file", "-e", REV + ":docs/pdf/book.pdf")
    reader, links = LEAN.subn(source_link, reader)
    if links != 16:
        raise ValueError("Unexpected Lean link count")
    reader = replace_once(reader, '<a href="pdf/book.pdf">PDF</a>',
                          f'<a href="{BLOB}docs/pdf/book.pdf">PDF · 2026-12-27</a>')
    inventory = " ".join(sorted(mixed))
    reader = replace_once(reader, "</head>", f"""
<meta name="archive-chinese-tags" content="{inventory}">
<meta name="archive-site-revision" content="{REV}">
<meta name="archive-reader-sha256" content="{BOOK_SHA256}">
<style>
#archive-edition {{background:var(--pale); padding:.65rem 1rem; margin:1rem 0; line-height:1.65}}
#archive-edition p {{margin:.25rem 0}}
#bookbar .archive-current {{font-weight:650; color:#ffedb5}}
</style>
</head>""")
    reader = replace_once(reader, "<title>", "<title>Historical edition · 历史版本 · ")
    reader = replace_once(reader, NOTICE, "")
    reader = replace_once(reader, '<a href="#shelf">',
                          '<a class="archive-current" href="../book.html" lang="en">English edition</a>'
                          '<a href="#shelf">')
    reader = replace_once(reader, '<h1 class="title">实约化群的结构、特征标与表示</h1>',
                          f"""<h1 class="title">实约化群的结构、特征标与表示</h1>
<section class="notice" id="archive-edition">
<p lang="en"><strong>Historical edition · 27 December 2026.</strong>
This snapshot preserves the original Chinese and English entries. The language buttons change the interface only.
<a href="../book.html" class="archive-current">Read the current English edition</a>.</p>
<p lang="zh"><strong>历史版本 · 2026 年 12 月 27 日。</strong>本页保留当时的中英文原稿，语言按钮仅切换界面。
<a href="../book.html" class="archive-current">阅读最新英文版</a>，或<a href="book.html">查看更早的中文归档</a>。</p>
<p><a href="{REPO}/commit/{REV}">Site revision · 站点版本 <code>{REV[:12]}</code></a></p>
</section>""")
    # Archive controls must not change the language of the current edition.
    reader = replace_once(reader, "const storageKey = 'rrg.language';",
                          "const storageKey = 'rrg.archive.f5174dc5.language';")
    reader = replace_once(reader, "function updateTarget() {\n    const hash = location.hash.slice(1);",
                          """function updateTarget() {
    const hash = location.hash.slice(1);
    const target = document.getElementById(hash);
    const suffix = target?.matches('article.entry,aside.proof') ? '#' + hash : '';
    for (const link of document.querySelectorAll('a.archive-current'))
      link.href = '../book.html' + suffix;""")
    # Keep MathML, statements, annotations, proof status and anchors byte-for-byte
    # intact. In particular, do not reserialize the original reader with a DOM.
    before, after = original.decode("utf8"), reader
    if LEAN.sub(source_link, before[before.index('<div id="shelf">'):before.index('<script>')]) != \
            after[after.index('<div id="shelf">'):after.index('<script>')]:
        raise ValueError("Archived manuscript changed")
    markup = reader[:reader.index("<script>")]
    ids = Counter(re.findall(r'\bid="([^"]+)"', markup))
    if max(ids.values()) != 1:
        raise ValueError("Duplicate anchors")
    for url in re.findall(r'(?:href|src)="([^"]+)"', markup):
        if url.startswith("#"):
            if unquote(url[1:]) not in ids:
                raise ValueError("Dangling fragment " + url)
        elif not (url in {"book.html", "../book.html"} or
                  url.startswith((BLOB, REPO + "/commit/" + REV)) or
                  re.match(r'https://github\.com/jiajunma/realreductivegroups/blob/[a-f0-9]{40}/', url)):
            raise ValueError("Unpinned historical asset " + url)
    if '<html lang="en">' not in reader or re.findall(r'data-set="(.*?)"', reader) != ["en", "zh"]:
        raise ValueError("Missing language controls")
    output = reader.encode("utf8")
    (ROOT / "docs" / "archive" / "mixed.html").write_bytes(output)
    print(f"Historical book: {counts[0]} entries, {counts[1]} proofs, "
          f"{counts[2]} entries with Chinese text, {counts[3]} Chinese proofs")
    print(f"Chinese archives: {len(mixed | older)} distinct tags, {len(mixed - older)} additions")
    print(f"{len(ids)} anchors, {links} Lean listing links pinned to the source snapshots")
    print(f"mixed.html  {len(output)} bytes  sha256={sha256(output).hexdigest()}")


if __name__ == "__main__":
    build()
