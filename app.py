from dataclasses import dataclass
from html import escape
from typing import Dict, List
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server


@dataclass(frozen=True)
class Lesson:
    title: str
    summary: str
    resource_link: str


@dataclass(frozen=True)
class Assessment:
    title: str
    grade: str
    questions: List[str]


@dataclass(frozen=True)
class Subject:
    slug: str
    name: str
    description: str
    lessons: List[Lesson]
    assessments: List[Assessment]


SUBJECTS: Dict[str, Subject] = {
    "biology": Subject(
        slug="biology",
        name="Biology",
        description="Explore life systems, ecology, genetics, and human health.",
        lessons=[
            Lesson("Cell Structure and Function", "Understand organelles, cell theory, and specialized cells.", "https://example.org/biology/cell-structure"),
            Lesson("Ecology and Ecosystems", "Learn food webs, nutrient cycles, and conservation practices.", "https://example.org/biology/ecology"),
        ],
        assessments=[Assessment("CBC Grade 10 Biology Quiz 1", "CBC Grade 10", ["Differentiate between plant and animal cells.", "Explain the role of decomposers in an ecosystem."])],
    ),
    "chemistry": Subject(
        slug="chemistry",
        name="Chemistry",
        description="Master atoms, bonding, reactions, and laboratory safety.",
        lessons=[
            Lesson("Atomic Structure", "Review protons, neutrons, electrons, and isotopes.", "https://example.org/chemistry/atomic-structure"),
            Lesson("Chemical Reactions", "Classify reaction types and balance equations.", "https://example.org/chemistry/reactions"),
        ],
        assessments=[Assessment("CBC Grade 10 Chemistry Quiz 1", "CBC Grade 10", ["State the law of conservation of mass.", "Balance: H₂ + O₂ → H₂O."])],
    ),
    "agriculture": Subject(
        slug="agriculture",
        name="Agriculture",
        description="Build practical skills in crop production and animal husbandry.",
        lessons=[
            Lesson("Soil Fertility Management", "Identify soil nutrients and methods to improve productivity.", "https://example.org/agriculture/soil-fertility"),
            Lesson("Crop Establishment", "Choose seeds, prepare land, and manage planting schedules.", "https://example.org/agriculture/crop-establishment"),
        ],
        assessments=[Assessment("CBC Grade 10 Agriculture Quiz 1", "CBC Grade 10", ["List three factors affecting soil pH.", "Describe two advantages of crop rotation."])],
    ),
    "ict": Subject(
        slug="ict",
        name="ICT",
        description="Develop digital literacy, coding basics, and safe technology use.",
        lessons=[
            Lesson("Computer Hardware and Software", "Identify computer components and software categories.", "https://example.org/ict/hardware-software"),
            Lesson("Internet Safety and Citizenship", "Practice cyber safety, privacy, and responsible online behavior.", "https://example.org/ict/internet-safety"),
        ],
        assessments=[Assessment("CBC Grade 10 ICT Quiz 1", "CBC Grade 10", ["Explain two methods for creating strong passwords.", "Differentiate between RAM and ROM."])],
    ),
}


def page_template(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"UTF-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />
  <title>{title}</title>
  <style>
    :root {{ --brand: #1e3a8a; --accent: #0f766e; --bg: #f8fafc; --text: #0f172a; }}
    body {{ margin:0; font-family: Arial, sans-serif; background:var(--bg); color:var(--text); }}
    header {{ padding: 2rem 1.5rem; background: linear-gradient(135deg, var(--brand), var(--accent)); color: white; }}
    main {{ max-width:1000px; margin:0 auto; padding: 1.5rem; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:1rem; }}
    .card {{ background:white; border-radius: 12px; padding:1rem; box-shadow:0 6px 16px rgba(15,23,42,0.08); }}
    a {{ color: var(--brand); text-decoration:none; font-weight:600; }}
  </style>
</head>
<body>
{body}
</body>
</html>"""


def render_home() -> str:
    cards = "".join(
        f"""<article class='card'><h3>{escape(subject.name)}</h3><p>{escape(subject.description)}</p>
<a href='/subject?slug={escape(subject.slug)}'>Open {escape(subject.name)}</a></article>"""
        for subject in SUBJECTS.values()
    )
    return page_template(
        "LabMinds Academy",
        f"""<header><h1>LabMinds Academy</h1>
<p>Online STEM learning platform for senior school learners.</p>
<p>Access Biology, Chemistry, Agriculture, and ICT materials with CBC Grade 10 assessments.</p></header>
<main><h2>Subjects</h2><section class='grid'>{cards}</section></main>""",
    )


def render_subject(slug: str) -> str:
    subject = SUBJECTS.get(slug)
    if subject is None:
        return page_template("Not Found", "<header><h1>Subject not found</h1></header><main><a href='/'>Return home</a></main>")

    lessons = "".join(
        f"<li><strong>{escape(lesson.title)}</strong><p>{escape(lesson.summary)}</p><a href='{escape(lesson.resource_link)}'>Open resource</a></li>"
        for lesson in subject.lessons
    )
    assessments = "".join(
        f"<article class='card'><h3>{escape(item.title)}</h3><p>{escape(item.grade)}</p><ol>"
        + "".join(f"<li>{escape(q)}</li>" for q in item.questions)
        + "</ol></article>"
        for item in subject.assessments
    )
    return page_template(
        f"{subject.name} | LabMinds Academy",
        f"""<header><h1>{escape(subject.name)}</h1><p>{escape(subject.description)}</p><a style='color:white' href='/'>← Back to all subjects</a></header>
<main><section class='card'><h2>Learning Materials</h2><ul>{lessons}</ul></section>
<section><h2>Assessments</h2>{assessments}</section></main>""",
    )


def application(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    if path == "/":
        body = render_home()
        status = "200 OK"
    elif path == "/subject":
        params = parse_qs(environ.get("QUERY_STRING", ""))
        slug = params.get("slug", [""])[0]
        body = render_subject(slug)
        status = "200 OK" if slug in SUBJECTS else "404 Not Found"
    else:
        body = page_template("Not Found", "<header><h1>404 - Page not found</h1></header><main><a href='/'>Return home</a></main>")
        status = "404 Not Found"

    body_bytes = body.encode("utf-8")
    start_response(status, [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(body_bytes)))])
    return [body_bytes]


if __name__ == "__main__":
    server = make_server("0.0.0.0", 5000, application)
    print("LabMinds Academy running on http://0.0.0.0:5000")
    server.serve_forever()
