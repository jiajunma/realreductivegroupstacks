"""List untranslated TeX by stable tag, including text outside entries."""
import argparse
import csv
from pathlib import Path
import re
import sys
from check import SRC, BLOCK, PROOF, arguments, uncomment

HAN = re.compile(r'[\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff01-\uff60\U00020000-\U000323af]')
PAIR = re.compile(r'\\bilingual\b')


def english(text):
    pos = 0
    while match := PAIR.search(text, pos):
        yield text[pos:match.start()]
        (en, _), pos = arguments(text, match.end(), 2)
        if not en.strip():
            raise ValueError("Empty English alternative")
        yield from english(en)
    yield text[pos:]


def scan(root):
    for path in sorted(root.rglob('*.tex')):
        raw = uncomment(path.read_text(encoding='utf8'))
        raw = re.sub(r'\\newcommand\{\\bilingual\}[^\n]*', '', raw)
        fields = []
        for match in BLOCK.finditer(raw):
            tag = re.search(r'\\label\{([^}]+)\}', match[3])[1]
            fields.append((match.start(), match.end(), tag, 'entry'))
        for match in PROOF.finditer(raw):
            fields.append((match.start(), match.end(), match[1], 'proof'))
        pos = 0
        for start, end, tag, kind in sorted(fields) + [(len(raw),len(raw),'','')]:
            for a,b,key,part in [(pos,start,'','other'),(start,end,tag,kind)]:
                count = len(HAN.findall(''.join(english(raw[a:b]))))
                if count:
                    yield path.relative_to(root), raw.count('\n',0,a)+1, key, part, count
            pos = end


def rendered(docs):
    """Check the default reader and downloads, excluding optional archives."""
    import json
    from lxml import html
    import pymupdf

    tags = json.loads((docs/'tags.json').read_text())['tags']
    paths = [docs/'index.html', docs/'book.html']
    paths.extend(docs/'tag'/(tag+'.html') for tag in tags)
    paths.extend(sorted((docs/'lean').glob('*.html')))
    for path in paths:
        doc = html.fromstring(path.read_text())
        for node in doc.xpath('//*[@data-version="zh" or @data-set="zh"] | //script | //style'):
            node.drop_tree()
        text = doc.text_content() + ' '.join(doc.xpath('//@title | //@alt | //@placeholder | //@aria-label'))
        count = len(HAN.findall(text))
        if count:
            yield path.relative_to(docs), '', path.stem if path.parent.name=='tag' else '', 'html', count

    for name in ('index-data.js','tags.json'):
        count = len(HAN.findall((docs/name).read_text()))
        if count:
            yield name, '', '', 'index', count
    manifest = json.loads((docs/'pdf/pages.json').read_text())
    for name in ['book', *manifest['chapters']]:
        path = docs/'pdf'/(name+'.pdf')
        with pymupdf.open(path) as pdf:
            count = sum(len(HAN.findall(item[1])) for item in pdf.get_toc())
            if count:
                yield path.relative_to(docs), '', '', 'bookmarks', count
            for page in pdf:
                count = len(HAN.findall(page.get_text()))
                if count:
                    yield path.relative_to(docs), page.number+1, '', 'pdf', count


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=SRC)
    parser.add_argument('--docs', type=Path, help='Also inspect generated HTML and PDFs')
    args = parser.parse_args()
    root = args.root
    if not (root/'content.tex').is_file():
        parser.error('Expected a TeX source directory containing content.tex')
    rows = list(scan(root))
    if args.docs:
        rows.extend(rendered(args.docs))
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['file','line_or_page','tag','part','cjk_characters'])
    out.writerows(rows)
    print(len({r[2] for r in rows if r[2]}), 'affected tags,',
          sum(r[3]=='proof' for r in rows), 'affected proofs,',
          sum(r[3]=='other' for r in rows), 'other passages', file=sys.stderr)
    sys.exit(int(bool(rows)))
