"""Assemble the static site and reference from a pinned Luma checkout."""
from hashlib import sha1
from pathlib import Path
import shutil
import sys
from urllib.parse import quote

BASE = "https://luma-lang.org"
PREVIOUS = "https://luma.mindhas403.dev"
PARTS = ("README.md", "skills.md", "parts/syntax.md", "parts/modules.md",
         "parts/errors.md", "parts/cli.md", "parts/safety.md",
         "parts/baremetal.md", "parts/ffi.md")
ASSETS = ("/assets/style.css", "/assets/site.js", "/assets/platforms.svg",
          "/assets/install.css", "/assets/docs.css", "/assets/docs.js")


def build(compiler):
    if not (compiler / "VERSION").is_file():
        sys.exit("Missing Luma checkout. Run git submodule update --init or set LUMA_DIR.")
    version = (compiler / "VERSION").read_text().strip()
    out = Path("build/site")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree("public", out)
    docs = out / "ai"
    shutil.copytree(compiler / "docs/ai", docs)
    # The site and the reference can come from different releases.
    shutil.copyfile("LICENSE", out / "LICENSE.txt")
    reference_license = compiler / "LICENSES/MIT.txt"
    if not reference_license.is_file():
        reference_license = compiler / "LICENSE"
    shutil.copyfile(reference_license, docs / "LICENSE.txt")
    # Older releases link to the previous domain. Keep the pinned checkout intact.
    for part in docs.rglob("*.md"):
        content = part.read_bytes()
        if PREVIOUS.encode() in content:
            part.write_bytes(content.replace(f"{PREVIOUS}/".encode(), f"{BASE}/".encode()))
    # Keep the existing cache keys across the repository move.
    digest = sha1(usedforsecurity=False)
    for asset in ASSETS:
        digest.update((out / asset[1:]).read_bytes())
    key = digest.hexdigest()[:8]
    # Restore the saved theme before the stylesheet is applied.
    theme = Path("theme.js").read_text(encoding="utf-8").strip()
    header = Path("header.html").read_text(encoding="utf-8").strip()
    for page in out.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        current = "/" + page.relative_to(out).as_posix().removesuffix("index.html")
        link = f'href="{current}"'
        html = html.replace("<!-- site-header -->", header.replace(link, link + ' aria-current="page"'))
        html = html.replace('<link rel="stylesheet"', f'<script>{theme}</script>\n  <link rel="stylesheet"', 1)
        if page.name == "index.html":
            canonical = f'<link rel="canonical" href="{BASE}{quote(current)}">'
            html = html.replace("</head>", f"  {canonical}\n</head>")
        for asset in ASSETS:
            html = html.replace(f'"{asset}', f'"{asset}?v={key}')
        page.write_text(html, encoding="utf-8")
    with (out / "llms-full.txt").open("wb") as combined:
        combined.write(f"# Luma {version}: complete reference for AI models\n\n".encode())
        for part in PARTS:
            combined.write((docs / part).read_bytes() + b"\n\n")
        combined.write(b"# Grammar (EBNF)\n\n```ebnf\n")
        combined.write((docs / "grammar.ebnf").read_bytes() + b"```\n")
    print(f"Built {out} with the Luma {version} reference")


if __name__ == "__main__":
    build(Path(sys.argv[1] if len(sys.argv) > 1 else "luma"))
