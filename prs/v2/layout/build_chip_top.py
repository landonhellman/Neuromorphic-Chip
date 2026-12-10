import re

DX, DY = -70, -3613
SIDES = {
    "left":   (0, -1, -129,  1,  0, -3131),
    "top":    (1,  0,  265,  0,  1,    25),
    "right":  (0,  1, 3421, -1,  0,  -369),
    "bottom": (-1, 0, 3027,  0, -1, -3525),
}
def xform_pt(t, x, y):
    a, b, c, d, e, f = t
    return a*x + b*y + c, d*x + e*y + f
def xform_box(t, x1, y1, x2, y2):
    px1, py1 = xform_pt(t, x1, y1)
    px2, py2 = xform_pt(t, x2, y2)
    return min(px1, px2), min(py1, py2), max(px1, px2), max(py1, py2)

tcl = [
    "path search +final_layout",
    "load chip_top",
    "box 10 -3452 10 -3452",
    "getcell backprop_core",
    "select clear",
]
def paint(layer, x1, y1, x2, y2):
    tcl.append(f"box {min(x1,x2)} {min(y1,y2)} {max(x1,x2)} {max(y1,y2)}")
    tcl.append(f"paint {layer}")

PIN_MAP = [
    ("Reset",    "left",   3, "in",  "left_3"),
    ("OP.r",     "top",    3, "in",  "top_0"),
    ("OUT.r",    "right",  0, "out", "right_0"),
    ("IN.d[2]",  "right",  1, "in",  "right_1"),
    ("IN.d[0]",  "right",  2, "in",  "right_2"),
    ("OP.d[1]",  "right",  3, "in",  "right_3"),
    ("OUT.a",    "right",  4, "in",  "right_4"),
    ("IN.d[1]",  "right",  5, "in",  "right_5"),
    ("IN.d[3]",  "right",  6, "in",  "right_6"),
    ("OP.a",     "right",  7, "out", "right_7"),
    ("IN.a",     "bottom", 0, "out", "bottom_0"),
    ("IN.r",     "bottom", 1, "in",  "bottom_1"),
    ("OP.d[0]",  "bottom", 2, "in",  "bottom_2"),
    ("OUT.d[3]", "bottom", 4, "out", "bottom_4"),
    ("OUT.d[1]", "bottom", 5, "out", "bottom_5"),
    ("OUT.d[0]", "bottom", 6, "out", "bottom_6"),
    ("OUT.d[2]", "bottom", 7, "out", "bottom_7"),
]

def_txt = open("output.def").read()
pins_blk = re.search(r"PINS\s+\d+\s*;(.*?)END PINS", def_txt, re.S).group(1)
core_pins = {}
for blk in pins_blk.split(";"):
    nm = re.search(r"-\s+(\S+)", blk)
    pl = re.search(r"PLACED\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)", blk)
    if nm and pl:
        core_pins[nm.group(1)] = (int(pl.group(1)) // 90 + DX, int(pl.group(2)) // 90 + DY)

for pname, side, idx, direction, rlbl in PIN_MAP:
    cx, cy = core_pins[pname]
    t = SIDES[side]
    x_local = (216 if direction == "in" else 144) + idx * 350
    px, py = xform_pt(t, x_local, -21)
    if side == "top":
        yt = -24
        paint("metal1", cx-2, cy-3, cx+2, yt+2)
        paint("metal1", cx-2, yt-2, px+2, yt+2)
        paint("metal1", px-2, yt-2, px+2, py+3)
    elif side == "bottom":
        yt = -3476
        paint("metal1", cx-2, yt-2, cx+2, cy+3)
        paint("metal1", cx-2, yt-2, px+2, yt+2)
        paint("metal1", px-2, py-3, px+2, yt+2)
    elif side == "right":
        xt = 3340
        paint("metal1", cx-3, cy-2, xt+2, cy+2)
        paint("metal1", xt-2, cy-2, xt+2, py+2)
        paint("metal1", xt-2, py-2, px+3, py+2)
    elif side == "left":
        xt = -50
        paint("metal1", xt-2, cy-2, cx+3, cy+2)
        paint("metal1", xt-2, cy-2, xt+2, py+2)
        paint("metal1", px-3, py-2, xt+2, py+2)

output_pads = {(side, idx) for _, side, idx, d, _ in PIN_MAP if d == "out"}
for side, t in SIDES.items():
    for idx in range(9):
        base = idx * 350
        if (side, idx) in output_pads:
            paint("metal1",    *xform_box(t, base+64, 72, base+98, 76))
            paint("metal1",    *xform_box(t, base+64, 40, base+70, 76))
            paint("m2contact", *xform_box(t, base+64, 40, base+70, 46))
        else:
            paint("metal1",    *xform_box(t, base+64, -26, base+148, -22))
            paint("metal1",    *xform_box(t, base+64, -26, base+70,    3))
            paint("m2contact", *xform_box(t, base+64,  -3, base+70,    3))

for y in (-3220, -2450, -1050, -350):
    paint("metal5",    -14, y-4,  22, y+4)
    paint("m5contact", -14, y-4,  -6, y+4)
    paint("metal4",    -42, y-4,  -6, y+4)
    paint("m4contact", -42, y-4, -34, y+4)
    paint("metal3",    -70, y-4, -34, y+4)
    paint("m3contact", -70, y-4, -62, y+4)
    paint("metal2",   -136, y-4, -62, y+4)

for y in (-320, -3180):
    paint("metal5",    3261, y-4, 3310, y+4)
    paint("m5contact", 3302, y-4, 3310, y+4)
    paint("metal4",    3302, y-4, 3340, y+4)
    paint("m4contact", 3332, y-4, 3340, y+4)
    paint("metal3",    3332, y-4, 3468, y+4)
    paint("m3contact", 3460, y-4, 3468, y+4)

paint("metal5",    27, -54, 35, -32)
paint("m5contact", 27, -40, 35, -32)
paint("metal4",    26, -40, 34, -12)
paint("m4contact", 26, -20, 34, -12)
paint("metal3",    26, -20, 34,  72)
paint("metal3",    26,  64, 168, 72)
paint("m3contact", 160, 64, 168, 72)

paint("metal5",    3261, -3468, 3269, -3446)
paint("m5contact", 3261, -3468, 3269, -3460)
paint("metal4",    3260, -3488, 3268, -3460)
paint("m4contact", 3260, -3488, 3268, -3480)
paint("metal3",    3260, -3572, 3268, -3480)
paint("metal3",    3130, -3572, 3268, -3564)
paint("m3contact", 3130, -3572, 3138, -3564)

tcl += [
    "select top cell",
    "expand",
    "drc on", "drc check", "drc catchup",
    'set errlist [drc listall why]; set tot 0',
    'foreach {msg boxes} $errlist { foreach b $boxes { lassign $b x1 y1 x2 y2; if {$x1 < 20 || $x2 > 3272 || $y1 < -3440 || $y2 > -60} { incr tot } } }',
    'puts "TOTAL_TOP_DRC $tot"',
    "save chip_top",
    "extract all",
    "ext2sim alias on",
    "ext2sim labels on",
    "ext2sim",
    "quit -noprompt",
]
open("build_chip_top.tcl", "w").write("\n".join(tcl) + "\n")
