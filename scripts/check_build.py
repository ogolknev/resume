"""Verify every public route, its navigation and its downloadable résumé."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DATA = json.loads((ROOT / "src/data/resume.json").read_text(encoding="utf-8"))
BASE = "/resume/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.downloads = []
        self.links = []
        self.current = []
        self.text = []
        self.inside_main = False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.inside_main = True
        if tag == "a":
            attrs = dict(attrs)
            href = attrs["href"]
            self.links.append(href)
            if "download" in attrs:
                self.downloads.append((href, attrs["download"]))
            if attrs.get("aria-current") == "page":
                self.current.append(href)

    def handle_endtag(self, tag):
        if tag in {"p", "h1", "h2", "h3", "h4", "li", "nav", "section"}:
            self.text.append(" ")
        if tag == "main":
            self.inside_main = False

    def handle_data(self, data):
        if self.inside_main:
            self.text.append(data)


def normalized(text):
    return " ".join(text.split())


def visible(text):
    return re.sub(r"\[([^\]]+)\]\(\w+\)", r"\1", text.replace("**", ""))


def content(track, length):
    profile = DATA["profile"]
    yield f"{profile['firstName']} {profile['lastName']}"
    yield profile["role"]
    yield track["specialty"]
    yield track["intro"]
    for key, job in DATA["positions"].items():
        yield job["organization"]
        yield job["role"]
        details = track["experience"].get(key, {})
        yield details.get("context", job.get("context", ""))
        if "description" in job:
            yield job["description"]
            continue
        for block in details[length]:
            yield block.get("title", "")
            yield block.get("lead", "")
            yield from block["items"]
    if project := track.get("project"):
        yield project["title"]
        yield project[length]
    yield DATA["education"]["school"]
    yield DATA["education"]["program"]
    yield DATA["education"]["status"]
    yield from DATA["languages"]


def check_text(text, track, length, source):
    text = normalized(text)
    assert "\ufffd" not in text, f"{source}: broken characters"
    offset = 0
    for part in content(track, length):
        value = normalized(visible(part))
        index = text.find(value, offset)
        assert index >= 0, f"{source}: missing or out of order: {value}"
        offset = index + len(value)
    for job in DATA["positions"].values():
        assert job["period"] in text, source
    for contact in DATA["contacts"]:
        assert contact["value"] in text, source
    assert DATA["profile"]["location"] in text, source
    for group in track["skills"]:
        for item in group["items"]:
            assert item in text, f"{source}: {item}"


def check_version(track, length, version):
    path = version["path"]
    page = Page(DIST / path / "index.html")
    pdf = DIST / version["pdf"]
    assert page.downloads == [(BASE + pdf.name, pdf.name)] * 2, path
    assert page.current == [BASE + path] * 2, path
    for other in DATA["tracks"]:
        assert BASE + other["versions"][length]["path"] in page.links, path
    for mode in track["versions"].values():
        assert BASE + mode["path"] in page.links, path
    pdf_links = subprocess.check_output(["pdfinfo", "-url", pdf], text=True).split()
    for contact in DATA["contacts"]:
        assert contact["href"] in page.links and contact["href"] in pdf_links, contact
    for part in content(track, length):
        for key in re.findall(r"\[[^\]]+\]\((\w+)\)", part):
            url = DATA["links"][key]
            assert url in page.links and url in pdf_links, f"{pdf.name}: missing {url}"
    check_text("".join(page.text), track, length, BASE + path)
    info = subprocess.check_output(["pdfinfo", pdf], text=True)
    count = 1 if length == "brief" else 2
    assert re.search(rf"(?m)^Pages:\s+{count}$", info), pdf
    assert re.search(r"(?m)^Page size:.*A4", info), pdf
    for options in ([], ["-raw"], ["-layout"]):
        parsed = subprocess.check_output(["pdftotext", *options, pdf, "-"], text=True)
        check_text(parsed, track, length, pdf.name)
    if not path:
        assert (DIST / "nikita-ogolknev-resume.pdf").read_bytes() == pdf.read_bytes()
    print(f"{BASE}{path} → {pdf.name} ({count} A4)")


for track in DATA["tracks"]:
    for length, version in track["versions"].items():
        check_version(track, length, version)
