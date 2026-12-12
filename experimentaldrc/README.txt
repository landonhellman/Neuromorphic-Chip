ECE 4260 Final Project - experimentaldrc (11-Bit Q2.9 Flat Parallel Chip)

Self-contained directory (independent of prs/ and prs/v2/).
Runs 100% with course CAD tools (actsim, interact, TritonRoute, Magic, IRSIM)
and pure Magic .tcl scripts, with ZERO Python helper scripts.

Architecture:
  Asynchronous 11-bit signed Q2.9 (+256 round-half-up) MAC + ReLU co-processor.
  The host stores weights and sequences the ~395 ops per training sample; the
  chip executes PRELOAD, MAC (11-bit shift-add into 22-bit Q4.18 ACC), EMIT,
  and EMIT_RELU with 4-phase bundled-data handshakes.
  Operating bounds: inputs in [-2, +2), chained accumulator |B + sum(W*u)| < 8.
  Host protocol: hold OP.d stable from >=10 ns before OP.r up until OP.a down;
  hold IN.d stable until IN.a up; sample OUT.d after OUT.r up.

Verified Results:
  ACT source size    : 587 lines total across 6 .act files (423 lines of chip
                       ACT: backprop_core.act 33 + datapath.act 67 +
                       control.act 95 + primitives.act 228; plus cells.act 37
                       and test_prs.act 127)
  actsim (gate-level): 22/22 checks PASS (p_new = 394/512) in 1,131,510 time units
  Core layout        : 286.56 x 291.60 um (3,184 x 3,240 lambda), 1,024 logic
                       cells (with improved 0-DRC INVX1, MAJ3X1, FAX1 pin tabs)
                       + 56 welltaps (with real nsc/psc substrate ties)
  Core extraction    : 5,140 exact FETs (2,570 nFET + 2,570 pFET),
                       1,065/1,065 nets OK (0 opens, 0 shorts, 0 power shorts)
  Full-chip layout   : 5,788 exact FETs (5,140 core + 648 across 36 pads),
                       exact 0-lambda pin alignment (transform 1 0 -40 0 1 -3546),
                       31/31 active pads + 5/5 unused pads verified, Vdd != GND
  DRC status         : LITERAL 0 MAGIC DRC ACROSS THE ENTIRE CHIP (unfiltered!)
    - All 8 standard cells + welltap_svt + ring.mag + pad.mag : 0 Magic DRC
    - Lab-5 power.def Magic DRC                               : 0 errors
    - Lab-5 TritonRoute (routed.drc)                          : 0 violations (0 bytes)
    - Unfiltered backprop_core.mag Magic DRC (full-box)       : 0 errors
    - Unfiltered chip_top.mag Magic DRC (expanded, full-box)  : 0 errors (green DRC=0 badge)
  Full-chip IRSIM    : 606/606 pad-to-pad assertions PASS (0 failures, 0 X)
  180nm latency      : PRELOAD ~8 ns, EMIT ~1 ns, MAC ~325 ns typical / ~380 ns worst

Files:
  *.act, test_prs.scr   11-bit Q2.9 ACT source and 22-test gate-level script
  mag/                  8 verified Lab-5 standard cells (.mag + .rect)
  io_ring/              Pad ring (ring.mag, pad.mag, g180.tech27, g180.prm, layout.conf)
  layout/
    route.scr             Lab-5 ACT placement, power-route, and global-route script
    tr.param              Lab-5 TritonRoute detailed-routing config
    build_core.tcl        Pure Magic script: flattens 0-DRC power.def base and paints DRC-0 signal routes -> backprop_core.mag
    build_chip_top.tcl    Pure Magic script: integrates core in ring.mag -> literal DRC=0 chip_top.mag + chip_top.sim
    test_chip_pads.irsim  24-op pad-to-pad IRSIM verification (606 assertions)
    backprop_core.mag/.sim, chip_top.mag/.sim, pad.mag, final_layout/
    output.lef, output.def, output.guide, power.def, routed.def, routed.drc

