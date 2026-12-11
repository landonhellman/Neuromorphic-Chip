ECE 4260 Final Project - newversion (11-Bit Q2.9 Flat Parallel Chip)

This folder (newversion/) is completely self-contained and independent of prs/ and prs/v2/.
It implements a flat parallel 11-bit signed Q2.9 (+256 round-half-up) asynchronous MAC + ReLU
learning engine with zero nibble serialization, zero rotating shift rings, zero TMP register,
and zero recv_step state machine.

Key Verified Metrics:
  ACT source size    : 587 lines across 6 .act files (195 lines of chip logic:
                       backprop_core.act 33 + datapath.act 67 + control.act 95)
  actsim (gate-level): 22/22 checks PASS (p_new = 394/512) in 1,131,510 time units (28.3x faster than prs/v2)
  Core layout        : 285.84 x 291.60 um (3,176 x 3,240 lambda), 1,024 logic cells + 56 welltaps
  Core transistors   : 5,140 exact (2,570 nFET + 2,570 pFET), 1,065/1,065 nets OK (0 opens, 0 shorts)
  Full-chip layout   : 5,788 exact transistors (5,140 core + 648 across 36 pads), 31/31 active pads verified
  DRC status         : 0 TritonRoute violations (routed.drc), 0 top-level pad/power-strap Magic DRC errors
                       (Magic internal core detailed-route count is 2,390 tiles, 91% standard Lab-5
                       g180.tech27 m3contact-over-subcell-m2contact overlaps, matching Lab 5 accum)
  Full-chip IRSIM    : 606/606 pad-to-pad assertions PASS (0 failures, 0 X, 24 ops + Reset recovery)
  Real 180nm latency : PRELOAD ~8 ns, EMIT ~1 ns, MAC typical ~325 ns (worst ~380 ns) -> 23.1x faster than prs/v2

Contents:
  *.act, test_prs.scr   11-bit Q2.9 flat parallel ACT files and 22-test gate-level script
  mag/                  8 verified Lab-5 standard cells (.mag + .rect)
  io_ring/              Reference pad ring (ring.mag, pad.mag, g180.tech27, g180.prm, layout.conf)
  layout/               Complete placed, routed, pad-integrated, and IRSIM-verified chip:
    chip_top.mag          Full chip (backprop_core inside 33-pad ring, 0 top-level DRC errors)
    backprop_core.mag     Routed core (1,024 logic cells, 285.84 x 291.60 um)
    final_layout/         Aligned Magic subcells (8 Lab-5 cells + unified circuitwell/ppnp + welltap)
    output.lef, output.def, power.def, output.guide, routed.def, routed.drc (0 violations)
    routed_fixed.def      routed.def with 41 triple/quad-via sites unstacked for Magic g180 (v1 untouched)
    chip_top.sim/.al      Extracted 5,788-transistor full-chip netlist
    test_chip_pads.irsim  24-op pad-to-pad IRSIM verification (606/606 assertions pass)
    route.scr, tr.param, unstack_vias.py, build_chip_top.py, build_chip_top.tcl

Quick Commands (inside Docker container ece4260-lab2):
  1. Run gate-level PRS simulation (22/22 checks):
       cd /share/finalproject/Neuromorphic-Chip/newversion
       export ACT_HOME=/usr/local/cad; export PATH="$ACT_HOME/bin:$PATH"
       actsim -Tg180 test_prs.act test_prs < test_prs.scr

  2. View full chip in Magic:
       cd /share/finalproject/Neuromorphic-Chip/newversion/layout
       DISPLAY=:2 magic -T ../io_ring/g180.tech27 chip_top.mag &
     In the Magic console:
       path search +final_layout
       load chip_top
       select top cell
       expand
       view

  3. Run full-chip 5,788-transistor pad-to-pad IRSIM verification (606/606 asserts):
       cd /share/finalproject/Neuromorphic-Chip/newversion/layout
       printf "exit\n" | DISPLAY=:2 /usr/lib/x86_64-linux-gnu/irsim/tcl/irsimexec -- ../io_ring/g180.prm chip_top.sim -@ test_chip_pads.irsim

Pinout (31 Active Signal Pads + 4 Corner Power Pads; 5 Unused/Spare Slots Tied to GND):
  Pad       Signal     Dir   Pad        Signal      Dir   Pad        Signal     Dir
  --------  ---------  ----  ---------  ----------  ----  ---------  ---------  ----
  top_0     IN.d[10]   in    right_4    OUT.d[7]    out   bottom_6   IN.d[4]    in
  top_1     OUT.a      in    right_5    OUT.d[6]    out   bottom_7   IN.d[8]    in
  top_2     OP.a       out   right_6    OUT.d[5]    out   bottom_8   IN.d[3]    in
  top_3     OP.r       in    right_7    OUT.d[4]    out   left_0     IN.d[2]    in
  top_4     OP.d[1]    in    right_8    OUT.d[3]    out   left_1     IN.d[0]    in
  top_5     OUT.r      out   bottom_0   OUT.d[2]    out   left_3     IN.d[7]    in
  right_0   OP.d[0]    in    bottom_1   OUT.d[1]    out   left_4     IN.d[1]    in
  right_1   OUT.d[10]  out   bottom_2   OUT.d[0]    out   left_5     IN.d[9]    in
  right_2   OUT.d[9]   out   bottom_3   Reset       in    left_6     IN.r       in
  right_3   OUT.d[8]   out   bottom_4   IN.d[6]     in    left_8     IN.a       out
                             bottom_5   IN.d[5]     in    (left_7 unused spare; left_2 space)
