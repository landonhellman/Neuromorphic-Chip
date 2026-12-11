import re

# Centered placement of 285.84 x 291.60 um backprop_core inside 315 x 315 um ring.mag cavity
# Core DIEAREA in local lambda: (80, 162)..(3256, 3402)
# Placed at DX=-38, DY=-3546 -> global core box: (42, -3384)..(3218, -144)
DX, DY = -38, -3546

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
    f"box {DX + 80} {DY + 162} {DX + 80} {DY + 162}",
    "getcell backprop_core",
    "select clear",
]

m1_boxes = []  # (net_name, x1, y1, x2, y2) for built-in planar clearance check

def paint(layer, x1, y1, x2, y2, net=None):
    bx1, by1, bx2, by2 = min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)
    if layer == "metal1" and net is not None:
        m1_boxes.append((net, bx1, by1, bx2, by2))
    tcl.append(f"box {bx1} {by1} {bx2} {by2}")
    tcl.append(f"paint {layer}")

# 31 Active Signal Pins in strict clockwise order -> 100% planar metal1, ZERO crossings!
# Format: (core_pin, pad_side, pad_idx, direction, ext_label, route_mode, track1, track2)
PIN_MAP = [
    # --- TOP-LEFT WRAP (1 pin): IN.a -> left_8 ---
    ("IN.a",      "left",   8, "out", "left_8",   "T_to_L",   -120,  -20),

    # --- TOP DIRECT (4 pins): left->right ---
    ("IN.d[10]",  "top",    3, "in",  "top_0",    "T_direct",  -30,    0),
    ("OUT.a",     "top",    4, "in",  "top_1",    "T_direct",  -44,    0),
    ("OP.a",      "top",    5, "out", "top_2",    "T_direct",  -58,    0),
    ("OP.r",      "top",    6, "in",  "top_3",    "T_direct",  -72,    0),

    # --- RIGHT-TO-TOP WRAP (2 pins): OP.d[1] inner (xt=3240,yt=-96)->top_4; OUT.r outer (xt=3254,yt=-82)->top_5 ---
    ("OP.d[1]",   "top",    7, "in",  "top_4",    "R_to_T",   3240,  -96),
    ("OUT.r",     "top",    8, "out", "top_5",    "R_to_T",   3254,  -82),

    # --- RIGHT DIRECT (9 pins): top->bottom (OP.d[0] & OUT.d[10] shift UP; OUT.d[9..3] shift DOWN) ---
    ("OP.d[0]",   "right",  0, "in",  "right_0",  "R_direct", 3268,    0),
    ("OUT.d[10]", "right",  1, "out", "right_1",  "R_direct", 3282,    0),
    ("OUT.d[9]",  "right",  2, "out", "right_2",  "R_direct", 3364,    0),
    ("OUT.d[8]",  "right",  3, "out", "right_3",  "R_direct", 3350,    0),
    ("OUT.d[7]",  "right",  4, "out", "right_4",  "R_direct", 3336,    0),
    ("OUT.d[6]",  "right",  5, "out", "right_5",  "R_direct", 3322,    0),
    ("OUT.d[5]",  "right",  6, "out", "right_6",  "R_direct", 3308,    0),
    ("OUT.d[4]",  "right",  7, "out", "right_7",  "R_direct", 3294,    0),
    ("OUT.d[3]",  "right",  8, "out", "right_8",  "R_direct", 3280,    0),

    # --- RIGHT-TO-BOTTOM WRAP (3 pins): pitch 8 lam (gap 4 lam >= 3) ---
    ("OUT.d[2]",  "bottom", 0, "out", "bottom_0", "R_to_B",   3266, -3494),
    ("OUT.d[1]",  "bottom", 1, "out", "bottom_1", "R_to_B",   3252, -3486),
    ("OUT.d[0]",  "bottom", 2, "out", "bottom_2", "R_to_B",   3238, -3478),

    # --- BOTTOM DIRECT (6 pins): right->left, pitch 8 lam (gap 4 lam >= 3) ---
    ("Reset",     "bottom", 3, "in",  "bottom_3", "B_direct", -3470,   0),
    ("IN.d[6]",   "bottom", 4, "in",  "bottom_4", "B_direct", -3462,   0),
    ("IN.d[5]",   "bottom", 5, "in",  "bottom_5", "B_direct", -3454,   0),
    ("IN.d[4]",   "bottom", 6, "in",  "bottom_6", "B_direct", -3446,   0),
    ("IN.d[8]",   "bottom", 7, "in",  "bottom_7", "B_direct", -3438,   0),
    ("IN.d[3]",   "bottom", 8, "in",  "bottom_8", "B_direct", -3430,   0),

    # --- BOTTOM-TO-LEFT WRAP (4 pins): pitch 8 lam (gap 4 lam >= 3, clear of core bottom -3384!) ---
    ("IN.d[2]",   "left",   0, "in",  "left_0",   "B_to_L",  -3422,  -66),
    ("IN.d[0]",   "left",   1, "in",  "left_1",   "B_to_L",  -3414,  -52),
    ("IN.d[7]",   "left",   3, "in",  "left_3",   "B_to_L",  -3406,  -38),
    ("IN.d[1]",   "left",   4, "in",  "left_4",   "B_to_L",  -3398,  -24),

    # --- LEFT DIRECT (2 pins): IN.d[9] -> left_5, IN.r -> left_6 (left_7 unused spare) ---
    ("IN.d[9]",   "left",   5, "in",  "left_5",   "L_direct",   16,    0),
    ("IN.r",      "left",   6, "in",  "left_6",   "L_direct",   28,    0),
]

