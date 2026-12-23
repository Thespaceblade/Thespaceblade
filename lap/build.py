"""Draws the profile card: one real F1 qualifying lap, replayed at real speed.

Position and speed come from OpenF1 (lap.json). Run `python3 lap/build.py`
to regenerate dark.svg and light.svg. Standard library only.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
W, H = 880, 420
THEMES = {
    "dark": dict(bg="#0d1117", line="#30363d", ink="#e6edf3", dim="#7d8590", track="#30363d", hot="#7bafd4", car="#ffffff"),
    "light": dict(bg="#ffffff", line="#d1d9e0", ink="#1f2328", dim="#59636e", track="#d1d9e0", hot="#2f7fb5", car="#13294b"),
}
INFO = [
    ("school", "UNC-Chapel Hill, Data Science"),
    ("focus", "applied ML, statistical modeling"),
    ("builds", "data systems, end to end"),
    ("writes", "Python, R, SQL, TypeScript, C"),
    ("site", "jasonindata.com"),
]


def interp(rows, t, col):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / ((b[0] - a[0]) or 1)
            return a[col] + f * (b[col] - a[col])
    return rows[0][col] if t < rows[0][0] else rows[-1][col]


def build(theme, d):
    c, T = THEMES[theme], d["lap"]
    n = 300
    ts = [T * i / n for i in range(n + 1)]
    raw = [(interp(d["loc"], t, 1), -interp(d["loc"], t, 2)) for t in ts]
    raw[-1] = raw[0]

    x0, y0, bw, bh = 44, 66, 340, 236
    xs, ys = [p[0] for p in raw], [p[1] for p in raw]
    k = min(bw / (max(xs) - min(xs)), bh / (max(ys) - min(ys)))
    ox = x0 + (bw - k * (max(xs) - min(xs))) / 2
    oy = y0 + (bh - k * (max(ys) - min(ys))) / 2
    pts = [(ox + k * (x - min(xs)), oy + k * (y - min(ys))) for x, y in raw]
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    frac = [v / cum[-1] for v in cum]
    keys = ";".join(f"{i / n:.4f}" for i in range(n + 1))
    prog = ";".join(f"{f:.4f}" for f in frac)
    left = ";".join(f"{1 - f:.4f}" for f in frac)
    anim = f'dur="{T}s" repeatCount="indefinite" calcMode="linear" keyTimes="{keys}"'

    sx, sw, sy, sh = 44, 792, 388, 44
    speed = [interp(d["car"], t, 1) for t in ts]
    trace = "M" + "L".join(f"{sx + sw * i / n:.1f} {sy - sh * (v - 60) / 290:.1f}" for i, v in enumerate(speed))

    steps = round(T)
    ticks = []
    for i in range(steps):
        a, b = i / steps, (i + 1) / steps
        v = round(interp(d["car"], T * a, 1))
        times, vals = ("0;%.4f" % b, "1;0") if i == 0 else ("0;%.4f;%.4f" % (a, min(b, 1)), "0;1;0")
        ticks.append(f'<text class="big live" x="836" y="318" text-anchor="end" opacity="0">{v}'
                     f'<animate attributeName="opacity" calcMode="discrete" dur="{T}s" repeatCount="indefinite" keyTimes="{times}" values="{vals}"/></text>')

    rows = "".join(
        f'<text x="452" y="{136 + 27 * i}" class="hot">{a}</text><text x="536" y="{136 + 27 * i}" class="ink">{b}</text>'
        for i, (a, b) in enumerate(INFO))
    m, s = divmod(T, 60)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Jason Charwin. Data Science at UNC-Chapel Hill. A car replays Max Verstappen's {int(m)}:{s:06.3f} qualifying lap at Spa 2026 from real telemetry.</title>
<style>
text{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;font-size:14px}}
.ink{{fill:{c["ink"]}}}.dim{{fill:{c["dim"]}}}.hot{{fill:{c["hot"]}}}.s{{font-size:12px}}
.big{{font-size:26px;fill:{c["ink"]}}}
.cur{{animation:b 1.1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.live{{display:none}}.cur{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="8" fill="{c["bg"]}" stroke="{c["line"]}"/>
<text x="44" y="42" class="s dim">spa-francorchamps / qualifying 2026</text>
<text x="452" y="78"><tspan class="hot">jason@unc</tspan><tspan class="dim"> ~ $ </tspan><tspan class="ink">whoami</tspan></text>
<path d="M452 98H836" stroke="{c["line"]}"/>
{rows}
<path d="{path}Z" fill="none" stroke="{c["track"]}" stroke-width="5" stroke-linejoin="round"/>
<path class="live" d="{path}" fill="none" stroke="{c["hot"]}" stroke-width="2.5" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" {anim} values="{left}"/></path>
<circle class="live" r="5.5" fill="{c["car"]}" stroke="{c["hot"]}" stroke-width="2"><animateMotion {anim} keyPoints="{prog}" path="{path}"/></circle>
<text x="452" y="306" class="s dim">{d["driver"][0]} {int(m)}:{s:06.3f}</text>
<text x="452" y="323" class="s dim">real telemetry, real time<tspan class="hot cur"> _</tspan></text>
{"".join(ticks)}
<text x="836" y="334" class="s dim live" text-anchor="end">km/h</text>
<path d="{trace}" fill="none" stroke="{c["hot"]}" stroke-width="1.5" stroke-linejoin="round"/>
<path class="live" d="M{sx} {sy - sh - 2}V{sy + 6}" stroke="{c["ink"]}"><animateTransform attributeName="transform" type="translate" from="0 0" to="{sw} 0" dur="{T}s" repeatCount="indefinite"/></path>
</svg>
'''


if __name__ == "__main__":
    data = json.loads((HERE / "lap.json").read_text())
    for name in THEMES:
        (HERE / f"{name}.svg").write_text(build(name, data))
