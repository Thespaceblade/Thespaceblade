"""616 NYC: Midtown Manhattan rises in the order it was really built."""
import json
import math
from pathlib import Path

W, H = 880, 440
LOOP, START, END = 26.0, 0.03, 0.74  # seconds; share of the loop spent building
Y0, Y1 = 1890, 2026
YAW, PITCH, K, TALL = math.radians(-24), math.radians(17), 0.232, 1.12
CX, CY = 452, 318
THEMES = {
    "dark": dict(bg="#0b0f17", line="#30363d", ink="#e6edf3", dim="#8b949e", hot="#ffb454", beam="#7fd4ff",
                 lot="#131a25", left=.62, right=.38, top=1.0, lift=0),
    "light": dict(bg="#f7f9fc", line="#d1d9e0", ink="#1f2328", dim="#59636e", hot="#e07b00", beam="#0a84c6",
                  lot="#e9edf3", left=.86, right=.68, top=1.0, lift=.42),
}
ERAS = [(1890, (168, 98, 74)), (1928, (196, 164, 118)), (1962, (112, 128, 152)), (1990, (92, 134, 176)), (2026, (104, 190, 226))]


def when(year):
    """Share of the loop at which a year is reached; later decades get more room."""
    f = max(0, min(1, (year - Y0) / (Y1 - Y0)))
    return START + (END - START) * f


def project(u, v):
    x = u * math.cos(YAW) + v * math.sin(YAW)
    d = -u * math.sin(YAW) + v * math.cos(YAW)
    return CX + K * x, CY - K * d * math.sin(PITCH), d


def era(year, shade, lift):
    """Brick, then limestone, then steel, then glass."""
    year = max(ERAS[0][0], min(ERAS[-1][0], year))
    for (y0, a), (y1, b) in zip(ERAS, ERAS[1:]):
        if year <= y1:
            f = (year - y0) / (y1 - y0)
            return tuple(((p + (q - p) * f) * (1 - lift) + 255 * lift) * shade for p, q in zip(a, b))


