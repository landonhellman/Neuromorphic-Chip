ECE 4260 Final Project — v2 (Complete Verified Chip: backprop_core + Pad Ring)

This folder (v2/) is completely self-contained and independent of v1 (prs/).
Compared to v1 (the ACT-only baseline in prs/), v2 updates pulse_stage in
primitives.act to a closed-loop self-timed pulse generator (fixing real 180nm
RC pulse-punting caught in extracted IRSIM) and adds the full placed, routed,
pad-integrated, and transistor-verified physical chip under layout/.

Contents:
  *.act, test_prs.scr   Final 17-pin Q4.12 (+2048 rounding, self-timed pulse) ACT files
  mag/                  8 verified Lab-5 standard cells (.mag + .rect)
  io_ring/              Reference pad ring (ring.mag, pad.mag, g180.tech27, g180.prm, layout.conf)
  layout/               Complete placed, routed, and pad-integrated physical chip:
    chip_top.mag          Full chip (backprop_core inside 33-pad ring, 0 top-level DRC errors)
    backprop_core.mag     Routed core (1,155 cells, 294.48 x 306.18 um, 1,169/1,169 nets OK)
    final_layout/         Aligned Magic subcells (8 Lab-5 cells + circuitwell/ppnp + welltap)
    output.lef, output.def, power.def, output.guide, routed.def, routed.drc (0 violations)
    routed_fixed.def      routed.def with all 27 triple-via sites unstacked for Magic g180
    chip_top.sim/.al      Extracted 6,164-transistor full-chip netlist
    test_chip_pads.irsim  6-test pad-to-pad IRSIM verification (0 assertion failures)
    route.scr, tr.param, unstack_vias.py, build_chip_top.py, build_chip_top.tcl

Quick Commands (inside container):
  1. Run gate-level PRS simulation (22/22 checks):
       cd /share/finalproject/Neuromorphic-Chip/prs/v2
       actsim -Tg180 test_prs.act test_prs < test_prs.scr

  2. View full chip in Magic:
       cd /share/finalproject/Neuromorphic-Chip/prs/v2/layout
       DISPLAY=:2 magic -T ../io_ring/g180.tech27 chip_top.mag &
     Then in the Magic console:
       path search +final_layout
       load chip_top
       select top cell
       expand
       view

  3. Run full-chip 6,164-transistor pad-to-pad IRSIM verification:
       cd /share/finalproject/Neuromorphic-Chip/prs/v2/layout
       printf "exit\n" | DISPLAY=:2 /usr/lib/x86_64-linux-gnu/irsim/tcl/irsimexec -- ../io_ring/g180.prm chip_top.sim -@ test_chip_pads.irsim

Pinout (17 Active Signal Pads + 4 Corner Power Pads; 19 Unused Pads Tied to GND):
  Pad       Signal     Dir   Pad        Signal      Dir
  --------  ---------  ----  ---------  ----------  ----
  left_3    Reset      in    bottom_0   IN.a        out
  top_0     OP.r       in    bottom_1   IN.r        in
  right_0   OUT.r      out   bottom_2   OP.d[0]     in
  right_1   IN.d[2]    in    bottom_4   OUT.d[3]    out
  right_2   IN.d[0]    in    bottom_5   OUT.d[1]    out
  right_3   OP.d[1]    in    bottom_6   OUT.d[0]    out
  right_4   OUT.a      in    bottom_7   OUT.d[2]    out
  right_5   IN.d[1]    in
  right_6   IN.d[3]    in
  right_7   OP.a       out
