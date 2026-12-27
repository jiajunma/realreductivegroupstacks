"""Read the same TeX bibliography links as the chapter PDF."""
from collections import defaultdict
import re
from urllib.parse import urlsplit

from check import SRC, arguments, uncomment


def read_sources(path):
    sources = defaultdict(list)
    for line, text in enumerate(uncomment(path.read_text()).splitlines(), 1):
        if not text.strip():
            continue
        start = re.match(r'\\reading\b', text)
        if not start:
            raise ValueError(f'Unknown reading command at line {line}')
        (tag, label, tex), end = arguments(text, start.end(), 3)
        url = tex.replace(r'\#', '#').replace(r'\%', '%')
        parts = urlsplit(url)
        if (text[end:].strip() or not label or not tag or parts.scheme != 'https'
                or not parts.netloc or re.search(r'[\s{}\\]', url)):
            raise ValueError(f'Invalid reading link at line {line}')
        if (label, url) in sources[tag]:
            raise ValueError(f'Duplicate reading for {tag} at line {line}')
        sources[tag].append((label,url))
    return dict(sources)


SOURCES = read_sources(SRC/'reading.tex')