def_txt = open("output.def").read()
pins_blk = re.search(r"PINS\s+\d+\s*;(.*?)END PINS", def_txt, re.S).group(1)
core_pins = {}
for blk in pins_blk.split(";"):
    nm = re.search(r"-\s+(\S+)", blk)
    pl = re.search(r"PLACED\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)", blk)
    if nm and pl:
        core_pins[nm.group(1)] = (int(pl.group(1)) // 90 + DX, int(pl.group(2)) // 90 + DY)

for pname, side, idx, direction, rlbl, mode, t1, t2 in PIN_MAP:
    cx, cy = core_pins[pname]
    t = SIDES[side]
    x_local = (216 if direction == "in" else 144) + idx * 350
    px, py = xform_pt(t, x_local, -21)

    if mode == "T_direct":
        yt = t1
        paint("metal1", cx-2, cy-3, cx+2, yt+2, pname)
        paint("metal1", cx-2, yt-2, px+2, yt+2, pname)
        paint("metal1", px-2, yt-2, px+2, py+3, pname)
    elif mode == "B_direct":
        yt = t1
        paint("metal1", cx-2, yt-2, cx+2, cy+3, pname)
        paint("metal1", cx-2, yt-2, px+2, yt+2, pname)
        paint("metal1", px-2, py-3, px+2, yt+2, pname)
    elif mode == "R_direct":
        xt = t1
        paint("metal1", cx-3, cy-2, xt+2, cy+2, pname)
        paint("metal1", xt-2, cy-2, xt+2, py+2, pname)
        paint("metal1", xt-2, py-2, px+3, py+2, pname)
    elif mode == "L_direct":
        xt = t1
        paint("metal1", xt-2, cy-2, cx+3, cy+2, pname)
        paint("metal1", xt-2, cy-2, xt+2, py+2, pname)
        paint("metal1", px-3, py-2, xt+2, py+2, pname)
    elif mode == "T_to_L":
        yt, xt = t1, t2
        paint("metal1", cx-2, cy-3, cx+2, yt+2, pname)
        paint("metal1", xt-2, yt-2, cx+2, yt+2, pname)
        paint("metal1", xt-2, py-2, xt+2, yt+2, pname)
        paint("metal1", px-3, py-2, xt+2, py+2, pname)
    elif mode == "R_to_T":
        xt, yt = t1, t2
        paint("metal1", cx-3, cy-2, xt+2, cy+2, pname)
        paint("metal1", xt-2, cy-2, xt+2, yt+2, pname)
        paint("metal1", px-2, yt-2, xt+2, yt+2, pname)
        paint("metal1", px-2, yt-2, px+2, py+3, pname)
    elif mode == "R_to_B":
        xt, yt = t1, t2
        paint("metal1", cx-3, cy-2, xt+2, cy+2, pname)
        paint("metal1", xt-2, yt-2, xt+2, cy+2, pname)
        paint("metal1", px-2, yt-2, xt+2, yt+2, pname)
        paint("metal1", px-2, py-3, px+2, yt+2, pname)
    elif mode == "B_to_L":
        yt, xt = t1, t2
        paint("metal1", cx-2, yt-2, cx+2, cy+3, pname)
        paint("metal1", xt-2, yt-2, cx+2, yt+2, pname)
        paint("metal1", xt-2, yt-2, xt+2, py+2, pname)
        paint("metal1", px-3, py-2, xt+2, py+2, pname)

# Tie oe on all 36 pad slots: Vdd for 13 active outputs, GND (+ out=GND) for 18 inputs & 5 unused pads
output_pads = {(side, idx) for _, side, idx, d, _, _, _, _ in PIN_MAP if d == "out"}
for side, t in SIDES.items():
    for idx in range(9):
        base = idx * 350
        if (side, idx) in output_pads:
            paint("metal1",    *xform_box(t, base+64, 72, base+98, 76), "Vdd")
            paint("metal1",    *xform_box(t, base+64, 40, base+70, 76), "Vdd")
            paint("m2contact", *xform_box(t, base+64, 40, base+70, 46))
        else:
            paint("metal1",    *xform_box(t, base+64, -26, base+148, -22), "GND")
            paint("metal1",    *xform_box(t, base+64, -26, base+70,    3), "GND")
            paint("m2contact", *xform_box(t, base+64,  -3, base+70,    3))

# Built-in exact 2D metal1 clearance audit across all 31 signals + pad ties (must be >= 3 lambda!)
conflicts = []
for i in range(len(m1_boxes)):
    n1, ax1, ay1, ax2, ay2 = m1_boxes[i]
    for j in range(i + 1, len(m1_boxes)):
        n2, bx1, by1, bx2, by2 = m1_boxes[j]
        if n1 == n2:
            continue
        if not (ax2 + 3 <= bx1 or bx2 + 3 <= ax1 or ay2 + 3 <= by1 or by2 + 3 <= ay1):
            conflicts.append((n1, n2, (ax1, ay1, ax2, ay2), (bx1, by1, bx2, by2)))
print(f"Pre-flight m1 planar clearance check: {len(conflicts)} conflicts")
for c in conflicts[:10]:
    print("  CONFLICT:", c)
assert len(conflicts) == 0, "Metal1 conflict detected!"

# Power & Ground Straps aligned to exact core m5 trunks:
#   Left  GND m5 trunk: x = 46..54    (Vdd trunk at 58..66)
#   Right Vdd m5 trunk: x = 3196..3204 (GND trunk at 3184..3192)
for y in (-3220, -2450, -1050, -350):
    paint("metal5",    -14, y-4,  54, y+4)
    paint("m5contact", -14, y-4,  -6, y+4)
    paint("metal4",    -42, y-4,  -6, y+4)
    paint("m4contact", -42, y-4, -34, y+4)
    paint("metal3",    -70, y-4, -34, y+4)
    paint("m3contact", -70, y-4, -62, y+4)
    paint("metal2",   -136, y-4, -62, y+4)

for y in (-320, -3180):
    paint("metal5",    3196, y-4, 3310, y+4)
    paint("m5contact", 3302, y-4, 3310, y+4)
    paint("metal4",    3302, y-4, 3340, y+4)
    paint("m4contact", 3332, y-4, 3340, y+4)
    paint("metal3",    3332, y-4, 3468, y+4)
    paint("m3contact", 3460, y-4, 3468, y+4)

# Top-Left Vdd corner strap (starts at y=-138 inside core Vdd trunk x=58..66)
paint("metal5",     58, -138,  66, -32)
paint("m5contact",  58,  -40,  66, -32)
paint("metal4",     58,  -40,  66, -12)
paint("m4contact",  58,  -20,  66, -12)
paint("metal3",     58,  -20,  66,  72)
paint("metal3",     58,   64, 168,  72)
paint("m3contact", 160,   64, 168,  72)

# Bottom-Right Vdd corner strap
paint("metal5",    3196, -3468, 3204, -3384)
paint("m5contact", 3196, -3468, 3204, -3460)
paint("metal4",    3196, -3488, 3204, -3460)
paint("m4contact", 3196, -3488, 3204, -3480)
paint("metal3",    3196, -3572, 3204, -3480)
paint("metal3",    3130, -3572, 3204, -3564)
paint("m3contact", 3130, -3572, 3138, -3564)

tcl += [
    "select top cell",
    "expand",
    "drc on", "drc check", "drc catchup",
    'set errlist [drc listall why]; set top_errs 0',
    'foreach {msg boxes} $errlist { foreach b $boxes { lassign $b x1 y1 x2 y2; if {$x1 < 42 || $x2 > 3218 || $y1 < -3384 || $y2 > -144} { incr top_errs; puts "TOP_ERR: $msg at $b" } } }',
    'puts "TOTAL_TOP_DRC $top_errs"',
    "save chip_top",
    "extract all",
    "ext2sim alias on",
    "ext2sim labels on",
    "ext2sim",
    "quit -noprompt",
]
open("build_chip_top.tcl", "w").write("\n".join(tcl) + "\n")
print("Wrote build_chip_top.tcl cleanly!")
