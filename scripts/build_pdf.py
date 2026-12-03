from pathlib import Path
from xml.sax.saxutils import escape
import json
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, KeepTogether

import os
import sys

root = Path(__file__).resolve().parents[1]
cv = json.loads((root / "src/data/resume.json").read_text(encoding="utf-8"))
file = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "dist/nikita-ogolknev-resume.pdf"
file.parent.mkdir(parents=True, exist_ok=True)
font_directory = Path(os.getenv("RESUME_FONT_DIR", "/usr/share/fonts/truetype/noto"))
for variant in ("Regular", "Bold"):
    pdfmetrics.registerFont(TTFont("Noto" + variant, str(font_directory / f"NotoSans-{variant}.ttf")))
D='#182334'; G='#334255'; B='#164783'
def style(n,size,lead,up=0,down=0,bold=False,col=D,indent=0):
    return ParagraphStyle(n,fontName='NotoBold' if bold else 'NotoRegular',fontSize=size,leading=lead,spaceBefore=up,spaceAfter=down,textColor=colors.HexColor(col),leftIndent=indent,splitLongWords=False)
name=style('name',24,29,down=1,bold=True)
role=style('role',13,17,down=6,col=B)
section=style('section',12,16,up=11,down=4,bold=True,col=B)
job=style('job',10.8,14,up=6,down=1,bold=True)
meta=style('meta',9.7,13,down=3,col=G)
text=style('text',10.1,14,down=2)
bullet=style('bullet',10.1,14,down=2,indent=10)
S=[]
def add(t,st=text): S.append(Paragraph(escape(t),st))
def link(label,uri): return f'<link href="{escape(uri)}" color="{B}">{escape(label)}</link>'
def entry(title, dates, lines):
    items=[Paragraph(escape(title),job), Paragraph(escape(dates),meta)]
    items += [Paragraph(escape(x),bullet,bulletText='•') for x in lines]
    S.append(KeepTogether(items))

profile = cv["profile"]
person = profile["firstName"] + " " + profile["lastName"]
add(person, name)
add(profile["role"], role)

def contact_text(contact):
    href = contact["href"]
    visible = href.removeprefix("https://").removeprefix("mailto:")
    return escape(contact["label"]) + ": " + link(visible, href)

S.append(Paragraph("  ·  ".join(map(contact_text, cv["contacts"])), text))
add("Навыки", section)
add(", ".join(skill for group in cv["skillGroups"] for skill in group["skills"]))
add("Опыт работы", section)
for experience in cv["experiences"]:
    title = experience["organization"] + " | " + experience["role"]
    dates = experience["period"]
    if experience.get("context"):
        dates += " · " + experience["context"]
    entry(title, dates, experience["achievements"])

education = cv["education"]
add("Образование", section)
add(education["school"] + " | " + education["program"])
add(education["status"], meta)
add("Языки", section)
add(". ".join(item["name"] + ": " + item["level"].replace(item["level"][0], item["level"][0].lower(), 1)
              for item in cv["languages"]) + ".")
SimpleDocTemplate(str(file), pagesize=A4, leftMargin=42, rightMargin=42,
                  topMargin=35, bottomMargin=34, title=person + " | " + profile["role"],
                  author=person, lang="ru-RU", pageCompression=1,
                  invariant=1).build(S)
