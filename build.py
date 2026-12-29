"""Builds the static site in docs/ from content/ and labs/.

    pip install markdown pygments && python build.py
"""
import html
import json
import pathlib
import re
import subprocess
import sys

import markdown
from pygments.formatters import HtmlFormatter

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
REPO = "https://github.com/venkymullapudi/learnAI"
ROLES = json.loads((ROOT / "content/roles.json").read_text())


def md(text):
    return markdown.markdown(text, extensions=["fenced_code", "tables", "codehilite", "toc", "sane_lists"],
                             extension_configs={"codehilite": {"guess_lang": False}, "toc": {"permalink": False}})


def lab(match):
    path = ROOT / "labs" / f"{match[1]}.py"
    run = subprocess.run([sys.executable, str(path)], capture_output=True, text=True, check=True)
    return (f'\n<div class="lab"><p class="lab-head"><strong>Lab</strong> '
            f'<a href="{REPO}/blob/main/labs/{path.name}">labs/{path.name}</a></p>\n'
            f'<details><summary>Show the code</summary>\n{code(path)}\n</details>\n'
            f'<p class="lab-out">Output</p><pre tabindex="0">{html.escape(run.stdout)}</pre></div>\n')


def code(path):
    return md("```python\n" + path.read_text() + "```")


def load():
    lessons = []
    for path in sorted((ROOT / "content/lessons").glob("*.md")):
        head, body = path.read_text().split("\n\n", 1)
        meta = dict(line.split(": ", 1) for line in head.splitlines())
        qa = re.findall(r"^Q: (.+)\nA: (.+)$", body, re.M)
        body = re.sub(r"^Q: .+\nA: .+\n*", "", body, flags=re.M)
        main, practice = body.split("## Practice", 1)
        words = len(re.sub(r"```.*?```", "", body, flags=re.S).split())
        lessons.append({**meta, "id": path.name[:2], "slug": path.stem, "qa": qa, "main": main,
                        "practice": practice, "minutes": max(5, round(words / 180))})
    return lessons


def questions(qa):
    return "".join(f"<details class='qa'><summary>{html.escape(q)}</summary>{md(a)}</details>" for q, a in qa)


def page(path, title, body, desc, current=""):
    up = "../" * path.count("/")
    nav = "".join(f'<a href="{up}{href}"{" aria-current=page" if current == href else ""}>{name}</a>' for href, name in
                  [("index.html", "Lessons"), ("roles.html", "Roles"), ("projects.html", "Projects"),
                   ("questions.html", "Questions"), ("calculator.html", "GPU calculator")])
    full = title if title.startswith("learnAI") else f"{title} · learnAI"
    (OUT / path).parent.mkdir(parents=True, exist_ok=True)
    (OUT / path).write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'><rect width='16' height='16' rx='3' fill='%230b6470'/><path d='M4 3v10h8' stroke='white' stroke-width='2.4' fill='none'/></svg>">
<link rel="stylesheet" href="{up}assets/style.css">
<script src="{up}assets/app.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="brand" href="{up}index.html">learnAI</a><nav aria-label="Main">{nav}</nav></header>
{body}
<footer>Fast-moving details were checked in December 2026. Confirm versions in the official documentation. <a href="{REPO}">Source on GitHub</a></footer>
</body>
</html>
""")


def build():
    lessons = load()
    by_id = {x["id"]: x for x in lessons}
    groups = list(dict.fromkeys(x["group"] for x in lessons))
    for role in ROLES:
        assert not set(role["core"]) & set(role["support"]) and set(role["core"] + role["support"]) <= by_id.keys()

    # Home
    picker = "".join(f'<button type="button" data-role="{r["id"]}" aria-pressed="false">{r["name"]}</button>' for r in ROLES)
    listing = ""
    for g in groups:
        rows = "".join(
            f'<li data-id="{x["id"]}" data-core="{" ".join(r["id"] for r in ROLES if x["id"] in r["core"])}" '
            f'data-support="{" ".join(r["id"] for r in ROLES if x["id"] in r["support"])}">'
            f'<a href="lessons/{x["slug"]}.html">{x["title"]}</a><span class="tag" hidden></span>'
            f'<p>{x["summary"]}</p><span class="min">{x["minutes"]} min</span></li>'
            for x in lessons if x["group"] == g)
        listing += f'<section class="group"><h2>{g}</h2><ol>{rows}</ol></section>'
    foci = json.dumps({r["id"]: r["focus"] for r in ROLES})
    page("index.html", "learnAI: AI engineering, from fundamentals to production", f"""
<main id="main" class="wide">
<h1>AI engineering, from fundamentals to production</h1>
<p class="lede">{len(lessons)} lessons drawn from the skills that {len(ROLES)} current AI roles ask for, with the background that job postings leave out.</p>
<div class="picker" role="group" aria-label="Choose a role"><button type="button" data-role="" aria-pressed="true">All lessons</button>{picker}</div>
<p id="status" aria-live="polite"></p>
{listing}
<script type="application/json" id="foci">{foci}</script>
</main>""", "Lessons, runnable labs and interview questions for AI platform, agent, inference and governance roles.", "index.html")

    # Lessons
    for i, x in enumerate(lessons):
        body = md(re.sub(r"\{\{lab:(\w+)\}\}", lab, x["main"]))
        assert "{{lab" not in body
        side = ""
        for g in groups:
            side += f"<p>{g}</p><ul>" + "".join(
                f'<li data-id="{y["id"]}"><a href="{y["slug"]}.html"{" aria-current=page" if y is x else ""}>{y["title"]}</a></li>'
                for y in lessons if y["group"] == g) + "</ul>"
        roles = ", ".join(f'<a href="../roles.html#{r["id"]}">{r["name"]}</a>' for r in ROLES if x["id"] in r["core"])
        prev = f'<a rel="prev" href="{lessons[i-1]["slug"]}.html">← {lessons[i-1]["title"]}</a>' if i else "<span></span>"
        nxt = f'<a rel="next" href="{lessons[i+1]["slug"]}.html">{lessons[i+1]["title"]} →</a>' if i + 1 < len(lessons) else '<a href="../projects.html">Choose a project →</a>'
        page(f"lessons/{x['slug']}.html", x["title"], f"""
