"""Inline libraries, map and data into one self-contained HTML file: dist/index.html"""
import os
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, "src", "index.html")).read()
rep = {
    "/*__D3__*/": open(os.path.join(H, "vendor", "d3", "dist", "d3.min.js")).read(),
    "/*__TOPO__*/": open(os.path.join(H, "vendor", "topojson-client", "dist", "topojson-client.min.js")).read(),
    "/*__WORLD__*/": open(os.path.join(H, "vendor", "world-atlas", "countries-110m.json")).read(),
    "/*__DATA__*/": open(os.path.join(H, "data", "data.json")).read(),
}
for k, v in rep.items():
    assert k in src, k
    src = src.replace(k, v)
os.makedirs(os.path.join(H, "dist"), exist_ok=True)
open(os.path.join(H, "index.html"), "w").write(src)
print("dist/index.html", round(len(src) / 1024), "KB")
