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
    vias = re.findall(r"\(\s*(\d+)\s+(\d+)\s*\)\s+(v[1-4]\S*)", blk)
    by_xy = defaultdict(dict)
    for x, y, v in vias: by_xy[(int(x), int(y))][v.split("_")[0]] = v
    triples = [(xy, d) for xy, d in by_xy.items() if len(d) >= 3]
    if not triples:
        new_blocks.append(blk); continue

    my_segs = defaultdict(list)
    for m in re.finditer(r"(?:ROUTED|NEW)\s+(m[1-5])\s+\(\s*(\d+)\s+(\d+)(?:\s+\d+)?\s*\)\s*\(\s*(\d+|\*)\s+(\d+|\*)(?:\s+\d+)?\s*\)", blk):
        ly, x1, y1, x2, y2 = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5)
        x2 = x1 if x2 == "*" else int(x2); y2 = y1 if y2 == "*" else int(y2)
        my_segs[ly].append((x1, y1, x2, y2))

    out_blk = blk
    for (x, y), vmap in triples:
        placed = False
        cands = []
        # Handle either v2+v3+v4 (move v4 or v2) or v1+v2+v3 (move v3 or v1)
        top_v = "v4" if "v4" in vmap else "v3"
        top_lo, top_hi = (f"m{int(top_v[1])}", f"m{int(top_v[1])+1}")
        bot_v = "v2" if "v4" in vmap else "v1"
        bot_lo, bot_hi = (f"m{int(bot_v[1])}", f"m{int(bot_v[1])+1}")
        for x1, y1, x2, y2 in my_segs[top_hi]:
            if x1 == x2 == x and min(y1,y2) <= y <= max(y1,y2):
                for d in range(630, 15001, 90):
                    if y + d <= max(y1,y2): cands.append(("top", x, y + d))
                    if y - d >= min(y1,y2): cands.append(("top", x, y - d))
            elif y1 == y2 == y and min(x1,x2) <= x <= max(x1,x2):
                for d in range(630, 15001, 90):
                    if x + d <= max(x1,x2): cands.append(("top", x + d, y))
                    if x - d >= min(x1,x2): cands.append(("top", x - d, y))
        for d in range(540, 2701, 90):
            for nx, ny in ((x, y+d), (x, y-d), (x+d, y), (x-d, y)):
                cands.append(("top_ext", nx, ny))
                cands.append(("bot_ext", nx, ny))

        for spc in (450, 360):
            if placed: break
            for kind, nx, ny in cands:
                if kind == "top":
                    if (clear_box(top_lo, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                        clear_box(top_lo, net, nx-270, ny-270, nx+270, ny+270, spc) and
                        clear_box(top_hi, net, nx-270, ny-270, nx+270, ny+270, spc)):
                        pat = rf"NEW {top_lo} \(\s*{x}\s+{y}\s*\)\s+{re.escape(vmap[top_v])}"
                        rep = f"NEW {top_lo} ( {x} {y} ) ( {nx} {ny} )\n    NEW {top_lo} ( {nx} {ny} ) {vmap[top_v]}"
                        out_blk, nsub = re.subn(pat, rep, out_blk, count=1)
                        if nsub == 1:
                            add_seg(top_lo, net, x, y, nx, ny, 180)
                            add_seg(top_lo, net, nx, ny, nx, ny, 270)
                            add_seg(top_hi, net, nx, ny, nx, ny, 270)
                            placed = True; fixed += 1; break
                elif kind == "top_ext":
                    if (clear_box(top_lo, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                        clear_box(top_hi, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                        clear_box(top_lo, net, nx-270, ny-270, nx+270, ny+270, spc) and
                        clear_box(top_hi, net, nx-270, ny-270, nx+270, ny+270, spc)):
                        pat = rf"NEW {top_lo} \(\s*{x}\s+{y}\s*\)\s+{re.escape(vmap[top_v])}"
                        rep = f"NEW {top_lo} ( {x} {y} ) ( {nx} {ny} )\n    NEW {top_hi} ( {x} {y} ) ( {nx} {ny} )\n    NEW {top_lo} ( {nx} {ny} ) {vmap[top_v]}"
                        out_blk, nsub = re.subn(pat, rep, out_blk, count=1)
                        if nsub == 1:
                            add_seg(top_lo, net, x, y, nx, ny, 180); add_seg(top_hi, net, x, y, nx, ny, 180)
                            add_seg(top_lo, net, nx, ny, nx, ny, 270); add_seg(top_hi, net, nx, ny, nx, ny, 270)
                            placed = True; fixed += 1; break
                elif kind == "bot_ext":
                    if (clear_box(bot_lo, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                        clear_box(bot_hi, net, min(x,nx)-180, min(y,ny)-180, max(x,nx)+180, max(y,ny)+180, spc) and
                        clear_box(bot_lo, net, nx-270, ny-270, nx+270, ny+270, spc) and
                        clear_box(bot_hi, net, nx-270, ny-270, nx+270, ny+270, spc)):
                        pat = rf"NEW {bot_lo} \(\s*{x}\s+{y}\s*\)\s+{re.escape(vmap[bot_v])}"
                        rep = f"NEW {bot_lo} ( {x} {y} ) ( {nx} {ny} )\n    NEW {bot_hi} ( {x} {y} ) ( {nx} {ny} )\n    NEW {bot_lo} ( {nx} {ny} ) {vmap[bot_v]}"
                        out_blk, nsub = re.subn(pat, rep, out_blk, count=1)
                        if nsub == 1:
                            add_seg(bot_lo, net, x, y, nx, ny, 180); add_seg(bot_hi, net, x, y, nx, ny, 180)
                            add_seg(bot_lo, net, nx, ny, nx, ny, 270); add_seg(bot_hi, net, nx, ny, nx, ny, 270)
                            placed = True; fixed += 1; break
        if not placed:
            failed += 1
            print(f"  FAILED {net} at ({x//90},{y//90}) {vmap}")
    new_blocks.append(out_blk)

print(f"Unstacked triple-via sites: fixed={fixed}, failed={failed}")
assert failed == 0
open("routed_fixed.def", "w").write(txt[:nets_m.start(2)] + ";".join(new_blocks) + txt[nets_m.end(2):])
