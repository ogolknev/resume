"""Verify the detailed page and both downloadable PDFs for each track."""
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
    def __init__(self, html):
        super().__init__()
        self.downloads = []
        self.links = []
        self.card_links = []
        self.ids = set()
        self.text = []
        self.inside_main = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "main":
            self.inside_main = True
        if tag == "a":
            href = attrs["href"]
            self.links.append(href)
            if "highlight" in attrs.get("class", "").split():
                self.card_links.append(href)
            if "download" in attrs:
                self.downloads.append((href, attrs["download"]))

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
    name = f"{profile['firstName']} {profile['lastName']}"
    web = length == "web"
    yield name
    yield profile["role"]
    yield track["specialty"]
    if web:
        for card in track["cards"]:
            highlight = DATA["highlights"][card["highlight"]]
            yield highlight["title"]
            yield card["label"]
            yield highlight["text"]
        length = "full"
    else:
        yield track["intro"]
    for key, job in DATA["positions"].items():
        yield job["organization"]
        yield job["role"]
        details = track["experience"].get(key, {})
        context = details.get("context", job.get("context", ""))
        if web:
            yield from context.split("·")
        else:
            yield context
        if "description" in job:
            yield job["description"]
            continue
        for block in details[length]:
            yield block.get("title", "")
            yield block.get("lead", "")
            yield from block["items"]
    if project := track.get("project"):
        if web:
            yield from project["title"].split("·")
        else:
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


def check_links(links, track, length, source):
    for contact in DATA["contacts"]:
        assert contact["href"] in links, source
    for part in content(track, length):
        for key in re.findall(r"\[[^\]]+\]\((\w+)\)", part):
            url = DATA["links"][key]
            assert url in links, f"{source}: missing {url}"


def check_page(track):
    path = track["path"]
    html = DIST / path / "index.html"
    source = html.read_text(encoding="utf-8")
    page = Page(source)
    assert f' · {track["specialty"]}</title>' in source, html
    assert page.card_links == [DATA["links"][card["link"]] for card in track["cards"]], html
    assert page.downloads == [
        (BASE + filename, filename) for filename in (track["pdf"]["brief"], track["pdf"]["full"])
    ], path
    for href in page.links:
        if href.startswith("#"):
            assert href[1:] in page.ids, f"{html}: missing section for {href}"
        if href.startswith(BASE):
            assert href in [url for url, _ in page.downloads], f"Unexpected navigation: {href}"
    check_text("".join(page.text), track, "web", BASE + path)
    check_links(page.links, track, "web", BASE + path)
    assert (DIST / path / "full/index.html").read_bytes() == html.read_bytes(), path
    print(f"{BASE}{path} and {BASE}{path}full/ → detailed résumé")


def check_pdf(track, length, filename):
    pdf = DIST / filename
    links = subprocess.check_output(["pdfinfo", "-url", pdf], text=True).split()
    check_links(links, track, length, filename)
    info = subprocess.check_output(["pdfinfo", pdf], text=True)
    count = 1 if length == "brief" else 2
    assert re.search(rf"(?m)^Pages:\s+{count}$", info), pdf
    assert re.search(r"(?m)^Page size:.*A4", info), pdf
    for options in ([], ["-raw"], ["-layout"]):
        parsed = subprocess.check_output(["pdftotext", *options, pdf, "-"], text=True)
        check_text(parsed, track, length, pdf.name)
        if track["id"] == "performance":
            text = normalized(parsed)
            separator = " — " if length == "brief" else " "
            for group in track["skills"]:
                row = group["title"] + separator + ", ".join(group["items"])
                assert row in text, f"{filename}: skill group split during extraction: {row}"
    if track["id"] == "react" and length == "brief":
        assert (DIST / "nikita-ogolknev-resume.pdf").read_bytes() == pdf.read_bytes()
    print(f"{filename} ({count} A4)")


for track in DATA["tracks"]:
    check_page(track)
    for length, filename in track["pdf"].items():
        check_pdf(track, length, filename)
