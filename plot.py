"""Regenerate the vector figure with Python 3.10+; the verifier is read-only."""
from math import log10
from verify import projections, ROOT

s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 520" role="img" aria-labelledby="t d">',
     '<title id="t">Which sky direction matches the recorded velocity correction?</title>',
     '<desc id="d">For moving targets the X projection matches best. In the six fixed controls the reference direction matches best. Both panels show the same exposures.</desc>',
     '<rect width="1040" height="520" fill="#FAFCFE"/>',
     '<g font-family="system-ui, sans-serif" fill="#15344A">']


def label(x, y, text, size=15, bold=400, align="start", color="#15344A"):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}" text-anchor="{align}" fill="{color}">{text}</text>')


def line(x, t, y, b, color, width=1):
    s.append(f'<path d="M{x} {t} L{y} {b}" stroke="{color}" stroke-width="{width}"/>')


def px(i):
    return 218+(i+4)*86


rows = projections()
label(40, 43, "JWST   /   NIRSpec + MIRI      •      68 exposures", 16, 600, color="#136A70")
label(40, 87, "Which projection matches the recorded velocity correction?", 27, 700)
label(40, 122, "Absolute difference in m/s on a logarithmic scale. Values farther left agree more closely.", 17)
for i in range(-4, 6):
    x = px(i)
    line(x, 162, x, 411, "#99ADBD" if i == 0 else "#DFE7EE")
    label(x, 434, f"{10**i:,.4f}".rstrip("0").rstrip("."), 13, 500, "middle")
for y, kind, caption in [(222, "MOVING", "Moving targets"), (350, "FIXED", "Fixed controls")]:
    pairs = [(abs(a), abs(b)) for row,a,b in rows if row["TARGTYPE"] == kind]
    label(40, y-3, caption, 18, 700)
    label(40, y+24, str(len(pairs))+" exposures", 15)
    for j, (color, name) in enumerate([("#B64726", "Reference"), ("#047473", "X axis")]):
        yy = y-28+56*j
        bins = []
        for val in sorted((v[j] for v in pairs)):
            x = px(log10(val))
            slot = min(range(8), key=lambda z: sum(abs(a-x)<8 and m == z for a,m in bins))
            bins.append((x,slot))
            dy = (slot+1)//2 * (1 if slot%2 else -1) * 4
            s.append(f'<circle cx="{x:.2f}" cy="{yy+dy}" r="4.3" fill="{color}" fill-opacity=".63"/>')
        mid = .5*(bins[0][0]+bins[-1][0])
        label(mid, yy-20, name, 14, 600, "middle", color)
line(40, 457, 1000, 457, "#CBD8E0")
label(40, 488, "Each exposure appears once per projection. Dots can overlap. Two offset controls are discussed separately.", 15)
s.append("</g></svg>")
(ROOT/"projection.svg").write_text("\n".join(s)+"\n",encoding="utf8",newline="\n")
