"""Validate rendered local links/assets and lazy experiment mounts."""
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote
ROOT=Path(__file__).resolve().parents[1]/'_site'
errors=[]
class Check(HTMLParser):
    def __init__(self,path):
        super().__init__();self.path=path;self.experiments=0;self.frames=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'experiment' in a.get('class','').split():
            self.experiments+=1
            assert a.get('data-url','').startswith('https://jinwar.github.io/AppliedGeophysics_demos/')
        if tag=='iframe': self.frames+=1
        for key in ('href','src'):
            value=a.get(key,'');url=urlparse(value)
            if not value or url.scheme or url.netloc or value.startswith('#'): continue
            target=(ROOT/url.path.lstrip('/')) if url.path.startswith('/') else self.path.parent/unquote(url.path)
            if url.path and not target.exists(): errors.append(f'{self.path.relative_to(ROOT)}: {value}')
# Notion is the private editing workspace. Its links must stay off student pages.
notion_link = re.compile(r"(?:\b(?:https?:)?//(?:[a-z0-9-]+\.)*notion\.(?:so|site|com)\b|\bnotion(?:-file-block)?://)", re.I)
for page in ROOT.rglob("*.html"):
    if notion_link.search(unescape(page.read_text())):
        errors.append(f"{page.relative_to(ROOT)} contains a Notion workspace link")

for name in ('index.html','getting-started.html','week1-lab/notes.html','week1-lab/signal-sum.html','sampling-fourier/notes.html','tdem/notes.html','fdem/notes.html'):
    path=ROOT/name
    assert path.exists(),name
    checker=Check(path);checker.feed(path.read_text())
    if name=='getting-started.html':
        assert 'downloads/AppliedGeophysicsII-Starter.zip' in path.read_text(), 'Missing starter download'
        assert 'downloads/AppliedGeophysicsII.zip' in path.read_text(), 'Missing manual download'
    if name == 'week1-lab/notes.html':
        html = unescape(path.read_text())
        assert 'https://www.youtube.com/watch?v=Ddk9ci6geSs' in html
        assert 'signal-sum.html' in html and checker.frames >= 2
        assert 'id="task-1"' in html and 'id="agent-loop"' in html
        assert html.count('<details') >= 5 and 'Student_Learning_Record.md' in html
        deck = re.search(r'https://docs.google.com/presentation/d/[A-Za-z0-9_-]+/present', html)
        assert deck and deck.group() in (ROOT / 'index.html').read_text()
    elif name == 'fdem/notes.html':
        html = unescape(path.read_text())
        assert checker.experiments == 1 and checker.frames == 0
        assert 'data-url="https://jinwar.github.io/AppliedGeophysics_demos/fdem_browser.html"' in html
        assert len(set(re.findall(r'src="[^"]*assets/fdem-[^"]+\.(?:png|jpg)"', html))) == 14
        deck = re.search(r'https://docs.google.com/presentation/d/[A-Za-z0-9_-]+/present', html)
        assert deck and deck.group() in (ROOT / 'index.html').read_text()
    elif name.endswith('/notes.html'):
        assert checker.experiments==2,(name,checker.experiments)
        if name=='tdem/notes.html':
            html=unescape(path.read_text())
            for video in ('xcqRhKbFW7Q&t=265s','H310MWSWxF0'):
                assert 'https://www.youtube.com/watch?v='+video in html, video
            for app in ('eddy_currents.html','tdem_browser.html'):
                assert 'data-url="https://jinwar.github.io/AppliedGeophysics_demos/'+app+'"' in html, app
            assert len(set(re.findall(r'id="tdem-([0-9]+)"',html)))==25, 'Check TDEM figure blocks'
        else:
            assert checker.frames==0,'Apps must load only on explicit click'
assert 'http-equiv="refresh"' in (ROOT/'sampling-fourier/slides.html').read_text(), 'Old slide links should redirect'
for name in ('index.html','sampling-fourier/notes.html'):
    assert 'https://docs.google.com/presentation/d/1UL58TUpukVi76TyEnU4uh_rxnyF089eewWdMRLCjWpk/present' in (ROOT/name).read_text(), f'Missing Week 2 Google Slides link in {name}'
assert not errors,'Broken links: '+str(errors)
print('Rendered links, assets, and lazy experiment mounts passed.')

assert 'getting-started.html' in (ROOT/'index.html').read_text()
from test_starter import check
check(ROOT / 'downloads')