def tint(rgb, bg, far):
    b = tuple(int(bg[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(c + (q - c) * far):02x}" for c, q in zip(rgb, b))


def render(theme, project_info):
    c = THEMES[theme]
    data = json.loads(Path(__file__).with_name("616-nyc.json").read_text())
    boxes = []
    for year, h, corners, tag in data:
        pts = [project(u, v) for u, v in corners]
        if min(p[0] for p in pts) < 22 or max(p[0] for p in pts) > W - 22 or max(p[1] for p in pts) > H - 26:
            continue
        boxes.append((sum(p[2] for p in pts) / 4, year, h, pts, tag))
    boxes.sort(key=lambda b: -b[0])
    far0, near0 = boxes[0][0], boxes[-1][0]

    years = sorted({b[1] for b in boxes})
    css = []
    for y in years:
        a = 100 * when(y)
        css.append(f"@keyframes g{y}{{0%,{a:.2f}%{{transform:var(--z);opacity:0;animation-timing-function:cubic-bezier(.16,1,.3,1)}}{a + .4:.2f}%{{opacity:1}}{a + 7:.2f}%,94%{{transform:none;opacity:1;animation-timing-function:cubic-bezier(.7,0,.84,0)}}99%,100%{{transform:var(--z);opacity:0}}}}"
                   f"@keyframes l{y}{{0%,{a:.2f}%{{opacity:0}}{a + 1.2:.2f}%{{opacity:.95}}{a + 11:.2f}%,100%{{opacity:0}}}}"
                   f".g{y}{{animation-name:g{y}}}.l{y}{{animation-name:l{y}}}")

    lots, body = [], []
    for depth, year, h, pts, tag in boxes:
        far = 0.62 * (depth - near0) / (far0 - near0)
        hp = h * K * TALL
        xy = [(p[0], p[1]) for p in pts]
        lots.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in xy) + "Z")
        lo, hi = min(range(4), key=lambda i: xy[i][0]), max(range(4), key=lambda i: xy[i][0])
        base = max((i for i in range(4) if i not in (lo, hi)), key=lambda i: xy[i][1])
        g = []
        for (x0, yb0), (x1, yb1), side in ((xy[lo], xy[base], "left"), (xy[base], xy[hi], "right")):
            w = x1 - x0
            if w < 0.3:
                continue
            m = f"matrix(1 {(yb1 - yb0) / w:.3f} 0 1 {x0:.1f} {yb0:.1f})"
            r = f'y="{-hp:.1f}" width="{w + .25:.1f}" height="{hp:.1f}"'
            g.append(f'<g transform="{m}"><rect class="b w g{year}" {r} fill="{tint(era(year, c[side], c["lift"]), c["bg"], far)}"/></g>')
        roof = "M" + "L".join(f"{x:.1f} {y - hp:.1f}" for x, y in xy) + "Z"
        g.append(f'<g class="b g{year}" style="--z:translateY({hp:.1f}px)"><path d="{roof}" fill="{tint(era(year, c["top"], c["lift"]), c["bg"], far)}"/>'
                 f'<path class="b l{year}" d="{roof}" fill="{c["hot"]}"/></g>')
        body.append("".join(g))
        if tag == 200:
            x, y = sum(p[0] for p in xy) / 4, sum(p[1] for p in xy) / 4 - hp
            body.append(f'<g class="b beam" style="transform-origin:{x:.1f}px {y:.1f}px"><path d="M{x - 5:.1f} {y:.1f}V0h10V{y:.1f}Z" opacity=".16"/>'
                        f'<path d="M{x - 1.1:.1f} {y:.1f}V0h2.2V{y:.1f}Z"/></g>')

    n = Y1 - Y0
    strip = "".join(f'<text x="836" y="{66 + 40 * i}" text-anchor="end">{Y0 + i}</text>' for i in range(n + 1))
    a, b = 100 * START, 100 * END
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Featured project: {project_info["title"]}. Midtown Manhattan rises building by building, in the order it was built, from {Y0} to {Y1}.</title>
<style>
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
.b{{animation-duration:{LOOP}s;animation-iteration-count:infinite;animation-fill-mode:both}}
.w{{--z:scaleY(0);transform-origin:0 0}}
.years{{font-size:34px;font-weight:300;letter-spacing:1px;fill:{c["ink"]};font-variant-numeric:tabular-nums;animation:roll {LOOP}s infinite}}
@keyframes roll{{0%,{a:.2f}%{{transform:none;animation-timing-function:steps({n})}}{b:.2f}%,97%{{transform:translateY({-40 * n}px);animation-timing-function:step-end}}100%{{transform:none}}}}
.beam{{fill:{c["beam"]};animation-name:beam}}
@keyframes beam{{0%,{b + 3:.2f}%{{transform:scaleY(0);opacity:1;animation-timing-function:cubic-bezier(.16,1,.3,1)}}{b + 8:.2f}%,89%{{transform:none;opacity:1}}93%,100%{{transform:none;opacity:0}}}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{.b,.years{{animation:none}}[class*="b l"]{{opacity:0}}.years{{transform:translateY({-40 * n}px)}}}}
</style>
<defs><clipPath id="y"><path d="M700 34h150v40H700z"/></clipPath><clipPath id="f"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8"/></clipPath></defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="8" fill="{c["bg"]}" stroke="{c["line"]}"/>
<g clip-path="url(#f)"><path d="{"".join(lots)}" fill="{c["lot"]}"/>
{"".join(body)}</g>
<text x="44" y="46" font-size="12" fill="{c["dim"]}">Featured project</text>
<text x="44" y="78" font-size="28" font-weight="600" fill="{c["ink"]}">{project_info["title"]}</text>
<g clip-path="url(#y)"><g class="years">{strip}</g></g>
</svg>
'''
