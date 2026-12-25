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
# title on the site: (link, what it is, media or scene). Media is a recorded reel in media/; a scene is drawn by scenes/.
PROJECTS = {
    "616 NYC": ("https://616nyc.jasonindata.com", "Every MCU moment in New York, on a real 3D model of the city", "media/616-nyc"),
    "F1 Corner Analysis": ("https://f1.jasonindata.com", "Entry, apex and exit telemetry for every corner of a lap", "f1_lap"),
    "Flappy Fly": (GH + "flappy-fly", "Teaching a fruit fly's real brain wiring to play Flappy Bird", "flow"),
    "TarHeelRatings": ("https://chromewebstore.google.com/detail/tarheelratings/cgjnhcegedkmibkaonhkomledeobanbe",
                       "Professor ratings right inside UNC class registration", "flow"),
    "SQL Lineage Engine": (GH + "SQL-Column-Extractor", "Traces where every column comes from, in five SQL dialects", "flow"),
}

ABOUT = """### Hi, I'm Jason

I study data science at UNC Chapel Hill, and I'm an incoming data science analyst at Wells Fargo.
I like finding the structure in things, whether that's a race lap, a fruit fly's brain or a city, and building something you can play with.
Away from the keyboard, I'm usually at a different one: I play piano and once ran a community piano academy."""


def grid(featured):
    """The other projects, two to a row."""
    cells = [f'    <td width="500" valign="top"><b><a href="{p[0]}">{t}</a></b><br>{p[1]}</td>' for t, p in PROJECTS.items() if t != featured][:4]
    rows = ["  <tr>\n" + "\n".join(cells[i:i + 2]) + "\n  </tr>" for i in range(0, len(cells), 2)]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def picture(title, scene):
    alt = f'alt="Featured project: {html.escape(title)}" width="100%"'
    if scene.startswith("media/"):
        return f'''<source media="(prefers-reduced-motion: reduce)" srcset="{scene}.jpg">
    <source type="image/avif" srcset="{scene}.avif">
    <img src="{scene}.webp" {alt}>'''
    render = importlib.import_module(scene).render
    for theme in ("dark", "light"):
        (ROOT / f"featured-{theme}.svg").write_text(render(theme, {"title": title}))
    return f'''<source media="(prefers-color-scheme: dark)" srcset="featured-dark.svg">
    <img src="featured-light.svg" {alt}>'''


def main():
    found = re.search(r'aria-label="Featured project: ([^"]{1,80})"', Path(sys.argv[1]).read_text(errors="replace"))
    if not found:
        sys.exit("No featured project found on the site; leaving the profile as it is.")
    title = html.unescape(found.group(1)).strip()
    if not re.fullmatch(r"[\w .,:'&+/-]+", title):
        sys.exit(f"Unexpected project title: {title!r}")
    link, _, scene = PROJECTS.get(title, ("https://jasonindata.com", "", "flow"))
    (ROOT / "README.md").write_text(f'''{ABOUT}

### Featured project

<a href="{link}">
  <picture>
    {picture(title, scene)}
  </picture>
</a>

### More projects

{grid(title)}

Everything else is at [jasonindata.com](https://jasonindata.com).
''')
    print("featured:", title)


if __name__ == "__main__":
    main()
