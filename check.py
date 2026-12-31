"""Check published page links and fragments without contacting external sites."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit

from build import BASE, PREVIOUS

ROOT = Path("build/site")
HOST = urlsplit(BASE).hostname


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.ids = set()
        self.controls = set()
        self.themes = 0
        self.links = []
        self.canonicals = []
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "button":
            button = dict(attrs)
            if button.get("role") == "switch" and button.get("aria-label") == "Dark mode":
                self.themes += 1
            if button.get("aria-controls"):
                self.controls.add(button["aria-controls"])
        if tag == "link":
            link = dict(attrs)
            if link.get("rel") == "canonical":
                self.canonicals.append(link.get("href"))
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key in ("src", "href") and value:
                self.links.append(value)


pages = {file: Page(file) for file in ROOT.rglob("*.html")}
errors = []
for file, page in pages.items():
    if page.themes != 1:
        errors.append(f"{file} needs one theme switch")
    for missing in page.controls - page.ids:
        errors.append(f"{file} has a control with missing target {missing}")
    address = f"{BASE}/{quote(file.relative_to(ROOT).as_posix())}"
    expected = [urljoin(address, "./")] if file.name == "index.html" else []
    if page.canonicals != expected:
        errors.append(f"{file}: expected canonical URLs {expected}, got {page.canonicals}")
    for link in page.links:
        url = urlsplit(urljoin(address, link))
        if url.hostname != HOST:
            continue
        dest = ROOT / unquote(url.path).lstrip("/")
        if dest.is_dir():
            dest /= "index.html"
        if not dest.is_file() or (url.fragment and dest in pages
                                  and unquote(url.fragment) not in pages[dest].ids):
            errors.append(f"{file}: broken link {link}")
for file in ROOT.rglob("*"):
    if file.suffix in (".html", ".md", ".txt") and PREVIOUS.encode() in file.read_bytes():
        errors.append(f"{file}: contains a link to {PREVIOUS}")
for name in ("index.html", "404.html", "LICENSE.txt", "ai/LICENSE.txt", "ai/README.md", "llms.txt", "llms-full.txt"):
    if not (ROOT / name).is_file():
        errors.append(f"Missing {name}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked {len(pages)} pages")
