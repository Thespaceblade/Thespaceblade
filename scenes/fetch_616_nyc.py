"""Condense NYC Open Data's building footprints into scenes/616-nyc.json.

usage: fetch_616_nyc.py footprints.json
Source: https://data.cityofnewyork.us/resource/5zhs-2jue.json
"""
import json
import math
import sys
from pathlib import Path

LAT, LON, AXIS = 40.7536, -73.9790, math.radians(29)  # Midtown, avenue bearing

# Hand corrections to the source data, by building number.
YEARS = {
    1023728: 2021,  # 111 West 57th: dated by the landmark hall at its base
    1025451: 2006,  # Hearst Tower: dated by its 1928 base
}
UNVERIFIED = {1090495, 1082746}  # tall towers dated to the 1920s; left out
# Missing at full height in the source: (year, metres, lat, lon, along avenue, across)
ADDED = [
    (1963, 246, 40.7534, -73.9767, 40, 105, 200),  # 200 Park Avenue
    (2025, 423, 40.7559, -73.9755, 60, 110, 270),  # 270 Park Avenue
]


def local(lat, lon):
    """Metres uptown and metres west of Midtown's centre."""
    e, n = (lon - LON) * 84390, (lat - LAT) * 111050
    return e * math.sin(AXIS) + n * math.cos(AXIS), -e * math.cos(AXIS) + n * math.sin(AXIS)


def rect(pts):
    best = None
    for k in range(0, 90, 3):
        a = math.radians(k)
        c, s = math.cos(a), math.sin(a)
        us, vs = [x * c + y * s for x, y in pts], [-x * s + y * c for x, y in pts]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
            best = (area, [(u * c - v * s, u * s + v * c) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
    return best[1]


out = []
for b in json.load(open(sys.argv[1])):
    year, h = int(float(b.get("construction_year") or 0)), float(b["height_roof"]) * 0.3048
    year = YEARS.get(int(float(b["bin"])), year)
    if year < 1800 or int(float(b["bin"])) in UNVERIFIED:
        continue
    pts = []
    for lon, lat in max(b["the_geom"]["coordinates"], key=lambda p: len(p[0]))[0]:
        pts.append(local(lat, lon))
    r = rect(pts)
    cu, cv = sum(p[0] for p in r) / 4, sum(p[1] for p in r) / 4
    if -1750 < cu < 1750 and -1500 < cv < 1900:
        out.append([year, round(h), [[round(u), round(v)] for u, v in r], int(float(b["bin"]))])
for year, h, lat, lon, du, dv, tag in ADDED:
    u, v = local(lat, lon)
    out.append([year, h, [[round(u + a * du / 2), round(v + b * dv / 2)] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], tag])
out.sort(key=lambda b: -b[1])
print(len(out), "buildings; keeping the tallest 460")
Path(__file__).with_name("616-nyc.json").write_text(json.dumps(out[:460], separators=(",", ":")))
