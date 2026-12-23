"""Make this profile show whatever project jasonindata.com is featuring.

usage: sync.py page.html   (the site's rendered HTML)
"""
import html
import importlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "scenes"))

GH = "https://github.com/Thespaceblade/"
# title on the site: (link, one line, scene)
PROJECTS = {
    "616 NYC": ("https://616nyc.jasonindata.com", "the MCU's New York, on a real 3D model of the city", "nyc616"),
    "F1 Corner Analysis": ("https://f1.jasonindata.com", "corner entry, apex and exit telemetry for every race", "f1_lap"),
    "Flappy Fly": (GH + "flappy-fly", "teaching a fruit-fly connectome to play Flappy Bird", "flow"),
    "SQL Lineage Engine": (GH + "SQL-Column-Extractor", "column lineage across five SQL dialects", "flow"),
}
ALWAYS = ("[TarHeelRatings](https://chromewebstore.google.com/detail/tarheelratings/cgjnhcegedkmibkaonhkomledeobanbe)",
          "RateMyProfessors inside UNC course registration")


def main():
    found = re.search(r'aria-label="Featured project: ([^"]{1,80})"', Path(sys.argv[1]).read_text(errors="replace"))
    if not found:
        sys.exit("No featured project found on the site; leaving the profile as it is.")
    title = html.unescape(found.group(1)).strip()
    if not re.fullmatch(r"[\w .,:'&+/-]+", title):
        sys.exit(f"Unexpected project title: {title!r}")
    link, _, scene = PROJECTS.get(title, ("https://jasonindata.com", "", "flow"))
    render = importlib.import_module(scene).render
    for theme in ("dark", "light"):
        (ROOT / f"featured-{theme}.svg").write_text(render(theme, {"title": title}))
    rows = [f"**[{t}]({p[0]})** &nbsp; {p[1]}" for t, p in PROJECTS.items()] + [f"**{ALWAYS[0]}** &nbsp; {ALWAYS[1]}"]
    (ROOT / "README.md").write_text(f'''<a href="{link}">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="featured-dark.svg">
    <img src="featured-light.svg" width="100%" alt="Featured project: {html.escape(title)}">
  </picture>
</a>

{"<br>".join(chr(10) + r if i else r for i, r in enumerate(rows))}

[jasonindata.com](https://jasonindata.com)
''')
    print("featured:", title)


if __name__ == "__main__":
    main()
