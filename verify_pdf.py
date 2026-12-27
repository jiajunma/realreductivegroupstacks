"""Compare the PDF destinations, links and text of both editions."""
from pathlib import Path
import json
import pymupdf
from site_ui import SITE


def verify_pdfs():
    root = Path(__file__).resolve().parent/'docs'/'pdf'
    data = json.loads((root/'pages.json').read_text())
    book = pymupdf.open(root/'book.pdf')
    assert len(book) == data['pages']
    expected = {SITE+'tag/'+tag+'.html' for tag in data['tags']}
    found = set()
    for name,(first,last) in data['chapters'].items():
        chapter = pymupdf.open(root/(name+'.pdf'))
        assert len(chapter) == last-first+1
        assert chapter.get_toc()[0][2] == 1
        for offset,page in enumerate(chapter):
            original = book[first-1+offset]
            assert page.get_text() == original.get_text(), (name,offset)
            links = page.get_links()
            assert len(links) == len(original.get_links()), (name,offset)
            for link in links:
                uri = link.get('uri','')
                if uri.startswith(SITE+'tag/'):
                    assert uri in expected, uri
                    found.add(uri)
                elif uri.startswith(SITE+'pdf/book.pdf#page='):
                    assert 1 <= int(uri.rsplit('=',1)[-1]) <= len(book)
                elif not uri:
                    assert 0 <= link['page'] < len(chapter)
                else:
                    assert uri == SITE, uri
        chapter.close()
    assert expected == found, sorted(expected-found)
    assert all(0 <= link['page'] < len(book) for page in book for link in page.get_links() if not link.get('uri'))
    print(len(book),'book pages,',len(data['chapters']),'matching chapter PDFs,',len(found),'return links')
    book.close()


if __name__ == '__main__':
    verify_pdfs()
