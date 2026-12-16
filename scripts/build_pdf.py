"""Build the four downloadable résumés from the same data as Astro."""
import json
import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "src/data/resume.json").read_text(encoding="utf-8"))
PROFILE = DATA["profile"]
NAME = f"{PROFILE['firstName']} {PROFILE['lastName']}"
WIDTH, HEIGHT = A4
INK = HexColor("#17191c")
MUTED = HexColor("#414a51")


def build(directory):
    directory.mkdir(parents=True, exist_ok=True)
    for name, font in {
        "Body": "ptsans/PT_Sans-Web-Regular.ttf",
        "Bold": "ptsans/PT_Sans-Web-Bold.ttf",
        "Serif": "ptserif/PT_Serif-Web-Bold.ttf",
    }.items():
        pdfmetrics.registerFont(TTFont(name, str(ROOT / "fonts" / font)))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold")

    for track in DATA["tracks"]:
        for length, filename in track["pdf"].items():
            path = directory / filename
            Resume(path, track, length).render()
            if track["id"] == "react" and length == "brief":
                shutil.copyfile(path, directory / "nikita-ogolknev-resume.pdf")


def link(label, url):
    return (f'<link href={quoteattr(url)} color="#164F6B">'
            f'<u width="0.45" color="#6990A3" offset="-1.7">{label}</u></link>')


def rich(value):
    text = escape(value).replace("\n", "<br/>")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\[([^\]]+)\]\((\w+)\)",
                  lambda m: link(m[1], DATA["links"][m[2]]), text)


