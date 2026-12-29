"""Builds the static site in docs/ from content/ and labs/.

    pip install markdown pygments && python build.py
"""
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys

import markdown
from pygments.formatters import HtmlFormatter

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
REPO = "https://github.com/venkymullapudi/learnAI"
LINKS = json.loads((ROOT / "content/links.json").read_text())
SCENES = json.loads((ROOT / "content/gifs/scenes.json").read_text())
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


def stories():
    """Real-life examples, keyed by lesson number or in-depth page."""
    found = {}
    for part in re.split(r"^# ", (ROOT / "content/real-life.md").read_text(), flags=re.M)[1:]:
        head, body = part.split("\n", 1)
        key, _, extra = head.partition(":")
        found[key] = (extra.strip(), body)
    return found


def picture(name, up, still=False):
    """The animation in the reader's colour theme, or a still for people who prefer less motion."""
    src, kind = f"{up}assets/gifs/{name}", "png" if still else "gif"
    alt = f"Animation: {SCENES[name]['title']}. The steps are listed below." if not still else ""
    motion = "" if still else (f'<source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="{src}-dark.png">'
                               f'<source media="(prefers-reduced-motion: reduce)" srcset="{src}.png">')
    return (f'<picture>{motion}<source media="(prefers-color-scheme: dark)" srcset="{src}-dark.{kind}">'
            f'<img src="{src}.{kind}" width="640" height="400" loading="lazy" alt="{html.escape(alt)}"></picture>')


def animation(name, up="../"):
    steps = "".join(f"<li>{html.escape(s)}</li>" for s in SCENES[name]["steps"])
    return (f'<figure class="anim">{picture(name, up)}<figcaption><button type="button" class="play" hidden>Pause</button>'
            f'<details><summary>Read the steps</summary><ol>{steps}</ol></details></figcaption></figure>')


def code(path):
    return md("```python\n" + path.read_text() + "```")


def load_deep():
    pages = []
    for path in sorted((ROOT / "content/deep").glob("*.md")):
        head, body = path.read_text().split("\n\n", 1)
        meta = dict(line.split(": ", 1) for line in head.splitlines())
        pages.append({**meta, "slug": path.stem, "lessons": meta["lessons"].split(", "), "body": body,
                      "minutes": max(3, round(len(re.sub(r"```.*?```", "", body, flags=re.S).split()) / 180))})
    return sorted(pages, key=lambda d: d["lessons"][0])


def crosslink(page_html, here, up, by_id):
    """Link the first mention of each known term in running text to the page that explains it."""
    seen_targets, skip, out = {here}, [], []
    terms = sorted(LINKS["terms"], key=len, reverse=True)
    pattern = re.compile(r"(?<![\w/-])(" + "|".join(map(re.escape, terms)) + r")(?![\w-])", re.I)
    lookup = {t.lower(): v for t, v in LINKS["terms"].items()}

    def link(m):
        target = lookup[m[1].lower()]
        if target in seen_targets or m[1].lower() in LINKS["not_here"].get(here, []):
            return m[1]
        seen_targets.add(target)
        href = f"{target}.html" if target.startswith("deep/") else f"lessons/{by_id[target]['slug']}.html"
        return f'<a class="term" href="{up}{href}">{m[1]}</a>'

    for part in re.split(r"(<[^>]+>)", page_html):
        tag = re.match(r"<(/?)(a|code|pre|h[1-6]|summary|th|button)\b", part)
        if tag:
            skip.pop() if tag[1] else skip.append(tag[2])
        out.append(part if skip or part.startswith("<") else pattern.sub(link, part))
    return "".join(out)


def references(ids):
    items = [f'<li><a href="{u}">{html.escape(t)}</a></li>' for i in ids for t, u in LINKS["refs"][i]]
    return f'<h3>Official documentation and papers</h3><ul>{"".join(items)}</ul>' if items else ""


def callout(d, up="../"):
    return (f'<p class="deeper"><strong>In depth:</strong> <a href="{up}deep/{d["slug"]}.html">{d["title"]}</a>. '
            f'{d["summary"]}</p>')


