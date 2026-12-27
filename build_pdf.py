"""Compile the TeX book, extract chapter PDFs and record tag page numbers."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

import pymupdf as pdf

from check import SRC, read_book
from preview import source_digest
from site_ui import SITE

OUT = SRC.parent/'docs'/'pdf'


def compile_book(work):
    env = dict(os.environ, TEXINPUTS=str(SRC)+os.pathsep+os.getenv('TEXINPUTS', ''),
               SOURCE_DATE_EPOCH='1798387809', FORCE_SOURCE_DATE='1')
    runs = ['xelatex', '-no-shell-escape', '-no-pdf', '-interaction=nonstopmode',
            '-halt-on-error', 'print.tex']
    for i in range(3):
        with (work/f'pass{i+1}.log').open('w') as log:
            subprocess.run(runs, check=True, cwd=work, env=env, stdout=log, stderr=subprocess.STDOUT)
    subprocess.run(['xdvipdfmx','-q','-o','print.pdf','print.xdv'], cwd=work, env=env, check=True)


def split_chapter(book, toc, start, end, path):
    # PDF indices are zero-based. Bookmark and URL page numbers start at one.
    chapter = pdf.open()
    chapter.insert_pdf(book, from_page=start, to_page=end-1, links=False)
    chapter.set_toc([[level, title, page-start] for level,title,page in toc if start < page <= end])
    chapter.set_metadata({'title':chapter.get_toc()[0][1], 'author':'Real Reductive Groups Project'})
    for i in range(start,end):
        for link in book[i].get_links():
            item = {'from':link['from']}
            dest = link.get('page',-1)
            if link['kind'] == pdf.LINK_URI:
                item.update(kind=pdf.LINK_URI, uri=link['uri'])
            elif start <= dest < end:
                point = link.get('to',pdf.Point(0,0))
                if link['kind'] == pdf.LINK_NAMED:
                    point = pdf.Point(point.x, book[dest].rect.height-point.y)
                item.update(kind=pdf.LINK_GOTO, page=dest-start, to=point)
            elif 0 <= dest < len(book):
                item.update(kind=pdf.LINK_URI, uri=SITE+f'pdf/book.pdf#page={dest+1}')
            else:
                raise ValueError(f'Unresolved link on page {i+1}: {link}')
            chapter[i-start].insert_link(item)
    chapter.save(path, garbage=3, deflate=True, no_new_id=True)
    chapter.close()


def package(work, digest, layout):
    log = (work/'print.log').read_text()
    if re.search(r'Missing character:|undefined references|multiply defined|Rerun to get', log):
        raise ValueError('Check missing glyphs and unresolved references in print.log')
    aux = (work/'print.aux').read_text()
    pages = {tag:int(page) for tag,page in re.findall(r'\\newlabel\{([^}]+)\}\{\{[^{}]*\}\{(\d+)\}',aux)}
    data = read_book(SRC)
    book = pdf.open(work/'print.pdf')
    toc = book.get_toc()
    starts = [p-1 for level,_,p in toc if level==1] + [len(book)]
    assert len(starts)==len(data.sections)+1 and starts == sorted(set(starts)), starts
    if digest != source_digest(SRC) or layout != layout_digest():
        raise ValueError('TeX or layout changed during compilation')
    manifest = dict(tex_sha256=digest, layout_sha256=layout, pages=len(book), chapters={}, tags={})
    OUT.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        tmp = Path(tmp)
        shutil.copyfile(work/'print.pdf',tmp/'book.pdf')
        for file,start,end in zip(data.sections,starts,starts[1:]):
            name = file.stem
            split_chapter(book,toc,start,end,tmp/(name+'.pdf'))
            manifest['chapters'][name] = [start+1,end]
            for tag,entry in data.entries.items():
                if entry.file == file:
                    assert start < pages[tag] <= end, tag
                    manifest['tags'][tag] = [name,pages[tag]-start]
                    if tag in data.proofs:
                        assert 'proof:'+tag in pages, tag
        assert len(manifest['tags'])==len(data.entries)
        manifest['files'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(tmp.glob('*.pdf'))}
        (tmp/'pages.json').write_text(json.dumps(manifest,indent=2)+'\n')
        for path in tmp.iterdir():
            path.replace(OUT/path.name)
    print(len(book),'pages,',len(data.sections),'chapters,',len(data.entries),'entry destinations')


def layout_digest():
    return hashlib.sha256((SRC/'print.tex').read_bytes()).hexdigest()


if __name__ == '__main__':
    work = SRC.parent/'.work'/'pdf'
    work.mkdir(parents=True,exist_ok=True)
    digest, layout = source_digest(SRC), layout_digest()
    compile_book(work)
    package(work, digest, layout)