class Resume:
    def __init__(self, path, track, length):
        self.track = track
        self.length = length
        self.brief = length == "brief"
        self.role = f"{PROFILE['role']} · {track['specialty']}"
        self.left = 44 if self.brief else 48
        self.right = WIDTH - self.left
        self.width = self.right - self.left
        self.size, self.leading = (12, 16.1) if self.brief else (12.45, 17)
        if not self.brief and track["id"] == "react":
            self.leading = 18.5
        self.y = HEIGHT - (31 if self.brief else 37)
        self.pdf = Canvas(str(path), pagesize=A4, lang="ru", initialFontName="Body", invariant=1)
        self.pdf.setAuthor(NAME)
        self.pdf.setCreator("ReportLab")
        self.pdf.setTitle(f"{NAME} | {self.role}")

    def render(self):
        self.header()
        self.section("Опыт работы", 13 if self.brief else 17)
        self.job("donations")
        self.job("search", top=12 if self.brief else 17)
        if not self.brief:
            self.end_page(1)
            self.second_header()
            self.section("Проекты на фрилансе", 18)
        self.job("lms", top=12 if self.brief else 0)
        self.job("freelance", top=11 if self.brief else 21)

        if project := self.track.get("project"):
            self.section("Проект на React")
            self.text(rich(project["title"]), gap=3 if self.brief else 7)
            self.text(rich(project[self.length]))
        self.skills()
        self.education()
        self.end_page(1 if self.brief else 2)
        self.pdf.save()

    def header(self):
        self.text(escape(NAME), 24.5 if self.brief else 27, 30 if self.brief else 34,
                  "Serif", center=True)
        self.text(escape(self.role), 14.3 if self.brief else 15, 19.5 if self.brief else 22,
                  "Bold", gap=3, center=True)
        contacts = [link(escape(c["value"]), c["href"]) for c in DATA["contacts"]]
        contacts.append(escape(PROFILE["location"]))
        self.text(" &nbsp;·&nbsp; ".join(contacts), 10.9, 15, color=MUTED, center=True)
        self.y -= 10 if self.brief else 12
        self.rule()
        self.y -= 8 if self.brief else 12
        self.text(rich(self.track["intro"]), 11.72 if self.brief else 11.55)

    def second_header(self):
        self.y = HEIGHT - 38
        self.size, self.leading = 12.6, 18.5
        self.pair(NAME, self.role, 12.5, 11.75)
        self.y -= 24
        self.rule()

    def job(self, key, top=0):
        self.y -= top
        job = DATA["positions"][key]
        details = self.track["experience"].get(key, {})
        size = 13.35 if self.brief else 14.25
        self.pair(f"{job['organization']} · {job['role']}", job["period"],
                  size, 11.4 if self.brief else 11.9)
        self.y -= size + (4 if self.brief else 6)
        if context := details.get("context", job.get("context")):
            self.text(rich(context), 11.3 if self.brief else 11.85,
                      15.2 if self.brief else 16.8, color=MUTED, gap=4 if self.brief else 7.5)
        if "description" in job:
            self.bullet(job["description"])
            return
        for index, block in enumerate(details[self.length]):
            if index:
                self.y -= 10
            if "title" in block:
                self.text(escape(block["title"]), font="Bold", gap=3)
            if "lead" in block:
                self.text(rich(block["lead"]), gap=5)
            for i, item in enumerate(block["items"]):
                if i:
                    self.y -= 3.5 if self.brief else 5
                self.bullet(item)

    def skills(self):
        self.section("Навыки")
        for index, group in enumerate(self.track["skills"]):
            skills = escape(", ".join(group["items"]))
            if self.track["id"] == "react":
                if index and not self.brief:
                    self.y -= 5
                self.text(skills + ".")
            elif self.brief:
                self.pdf.setFillColor(INK)
                self.pdf.setFont("Bold", 11.65)
                self.pdf.drawString(self.left, self.y - 11.65, group["title"])
                self.text(skills, 11.65, gap=1, indent=119)
            else:
                if index:
                    self.y -= 13
                self.text(escape(group["title"]), font="Bold", gap=2)
                self.text(skills)

    def education(self):
        self.section("Образование и языки")
        info = DATA["education"]
        school = escape(info["school"])
        program = escape(f"{info['program']}, {info['status']}")
        if self.brief:
            self.text(f"<b>{school}</b> · {program}", gap=3)
        else:
            self.text(school, font="Bold", gap=3)
            self.text(program, gap=10)
        separator = " " if self.brief else "<br/>"
        self.text(separator.join(map(escape, DATA["languages"])))

    def text(self, value, size=None, leading=None, font="Body", color=INK, gap=0, indent=0, center=False):
        style = ParagraphStyle("cv", fontName=font, fontSize=size or self.size,
                               leading=leading or self.leading, textColor=color,
                               alignment=TA_CENTER if center else TA_LEFT, splitLongWords=False)
        block = Paragraph(value, style)
        _, height = block.wrap(self.width - indent, HEIGHT)
        self.y -= height
        block.drawOn(self.pdf, self.left + indent, self.y)
        self.y -= gap

    def section(self, title, top=None):
        self.y -= top if top is not None else (12 if self.brief else 24)
        self.text(title, 14.4 if self.brief else 16, 18.5 if self.brief else 21,
                  "Serif", gap=6 if self.brief else 11, center=True)

    def pair(self, title, detail, size, detail_size):
        occupied = (pdfmetrics.stringWidth(title, "Bold", size)
                    + pdfmetrics.stringWidth(detail, "Body", detail_size))
        if occupied + 12 > self.width:
            raise ValueError(f"Heading too wide: {title}")
        self.pdf.setFillColor(INK)
        self.pdf.setFont("Bold", size)
        self.pdf.drawString(self.left, self.y - size, title)
        self.pdf.setFont("Body", detail_size)
        self.pdf.setFillColor(MUTED)
        self.pdf.drawRightString(self.right, self.y - size, detail)

    def bullet(self, value):
        self.pdf.setFillColor(INK)
        self.pdf.circle(self.left + 4.4, self.y - self.size * .74,
                        1.42 if self.brief else 1.65, stroke=0, fill=1)
        self.text(rich(value), indent=14 if self.brief else 16)

    def rule(self):
        self.pdf.setStrokeColor(HexColor("#AAB1B5"))
        self.pdf.setLineWidth(0.65)
        self.pdf.line(self.left, self.y, self.right, self.y)

    def end_page(self, page):
        if self.y < (25 if self.brief else 45):
            raise ValueError(f"{self.role}, {self.length}: content overflows page {page}")
        if not self.brief:
            self.pdf.setFillColor(MUTED)
            self.pdf.setFont("Body", 10.8)
            self.pdf.drawCentredString(WIDTH / 2, 24, f"{page} / 2")
        self.pdf.showPage()


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist")
