"""Check published page links and fragments without contacting external sites."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path("build/site")
BASE = "https://luma.mindhas403.dev"


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key in ("src", "href") and value:
                self.links.append(value)


pages = {file: Page(file) for file in ROOT.rglob("*.html")}
errors = []
for file, page in pages.items():
    for link in page.links:
        url = urlsplit(urljoin(f"{BASE}/{file.relative_to(ROOT)}", link))
        if url.hostname != "luma.mindhas403.dev":
            continue
        dest = ROOT / unquote(url.path).lstrip("/")
        if dest.is_dir():
            dest /= "index.html"
        if not dest.is_file() or (url.fragment and dest in pages
                                  and unquote(url.fragment) not in pages[dest].ids):
            errors.append(f"{file}: broken link {link}")
for name in ("index.html", "404.html", "ai/README.md", "llms.txt", "llms-full.txt"):
    if not (ROOT / name).is_file():
        errors.append(f"Missing {name}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked {len(pages)} pages")
