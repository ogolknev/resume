"""Check that the generated site and selectable PDF agree with the source."""
from html import unescape
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "src/data/resume.json").read_text(encoding="utf-8"))
pdf = root / "dist/nikita-ogolknev-resume.pdf"
html = (root / "dist/index.html").read_text(encoding="utf-8")
assert re.search(r'href=["\']?/resume/nikita-ogolknev-resume\.pdf(?:["\']|\s|>)', html), "PDF link missing"
readable = unescape(re.sub(r"<[^>]*>", " ", html))
normalize = lambda s: " ".join(s.split())
expected = [part for item in data["experiences"] for part in
            (item["organization"], item["role"], item["period"], *item["achievements"])]
expected += [data["education"]["school"], *(item["name"] for item in data["languages"])]

def assert_order(source, labels, output):
    offset = 0
    for label in labels:
        index = source.find(normalize(label), offset)
        assert index >= 0, f"{output}: missing or out of order: {label}"
        offset = index + len(label)

assert_order(normalize(readable), expected, "HTML")
prev = None
profile = data["profile"]
for options in ([], ["-raw"]):
    out = subprocess.check_output(["pdftotext", *options, str(pdf), "-"], text=True)
    parsed = normalize(out)
    assert "\ufffd" not in parsed, "PDF contains broken characters"
    assert_order(parsed, [profile["firstName"] + " " + profile["lastName"], profile["role"],
                         *(item["href"].removeprefix("https://").removeprefix("mailto:") for item in data["contacts"]),
                         *expected], "PDF")
    if prev is not None:
        assert parsed == prev, "PDF extractors disagree on reading order"
    prev = parsed
print("HTML and PDF use the same content; PDF text and link are verified.")