Exact End-to-End Commands (inside Docker container ece4260-lab2):
  1. Gate-level ACT simulation (22/22 PASS):
       cd /share/finalproject/Neuromorphic-Chip/experimentaldrc
       export ACT_HOME=/usr/local/cad; export PATH="$ACT_HOME/bin:$PATH"
       actsim -Tg180 test_prs.act test_prs < test_prs.scr

  2. Lab-5 placement, power routing (0 DRC), and global routing:
       cd /share/finalproject/Neuromorphic-Chip/experimentaldrc
       mkdir -p layout/init_rect layout/final_rect
       /share/lab5-finish/coordinator/runtime/interact-src/interact-generic -Tg180 < layout/route.scr

  3. Lab-5 detailed routing (0 TritonRoute violations):
       cd /share/finalproject/Neuromorphic-Chip/experimentaldrc/layout
       TritonRoute tr.param

  4. Build core + full chip in pure Magic (0 Python):
       cd /share/finalproject/Neuromorphic-Chip/experimentaldrc/layout
       magic -dnull -noconsole -T ../io_ring/g180.tech27 < build_core.tcl
       cp ../io_ring/ring.mag chip_top.mag
       magic -dnull -noconsole -T ../io_ring/g180.tech27 < build_chip_top.tcl

  5. View full chip in Magic:
       cd /share/finalproject/Neuromorphic-Chip/experimentaldrc/layout
       DISPLAY=:2 magic -T ../io_ring/g180.tech27 chip_top.mag &
     In Magic console:
       path search +final_layout; load chip_top; select top cell; expand; view

  6. Full-chip pad-to-pad IRSIM verification (606/606 PASS):
       cd /share/finalproject/Neuromorphic-Chip/experimentaldrc/layout
       printf "exit\n" | DISPLAY=:2 /usr/lib/x86_64-linux-gnu/irsim/tcl/irsimexec -- ../io_ring/g180.prm chip_top.sim -@ test_chip_pads.irsim

Pinout (31 Active Signal Pads + 4 Corner Power Pads; 5 Unused Slots Tied to GND):
  Label     Slot      Signal     Dir   Label     Slot       Signal      Dir
  --------  --------  ---------  ----  --------  ---------  ----------  ----
  top_0     top[3]    IN.d[8]    in    bottom_0  bottom[0]  OUT.d[1]    out
  top_1     top[4]    IN.d[7]    in    bottom_1  bottom[1]  OUT.d[0]    out
  top_2     top[5]    OP.r       in    bottom_2  bottom[2]  IN.d[6]     in
  top_3     top[6]    OUT.r      out   bottom_3  bottom[3]  IN.d[5]     in
  top_4     top[7]    OUT.d[10]  out   bottom_4  bottom[4]  IN.d[4]     in
  top_5     top[8]    OP.d[0]    in    bottom_5  bottom[5]  IN.d[3]     in
  right_0   right[0]  OP.d[1]    in    bottom_6  bottom[6]  IN.d[2]     in
  right_1   right[1]  OUT.d[8]   out   bottom_7  bottom[7]  IN.d[1]     in
  right_2   right[2]  OUT.d[9]   out   bottom_8  bottom[8]  Reset       in
  right_3   right[3]  OUT.d[7]   out   left_0    left[0]    IN.d[0]     in
  right_4   right[4]  OUT.d[6]   out   left_1    left[1]    IN.d[10]    in
  right_5   right[5]  OUT.d[5]   out   left_3    left[3]    IN.a        out
  right_6   right[6]  OUT.d[4]   out   left_4    left[4]    IN.r        in
  right_7   right[7]  OUT.d[2]   out   left_5    left[5]    OUT.a       in
  right_8   right[8]  OUT.d[3]   out   left_6    left[6]    OP.a        out
                                       left_8    left[8]    IN.d[9]     in
  Unused slots (oe=GND, out=GND): top[0..2], left[2], left[7]
