# Unstack 3- and 4-layer via stacks in TritonRoute's routed.def so Magic's g180.tech27
# (which supports 2-layer stacked vias m123/m234/m345, not 3+ stacks) keeps every net intact.
# IMPORTANT: Never moves v1 (m1 contains standard-cell power rails not listed in SPECIALNETS);
# for 4-stacks (v1+v2+v3+v4), moves v4 and v2 (leaving non-adjacent v1+v3 at the original site!).
import re
from collections import defaultdict

txt = open("routed.def").read()
nets_m = re.search(r"(NETS\s+\d+\s*;)(.*?)(END NETS)", txt, re.S)
sn_m   = re.search(r"SPECIALNETS\s+\d+\s*;(.*?)END SPECIALNETS", txt, re.S)

segs = defaultdict(list)
def add_seg(layer, net, x1, y1, x2, y2, hw):
    segs[layer].append((net, min(x1,x2)-hw, min(y1,y2)-hw, max(x1,x2)+hw, max(y1,y2)+hw))

for nb in sn_m.group(1).split(";"):
    nm = re.search(r"-\s+(\S+)", nb)
    if not nm: continue
    net = nm.group(1)
    for m in re.finditer(r"(?:ROUTED|NEW)\s+(m[1-5])\s+(\d+)\s+(?:\+\s*SHAPE\s+\S+\s+)?\(\s*(\d+)\s+(\d+)(?:\s+\d+)?\s*\)\s*\(\s*(\d+|\*)\s+(\d+|\*)(?:\s+\d+)?\s*\)", nb):
        ly, w, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), m.group(6)
        x2 = x1 if x2 == "*" else int(x2); y2 = y1 if y2 == "*" else int(y2)
        add_seg(ly, net, x1, y1, x2, y2, max(w // 2, 180))

net_blocks = nets_m.group(2).split(";")
for blk in net_blocks:
    nm = re.search(r"-\s+(\S+)", blk)
    if not nm: continue
    net = nm.group(1)
    for m in re.finditer(r"(?:ROUTED|NEW)\s+(m[1-5])\s+\(\s*(\d+)\s+(\d+)(?:\s+\d+)?\s*\)\s*\(\s*(\d+|\*)\s+(\d+|\*)(?:\s+\d+)?\s*\)", blk):
        ly, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
        x2 = x1 if x2 == "*" else int(x2); y2 = y1 if y2 == "*" else int(y2)
        add_seg(ly, net, x1, y1, x2, y2, 180)
    for m in re.finditer(r"\(\s*(\d+)\s+(\d+)\s*\)\s+(v[1-4]\S*)", blk):
        x, y, v = int(m.group(1)), int(m.group(2)), m.group(3)
        lv = int(v[1])
        for ly in (f"m{lv}", f"m{lv+1}"):
            add_seg(ly, net, x, y, x, y, 270)

def clear_box(layer, net, bx1, by1, bx2, by2, spc=360):
    for onet, x1, y1, x2, y2 in segs[layer]:
        if onet == net: continue
        if not (bx2 + spc <= x1 or bx1 - spc >= x2 or by2 + spc <= y1 or by1 - spc >= y2):
            return False
    return True

new_blocks = []
fixed = failed = 0
for blk in net_blocks:
    nm = re.search(r"-\s+(\S+)", blk)
    if not nm:
        new_blocks.append(blk); continue
    net = nm.group(1)
    vias = [(int(x), int(y), v) for x, y, v in re.findall(r"\(\s*(\d+)\s+(\d+)\s*\)\s+(v[1-4]\S*)", blk)]
    clusters, used = [], [False] * len(vias)
    for i in range(len(vias)):
        if used[i]: continue
        cl = [vias[i]]; used[i] = True
        changed = True
        while changed:
            changed = False
            for j in range(len(vias)):
                if used[j]: continue
                if any(abs(vias[j][0]-cx) <= 450 and abs(vias[j][1]-cy) <= 450 for cx, cy, _ in cl):
                    cl.append(vias[j]); used[j] = True; changed = True
        by_lvl = {v.split("_")[0]: (x, y, v) for x, y, v in cl}
        if len(by_lvl) >= 3:
            clusters.append(by_lvl)
    if not clusters:
        new_blocks.append(blk); continue

    my_segs = defaultdict(list)
    for m in re.finditer(r"(?:ROUTED|NEW)\s+(m[1-5])\s+\(\s*(\d+)\s+(\d+)(?:\s+\d+)?\s*\)\s*\(\s*(\d+|\*)\s+(\d+|\*)(?:\s+\d+)?\s*\)", blk):
        ly, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
        x2 = x1 if x2 == "*" else int(x2); y2 = y1 if y2 == "*" else int(y2)
        my_segs[ly].append((x1, y1, x2, y2))

    out_blk = blk
    for vmap in clusters:
        lvls = sorted(vmap.keys())
        # Never move v1! 3-stack: move highest (v4 or v3). 4-stack (v1+v2+v3+v4): move v4 AND v2!
        to_move = [lvls[-1]] if len(lvls) == 3 else ["v4", "v2"]
        moved_coords = []
        for mv in to_move:
            x, y, vname = vmap[mv]
            lv = int(mv[1])
            lo_m, hi_m = f"m{lv}", f"m{lv+1}"
            placed = False
            cands = []
            for x1, y1, x2, y2 in my_segs[hi_m]:
                if x1 == x2 == x and min(y1,y2) <= y <= max(y1,y2):
                    for d in range(630, 15001, 90):
                        if y + d <= max(y1,y2): cands.append(("slide", x, y + d))
                        if y - d >= min(y1,y2): cands.append(("slide", x, y - d))
                elif y1 == y2 == y and min(x1,x2) <= x <= max(x1,x2):
                    for d in range(630, 15001, 90):
                        if x + d <= max(x1,x2): cands.append(("slide", x + d, y))
                        if x - d >= min(x1,x2): cands.append(("slide", x - d, y))
            for d in range(630, 4501, 90):
                for nx, ny in ((x, y+d), (x, y-d), (x+d, y), (x-d, y)):
                    cands.append(("ext", nx, ny))

            for spc in (450, 360):
                if placed: break
                for kind, nx, ny in cands:
                    # Also keep clear of any other via in this net that we moved or left behind
                    if any(abs(nx - ox) < 540 and abs(ny - oy) < 540 for ox, oy in moved_coords):
                        continue
                    if kind == "slide":
                        if (clear_box(lo_m, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                            clear_box(lo_m, net, nx-270, ny-270, nx+270, ny+270, spc) and
                            clear_box(hi_m, net, nx-270, ny-270, nx+270, ny+270, spc)):
                            pat = rf"(?:NEW|ROUTED) {lo_m} \(\s*{x}\s+{y}\s*\)\s+{re.escape(vname)}"
                            rep = f"NEW {lo_m} ( {x} {y} ) ( {nx} {ny} )\n    NEW {lo_m} ( {nx} {ny} ) {vname}"
                            out_blk, nsub = re.subn(pat, rep, out_blk, count=1)
                            if nsub == 1:
                                add_seg(lo_m, net, x, y, nx, ny, 180)
                                add_seg(lo_m, net, nx, ny, nx, ny, 270)
                                add_seg(hi_m, net, nx, ny, nx, ny, 270)
                                moved_coords.append((nx, ny))
                                placed = True; fixed += 1; break
                    else:
                        if (clear_box(lo_m, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                            clear_box(hi_m, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                            clear_box(lo_m, net, nx-270, ny-270, nx+270, ny+270, spc) and
                            clear_box(hi_m, net, nx-270, ny-270, nx+270, ny+270, spc)):
                            pat = rf"(?:NEW|ROUTED) {lo_m} \(\s*{x}\s+{y}\s*\)\s+{re.escape(vname)}"
                            rep = f"NEW {lo_m} ( {x} {y} ) ( {nx} {ny} )\n    NEW {hi_m} ( {x} {y} ) ( {nx} {ny} )\n    NEW {lo_m} ( {nx} {ny} ) {vname}"
                            out_blk, nsub = re.subn(pat, rep, out_blk, count=1)
                            if nsub == 1:
                                add_seg(lo_m, net, x, y, nx, ny, 180); add_seg(hi_m, net, x, y, nx, ny, 180)
                                add_seg(lo_m, net, nx, ny, nx, ny, 270); add_seg(hi_m, net, nx, ny, nx, ny, 270)
                                moved_coords.append((nx, ny))
                                placed = True; fixed += 1; break
            if not placed:
                failed += 1
                print(f"  FAILED {net} moving {mv} at ({x//90},{y//90}) {vmap}")
    new_blocks.append(out_blk)

print(f"Unstacked 3+/4-via sites (v1 untouched!): fixed={fixed}, failed={failed}")
assert failed == 0
open("routed_fixed.def", "w").write(txt[:nets_m.start(2)] + ";".join(new_blocks) + txt[nets_m.end(2):])