def insert_callouts(body, lesson_id, deep_by_slug):
    """Place each in-depth link at the end of the section it expands on."""
    for slug, (owner, heading) in LINKS["inline"].items():
        if owner != lesson_id:
            continue
        start = re.search(rf"<h([23])[^>]*>{re.escape(heading)}</h\1>", body)
        assert start, f"{lesson_id}: no section called {heading}"
        after = re.search(r"<h[23]\b", body[start.end():])
        at = start.end() + after.start() if after else len(body)
        body = body[:at] + callout(deep_by_slug[slug]) + "\n" + body[at:]
    return body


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
                  [("index.html", "Lessons"), ("roles.html", "Roles"), ("animations.html", "Animations"), ("deep.html", "In depth"), ("projects.html", "Projects"),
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
    deep = load_deep()
    deep_by_slug = {d["slug"]: d for d in deep}
    story = stories()
    deep_gif = {d["slug"]: story[f"deep/{d['slug']}"][0].strip("{}").removeprefix("gif:") for d in deep}
    assert story.keys() == by_id.keys() | {f"deep/{s}" for s in deep_by_slug}
    for x in lessons:
        x["minutes"] += round(len(story[x["id"]][1].split()) / 180)
    assert SCENES.keys() == by_id.keys() | set(filter(None, deep_gif.values()))
    assert deep_by_slug.keys() == LINKS["inline"].keys()
    assert all(d["lessons"][0] == LINKS["inline"][d["slug"]][0] for d in deep)
    assert LINKS["related"].keys() == LINKS["refs"].keys() == by_id.keys()
    for target in LINKS["terms"].values():
        assert target in by_id or target[5:] in deep_by_slug, target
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
<p class="lede">{len(lessons)} lessons drawn from the skills that {len(ROLES)} current AI roles ask for, with the background that job postings leave out. Each one starts with a story from everyday life and an <a href="animations.html">animation</a>.</p>
<div class="picker" role="group" aria-label="Choose a role"><button type="button" data-role="" aria-pressed="true">All lessons</button>{picker}</div>
<p id="status" aria-live="polite"></p>
{listing}
<script type="application/json" id="foci">{foci}</script>
</main>""", "Lessons, runnable labs and interview questions for AI platform, agent, inference and governance roles.", "index.html")

    # Lessons
    for i, x in enumerate(lessons):
        body = md(re.sub(r"\{\{lab:(\w+)\}\}", lab, x["main"]))
        assert "{{lab" not in body
        body = insert_callouts(crosslink(body, x["id"], "../", by_id), x["id"], deep_by_slug)
        heading, text = story[x["id"]]
        intro, rest = text.split("\n|", 1)
        body = (f'<h2 id="real-life">In real life: {heading}</h2>{md(intro)}{animation(x["id"])}'
                f'{md("|" + rest)}{body}')
        mine = "".join(f'<li><a href="../deep/{d["slug"]}.html">{d["title"]}</a>: {d["summary"]}</li>' for d in deep if x["id"] in d["lessons"])
        related = "".join(f'<li><a href="{by_id[i]["slug"]}.html">{by_id[i]["title"]}</a>: {why}</li>' for i, why in LINKS["related"][x["id"]].items())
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
<h2 id="deeper">Go deeper</h2><h3>In-depth pages</h3><ul>{mine}</ul>
<h3>Related lessons</h3><ul>{related}</ul>{references([x['id']])}
</article>
<button type="button" class="done" data-done="{x['id']}" aria-pressed="false">Mark as done</button>
<nav class="pager" aria-label="Previous and next">{prev}{nxt}</nav></main></div>""", x["summary"])

    # In-depth pages
    for i, d in enumerate(deep):
        body = crosslink(md(re.sub(r"\{\{lab:(\w+)\}\}", lab, d["body"])), f"deep/{d['slug']}", "../", by_id)
        gif = deep_gif[d["slug"]]
        body = (f'<div class="story"><p class="story-head">In real life</p>{md(story["deep/" + d["slug"]][1])}</div>'
                f'{animation(gif) if gif else ""}{body}')
        if not gif:
            first = by_id[d["lessons"][0]]
            body = body.replace("</div>", f'<p>Watch it move: <a href="../lessons/{first["slug"]}.html#real-life">{SCENES[first["id"]]["title"]}</a></p></div>', 1)
        back = " and ".join(f'<a href="../lessons/{by_id[n]["slug"]}.html">{by_id[n]["title"]}</a>' for n in d["lessons"])
        near = [n for n in dict.fromkeys(k for l in d["lessons"] for k in LINKS["related"][l]) if n not in d["lessons"]]
        others = [o for n in near for o in deep if o["lessons"][0] == n][:4]
        more = "".join(f'<li><a href="{o["slug"]}.html">{o["title"]}</a>: {o["summary"]}</li>' for o in others)
        prev = f'<a rel="prev" href="{deep[i-1]["slug"]}.html">← {deep[i-1]["title"]}</a>' if i else "<span></span>"
        nxt = f'<a rel="next" href="{deep[i+1]["slug"]}.html">{deep[i+1]["title"]} →</a>' if i + 1 < len(deep) else '<a href="../projects.html">Choose a project →</a>'
        page(f"deep/{d['slug']}.html", d["title"], f"""
<main id="main"><article><p class="crumb"><a href="../deep.html">In depth</a></p>
<h1>{d['title']}</h1><p class="lede">{d['summary']}</p>
<p class="meta">{d['minutes']} min read. Read first: {back}</p>
{body}
<h2 id="more">Keep going</h2><h3>Related in-depth pages</h3><ul>{more}</ul>{references(d['lessons'])}
</article><nav class="pager" aria-label="Previous and next">{prev}{nxt}</nav></main>""", d["summary"])
    index = ""
    for g in groups:
        rows = "".join(f'<li><a href="deep/{d["slug"]}.html">{d["title"]}</a><p>{d["summary"]}</p>'
                       f'<span class="min">{d["minutes"]} min, builds on <a href="lessons/{by_id[d["lessons"][0]]["slug"]}.html">{by_id[d["lessons"][0]]["title"]}</a></span></li>'
                       for d in deep if by_id[d["lessons"][0]]["group"] == g)
        index += f'<section class="group"><h2>{g}</h2><ol>{rows}</ol></section>'
    page("deep.html", "In depth", f"""<main id="main" class="wide"><h1>In depth</h1>
<p class="lede">One concept per page, with worked numbers, failure cases and questions to check yourself. Read the matching lesson first.</p>{index}</main>""",
         "In-depth explanations of the key concepts in AI engineering.", "deep.html")

    # Animations
    cards = ""
    for g in groups:
        tiles = "".join(f'<li><a href="lessons/{x["slug"]}.html#real-life">{picture(x["id"], "", still=True)}{SCENES[x["id"]]["title"]}</a><p>{x["title"]}</p></li>'
                        + "".join(f'<li><a href="deep/{d["slug"]}.html">{picture(deep_gif[d["slug"]], "", still=True)}{SCENES[deep_gif[d["slug"]]]["title"]}</a><p>{d["title"]}</p></li>'
                                  for d in deep if deep_gif[d["slug"]] and d["lessons"][0] == x["id"])
                        for x in lessons if x["group"] == g)
        cards += f'<h2>{g}</h2><ul class="tiles">{tiles}</ul>'
    page("animations.html", "Animations", f"""<main id="main" class="wide"><h1>Pizza, barbers and sneaky letters</h1>
<p class="lede">Every lesson opens with an everyday story and a short animation. Pick one to watch it and read how it maps to the real system.</p>{cards}</main>""",
         "Short animations that explain AI engineering ideas through everyday life.", "animations.html")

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
    projects = crosslink(md((ROOT / "content/projects.md").read_text()), "", "", by_id)
    for name, ids in LINKS["projects"].items():
        lessons_html = ", ".join(f'<a href="lessons/{by_id[n]["slug"]}.html">{by_id[n]["title"]}</a>' for n in ids)
        deep_html = ", ".join(f'<a href="deep/{d["slug"]}.html">{d["title"]}</a>' for d in deep if d["lessons"][0] in ids)
        heading = re.search(rf"<h2[^>]*>{name}</h2>", projects)
        projects = (projects[:heading.end()] + f'<p class="deeper"><strong>Learn first:</strong> {lessons_html}.<br>'
                    f'<strong>In depth:</strong> {deep_html}.</p>' + projects[heading.end():])
    page("projects.html", "Projects", f'<main id="main"><h1>Projects</h1>{projects}</main>',
         "Six portfolio projects for AI engineering roles.", "projects.html")
    allq = "".join(f'<h2><a href="lessons/{x["slug"]}.html">{x["title"]}</a></h2>{questions(x["qa"])}<p class="min">In depth: ' + ", ".join(f'<a href="deep/{d["slug"]}.html">{d["title"]}</a>' for d in deep if d["lessons"][0] == x["id"]) + "</p>" for x in lessons)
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
    shutil.copytree(ROOT / "content/gifs", OUT / "assets/gifs", dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.json"))
    (OUT / ".nojekyll").write_text("")
    print(f"{len(lessons)} lessons, {len(deep)} in-depth pages, {total} questions, {len(ROLES)} roles")


if __name__ == "__main__":
    build()
