"""Fallback for any project without a scene of its own: slow drifting lines."""
import html
import math

W, H = 880, 300
THEMES = {
    "dark": dict(bg="#0b0f17", line="#30363d", ink="#e6edf3", dim="#8b949e", a="#7bafd4", b="#ffb454"),
    "light": dict(bg="#f7f9fc", line="#d1d9e0", ink="#1f2328", dim="#59636e", a="#2f7fb5", b="#e07b00"),
}


def render(theme, info):
    c, title = THEMES[theme], html.escape(info["title"])
    waves = []
    for i in range(22):
        f = i / 21
        d = "M" + "L".join(f"{x} {190 + 62 * (f - .5) + (12 + 34 * f) * math.sin(math.tau * x / W + f * 2.6) * math.cos(math.tau * x / W * 2 + f):.1f}"
                           for x in range(0, 2 * W + 1, 11))
        waves.append(f'<path d="{d}" stroke="{c["b"] if i == 14 else c["a"]}" opacity="{.9 if i == 14 else .15 + .4 * f:.2f}" style="animation-duration:{34 - 14 * f:.1f}s"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Featured project: {title}</title>
<style>text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
path{{fill:none;stroke-width:1.4;animation:drift linear infinite}}@keyframes drift{{to{{transform:translateX(-{W}px)}}}}
@media (prefers-reduced-motion:reduce){{path{{animation:none}}}}</style>
<defs><clipPath id="f"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8"/></clipPath></defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="8" fill="{c["bg"]}" stroke="{c["line"]}"/>
<g clip-path="url(#f)">{"".join(waves)}</g>
<text x="44" y="46" font-size="12" fill="{c["dim"]}">Featured project</text>
<text x="44" y="78" font-size="28" font-weight="600" fill="{c["ink"]}">{title}</text>
</svg>
'''
