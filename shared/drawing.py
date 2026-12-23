"""Helpers for every room's drawing script. Units: inches. One script draws one sheet.

`size` writes a dimension marked VERIFY. Once a size is confirmed, use `dim` with your own label.
"""
from pathlib import Path

import ezdxf
from ezdxf.addons.drawing import matplotlib
from ezdxf.enums import TextEntityAlignment as Align

PLANS = " FROM 2015 PLANS, VERIFY"  # for sizes read off the plans, which the house may not match

doc = ezdxf.new(setup=True)
msp = doc.modelspace()
doc.layers.add("DASHED", linetype="DASHED")
dashed = {"layer": "DASHED", "ltscale": 8}

def text(s, x, y, h=2.2):
    msp.add_text(s, height=h).set_placement((x, y), align=Align.MIDDLE_CENTER)

def dim(p1, p2, base, angle=0, label="<>\""):
    msp.add_linear_dim(
        base=base, p1=p1, p2=p2, angle=angle, dimstyle="EZDXF", text=label,
        override={"dimtxt": 2.2, "dimasz": 1.5, "dimexe": 1, "dimexo": 1,
                  "dimlfac": 1, "dimdec": 0},
    ).render()

def inches(v):
    eighths = round(v * 8)
    whole, part = divmod(eighths, 8)
    frac = {0: "", 1: "1/8", 2: "1/4", 3: "3/8", 4: "1/2", 5: "5/8", 6: "3/4", 7: "7/8"}[part]
    return "-".join(p for p in (str(whole) if whole or not frac else "", frac) if p) + '"'

def feet(v):
    whole = int((round(v * 8)) // 96)
    return (f"{whole}'-" if whole else "") + inches(v - whole*12)

def left(s, x, y, h=2.0):
    msp.add_text(s, height=h).set_placement((x, y), align=Align.MIDDLE_LEFT)

def box(x0, y0, x1, y1, **attribs):
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs=attribs)

def note(s, at, to, h=2.0):
    """Text at `to`, with a line to the point `at`."""
    msp.add_line(at, (to[0] - 1, to[1]))
    left(s, *to, h)

def size(p1, p2, base, angle=0):
    d = abs(p2[0] - p1[0]) if angle == 0 else abs(p2[1] - p1[1])
    dim(p1, p2, base, angle, inches(d) + " VERIFY")

def notes(x, y, lines):
    for i, line in enumerate(["NOTES", *lines]):
        left(line, x, y-3.8*i, 2.0)

def save(script):
    """Writes the DXF and PDF, and a PNG for a quick look, beside the drawing script."""
    out = Path(script)
    doc.saveas(out.with_suffix(".dxf"))
    for kind, more in ((".pdf", {}), (".png", {"dpi": 220})):
        matplotlib.qsave(msp, str(out.with_suffix(kind)), bg="#FFFFFF", **more)