<div class="with-side"><details class="side"><summary>All lessons</summary><nav aria-label="Lessons">{side}</nav></details>
<main id="main"><article>
<h1>{x['title']}</h1><p class="lede">{x['summary']}</p>
<p class="meta">{x['minutes']} min read. Core for: {roles}</p>
{body}
<h2 id="questions">Interview questions</h2><p>Answer aloud before you open each one.</p>{questions(x['qa'])}
<h2 id="practice">Practice</h2>{md(x['practice'])}
</article>
<button type="button" class="done" data-done="{x['id']}" aria-pressed="false">Mark as done</button>
<nav class="pager" aria-label="Previous and next">{prev}{nxt}</nav></main></div>""", x["summary"])

    # Roles
    head = "".join(f'<th scope="col"><a href="#{r["id"]}">{r["name"]}</a></th>' for r in ROLES)
    ranked = sorted(lessons, key=lambda x: (-sum(2 * (x["id"] in r["core"]) + (x["id"] in r["support"]) for r in ROLES), x["id"]))
    rows = ""
    for x in ranked:
        cells = "".join('<td class="core">Core</td>' if x["id"] in r["core"] else '<td class="sup">Useful</td>'
                        if x["id"] in r["support"] else '<td><span class="sr">Not emphasised</span></td>' for r in ROLES)
        rows += f'<tr><th scope="row"><a href="lessons/{x["slug"]}.html">{x["title"]}</a></th>{cells}</tr>'
    tracks = ""
    for r in ROLES:
        core = "".join(f'<li><a href="lessons/{by_id[i]["slug"]}.html">{by_id[i]["title"]}</a></li>' for i in sorted(r["core"]))
        sup = ", ".join(f'<a href="lessons/{by_id[i]["slug"]}.html">{by_id[i]["title"]}</a>' for i in sorted(r["support"]))
        slug = r["project"].lower().replace(" ", "-")
        tracks += (f'<section class="track" id="{r["id"]}"><h2>{r["name"]}</h2><p>{r["focus"]}</p>'
                   f'<h3>Study first</h3><ol>{core}</ol><p><strong>Then:</strong> {sup}</p>'
                   f'<p><strong>Project:</strong> <a href="projects.html#{slug}">{r["project"]}</a></p></section>')
    page("roles.html", "Roles and skills", f"""
<main id="main" class="wide"><h1>Roles and skills</h1>
<p class="lede">Skills at the top are asked for by the most roles, so they are the safest place to start.</p>
<div class="scroll" tabindex="0" role="region" aria-label="Skills by role"><table class="matrix"><thead><tr><th scope="col">Lesson</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
<div class="tracks">{tracks}</div></main>""", "Which AI engineering skills each role needs, and what to study first.", "roles.html")

    # Projects, questions, calculator
    page("projects.html", "Projects", f'<main id="main"><h1>Projects</h1>{md((ROOT / "content/projects.md").read_text())}</main>',
         "Six portfolio projects for AI engineering roles.", "projects.html")
    allq = "".join(f'<h2><a href="lessons/{x["slug"]}.html">{x["title"]}</a></h2>{questions(x["qa"])}' for x in lessons)
    total = sum(len(x["qa"]) for x in lessons)
    page("questions.html", "Interview questions", f"""<main id="main"><h1>Interview questions</h1>
<p class="lede">{total} questions with model answers. Use them to check your reasoning, not as scripts to memorise.</p>
<button type="button" id="random">Open a random question</button>{allq}</main>""", "AI engineering interview questions with model answers.", "questions.html")
    page("calculator.html", "GPU calculator", (ROOT / "content/calculator.html").read_text(),
         "Estimate GPU memory and concurrency for LLM serving.", "calculator.html")

    # Syntax colours for both themes, and no Jekyll processing
    light = HtmlFormatter(style="default").get_style_defs(".codehilite")
    dark = HtmlFormatter(style="github-dark").get_style_defs(".codehilite")
    keep = lambda css: "\n".join(l for l in css.splitlines() if l.startswith(".codehilite ."))
    dark = keep(dark)
    (OUT / "assets").mkdir(exist_ok=True)
    (OUT / "assets/style.css").write_text((ROOT / "content/style.css").read_text() + keep(light)
                                          + "\n@media (prefers-color-scheme: dark) {\n" + dark + "\n}\n")
    (OUT / "assets/app.js").write_text((ROOT / "content/app.js").read_text())
    (OUT / ".nojekyll").write_text("")
    print(f"{len(lessons)} lessons, {total} questions, {len(ROLES)} roles")


if __name__ == "__main__":
    build()
