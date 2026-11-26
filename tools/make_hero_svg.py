"""Inline the thesis cover drawing into site/index.html as a theme-aware, staged SVG.

    py -3 tools/make_hero_svg.py <path to Kappa/kappa_workspace/talks/lic_assets>

Reuses classify() and SRC from lic_assets/make_vehicle_builds.py (read-only), so the
categories match the presentation builds. Each drawn element gets its category as a class
(truck, lines, ghost, arc, vel, force, bell; halos also get "halo"). Colours stay as
presentation attributes; the page CSS remaps them for dark mode with attribute selectors.
The result replaces everything between <!-- hero:start --> and <!-- hero:end -->.
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

lic = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(lic))
import make_vehicle_builds as mvb  # noqa: E402

NS = mvb.NS
SITE = Path(__file__).resolve().parents[1] / "site" / "index.html"

tree = ET.parse(mvb.SRC)
root = tree.getroot()
cat = mvb.classify(root)
in_halo = {e for g in root.iter() if g.get("id") == "annot_halo" for e in g.iter()}

colors = Counter()
for e, c in cat.items():
    cls = c + (" halo" if e in in_halo or e.get("id") == "fill_Psi_ghost_dot" else "")
    e.set("class", cls)
    for a in ("stroke", "fill"):
        if e.get(a) not in (None, "none"):
            colors[(a, e.get(a), "halo" in cls)] += 1

# drop editor-only attributes and ids
INK = "{http://www.inkscape.org/namespaces/inkscape}"
for e in root.iter():
    for k in [k for k in e.attrib if k.startswith(INK) or k == "id"]:
        del e.attrib[k]

w, h = root.get("width"), root.get("height")
for k in ("width", "height", "version"):
    root.attrib.pop(k, None)
root.set("viewBox", f"0 0 {w} {h}")
root.set("class", "hero")
root.set("role", "img")
root.set("aria-labelledby", "hero-t")
title = ET.Element(f"{{{NS}}}title", {"id": "hero-t"})
title.text = ("Tractor-semitrailer drawing showing the articulation angle, the lateral velocities, "
              "the coupling force in the fifth wheel, and the uncertainty of the angle estimate.")
root.insert(0, title)

ET.register_namespace("", NS)
svg = ET.tostring(root, encoding="unicode")
svg = re.sub(r"(\d+\.\d)\d+", r"\1", svg)          # 0.1 px precision on a 1920 px canvas
svg = re.sub(r">\s+<", "><", svg)
svg = svg.replace(' xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"', "")

html = SITE.read_text(encoding="utf-8")
new, n = re.subn(r"(<!-- hero:start -->).*?(<!-- hero:end -->)", lambda m: m[1] + svg + m[2], html, flags=re.S)
if n != 1:
    raise SystemExit("hero markers not found exactly once in index.html")
SITE.write_text(new, encoding="utf-8")

print(f"svg {len(svg)} bytes; categories {dict(Counter(c.split()[0] for c in (e.get('class') for e in cat)))}")
for (a, v, halo), k in sorted(colors.items()):
    print(f"  {a:6} {v:22} halo={halo!s:5} x{k}")
