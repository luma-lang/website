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
        if tag == "link":
            link = dict(attrs)
            if link.get("rel") == "canonical":
                self.canonicals.append(link.get("href"))
        for key, value in attrs:
            if key == "aria-controls" and value:
                self.controls.update(value.split())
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

# External links aren't crawled. Check the download set against the release
# linked from the guide so a version bump can't silently mix two releases.
guide = ROOT / "learn/get-started/index.html"
releases = "https://github.com/luma-lang/luma/releases/"
links = pages[guide].links if guide in pages else []
tags = {link.removeprefix(releases + "tag/") for link in links if link.startswith(releases + "tag/")}
if len(tags) != 1:
    errors.append(f"{guide}: expected a single release tag, got {tags}")
else:
    tag = tags.pop()
    # v0.11.0's original macos-x86_64 file contains ARM64 code.
    assets = {
        "luma-macos-intel", "luma-macos-arm64", "SHA256SUMS-corrected.txt",
        "luma-linux-x86_64", "luma-windows-x86_64.exe",
        "luma-linux-arm64", "luma-linux-arm32", "luma-linux-x86",
        "luma-linux-riscv64", "luma-linux-riscv32",
        "luma-windows-arm64.exe", "luma-windows-arm32.exe", "luma-windows-x86.exe",
    }
    expected = {f"{releases}download/{tag}/{asset}" for asset in assets}
    actual = {link for link in links if link.startswith(releases + "download/")}
    for link in expected - actual:
        errors.append(f"{guide}: missing download {link}")
    for link in actual - expected:
        errors.append(f"{guide}: unexpected download {link}")

for file in ROOT.rglob("*"):
    if file.suffix in (".html", ".md", ".txt") and PREVIOUS.encode() in file.read_bytes():
        errors.append(f"{file}: contains a link to {PREVIOUS}")
for name in ("index.html", "404.html", "LICENSE.txt", "ai/LICENSE.txt", "ai/README.md", "llms.txt", "llms-full.txt"):
    if not (ROOT / name).is_file():
        errors.append(f"Missing {name}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked {len(pages)} pages")
