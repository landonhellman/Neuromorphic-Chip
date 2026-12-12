# Pure Magic Tcl script: integrates 0-DRC backprop_core in ring.mag -> literal DRC=0 chip_top.mag
# Run from layout/:
#   cp ../io_ring/ring.mag chip_top.mag
#   magic -dnull -noconsole -T ../io_ring/g180.tech27 < build_chip_top.tcl
drc off
path search +final_layout
load chip_top
# Core cell bbox origin is (84,161); placing at (44,-3385) gives exact transform DX=-40, DY=-3546 (0 lambda pin offset)
box 44 -3385 44 -3385
getcell backprop_core
select clear
# IN.a
box 390 -147 394 -126; paint metal1
box 22 -130 394 -126; paint metal1
box 22 -1939 26 -126; paint metal1
box -109 -1939 26 -1935; paint metal1
# IN.r
box 742 -147 746 -116; paint metal1
box 10 -120 746 -116; paint metal1
box 10 -1517 14 -116; paint metal1
box -109 -1517 14 -1513; paint metal1
# OUT.a
box 1102 -147 1106 -106; paint metal1
box -2 -110 1106 -106; paint metal1
box -2 -1167 2 -106; paint metal1
box -109 -1167 2 -1163; paint metal1
# OP.a
box 1454 -147 1458 -96; paint metal1
box -14 -100 1458 -96; paint metal1
box -14 -889 -10 -96; paint metal1
box -109 -889 -10 -885; paint metal1
# IN.d[9]
box 1806 -147 1810 -86; paint metal1
box -26 -90 1810 -86; paint metal1
box -26 -117 -22 -86; paint metal1
box -109 -117 -22 -113; paint metal1
# IN.d[8]
box 2158 -147 2162 -72; paint metal1
box 1529 -76 2162 -72; paint metal1
box 1529 -76 1533 5; paint metal1
# IN.d[7]
box 2518 -147 2522 -62; paint metal1
box 1879 -66 2522 -62; paint metal1
box 1879 -66 1883 5; paint metal1
# OP.r
box 2870 -147 2874 -52; paint metal1
box 2229 -56 2874 -52; paint metal1
box 2229 -56 2233 5; paint metal1
# OUT.r
box 3220 -326 3246 -322; paint metal1
box 3242 -326 3246 -40; paint metal1
box 2507 -44 3246 -40; paint metal1
box 2507 -44 2511 5; paint metal1
# OUT.d[10]
box 3220 -506 3258 -502; paint metal1
box 3254 -506 3258 -30; paint metal1
box 2857 -34 3258 -30; paint metal1
box 2857 -34 2861 5; paint metal1
# OP.d[0]
box 3220 -686 3270 -682; paint metal1
box 3266 -686 3270 -20; paint metal1
box 3266 -24 3283 -20; paint metal1
box 3279 -24 3283 5; paint metal1
# OP.d[1]
box 3220 -866 3312 -862; paint metal1
box 3308 -866 3312 -583; paint metal1
box 3308 -587 3401 -583; paint metal1
# OUT.d[8]
box 3220 -1046 3324 -1042; paint metal1
box 3320 -1046 3324 -861; paint metal1
box 3320 -865 3401 -861; paint metal1
# OUT.d[9]
box 3220 -1226 3336 -1222; paint metal1
box 3332 -1226 3336 -1211; paint metal1
box 3332 -1215 3401 -1211; paint metal1
# OUT.d[7]
box 3220 -1406 3382 -1402; paint metal1
box 3378 -1565 3382 -1402; paint metal1
box 3378 -1565 3401 -1561; paint metal1
# OUT.d[6]
box 3220 -1586 3370 -1582; paint metal1
box 3366 -1915 3370 -1582; paint metal1
box 3366 -1915 3401 -1911; paint metal1
# OUT.d[5]
box 3220 -1766 3358 -1762; paint metal1
box 3354 -2265 3358 -1762; paint metal1
box 3354 -2265 3401 -2261; paint metal1
# OUT.d[4]
box 3220 -1946 3346 -1942; paint metal1
box 3342 -2615 3346 -1942; paint metal1
box 3342 -2615 3401 -2611; paint metal1
# OUT.d[2]
box 3220 -2126 3334 -2122; paint metal1
box 3330 -2965 3334 -2122; paint metal1
box 3330 -2965 3401 -2961; paint metal1
# OUT.d[3]
box 3220 -2306 3322 -2302; paint metal1
box 3318 -3315 3322 -2302; paint metal1
box 3318 -3315 3401 -3311; paint metal1
# OUT.d[1]
box 3220 -2486 3294 -2482; paint metal1
box 3290 -3492 3294 -2482; paint metal1
box 2881 -3492 3294 -3488; paint metal1
box 2881 -3505 2885 -3488; paint metal1
# OUT.d[0]
box 3220 -2666 3282 -2662; paint metal1
box 3278 -3484 3282 -2662; paint metal1
box 2531 -3484 3282 -3480; paint metal1
box 2531 -3505 2535 -3480; paint metal1
# IN.d[6]
box 3220 -2846 3270 -2842; paint metal1
box 3266 -3476 3270 -2842; paint metal1
box 2109 -3476 3270 -3472; paint metal1
box 2109 -3505 2113 -3472; paint metal1
# IN.d[5]
box 3220 -3026 3258 -3022; paint metal1
box 3254 -3468 3258 -3022; paint metal1
box 1759 -3468 3258 -3464; paint metal1
box 1759 -3505 1763 -3464; paint metal1
# IN.d[4]
box 3220 -3206 3246 -3202; paint metal1
box 3242 -3460 3246 -3202; paint metal1
box 1409 -3460 3246 -3456; paint metal1
box 1409 -3505 1413 -3456; paint metal1
# IN.d[3]
box 2766 -3450 2770 -3380; paint metal1
box 1059 -3450 2770 -3446; paint metal1
box 1059 -3505 1063 -3446; paint metal1
# IN.d[2]
box 2310 -3440 2314 -3380; paint metal1
box 709 -3440 2314 -3436; paint metal1
box 709 -3505 713 -3436; paint metal1
# IN.d[1]
box 1854 -3430 1858 -3380; paint metal1
box 359 -3430 1858 -3426; paint metal1
box 359 -3505 363 -3426; paint metal1
# Reset
box 1406 -3420 1410 -3380; paint metal1
box 9 -3420 1410 -3416; paint metal1
box 9 -3505 13 -3416; paint metal1
# IN.d[0]
box 950 -3410 954 -3380; paint metal1
box -32 -3410 954 -3406; paint metal1
box -32 -3410 -28 -2913; paint metal1
box -109 -2917 -28 -2913; paint metal1
# IN.d[10]
box 494 -3400 498 -3380; paint metal1
box -18 -3400 498 -3396; paint metal1
box -18 -3400 -14 -2563; paint metal1
box -109 -2567 -14 -2563; paint metal1
box -107 -3067 -103 -2983; paint metal1
box -132 -3067 -103 -3061; paint metal1
box -132 -3067 -126 -3061; paint m2contact
box -107 -2717 -103 -2633; paint metal1
box -132 -2717 -103 -2711; paint metal1
box -132 -2717 -126 -2711; paint m2contact
box -107 -2367 -103 -2283; paint metal1
box -132 -2367 -103 -2361; paint metal1
box -132 -2367 -126 -2361; paint m2contact
box -205 -2017 -201 -1983; paint metal1
box -205 -2017 -169 -2011; paint metal1
box -175 -2017 -169 -2011; paint m2contact
box -107 -1667 -103 -1583; paint metal1
box -132 -1667 -103 -1661; paint metal1
box -132 -1667 -126 -1661; paint m2contact
box -107 -1317 -103 -1233; paint metal1
box -132 -1317 -103 -1311; paint metal1
box -132 -1317 -126 -1311; paint m2contact
box -205 -967 -201 -933; paint metal1
box -205 -967 -169 -961; paint metal1
box -175 -967 -169 -961; paint m2contact
box -107 -617 -103 -533; paint metal1
box -132 -617 -103 -611; paint metal1
box -132 -617 -126 -611; paint m2contact
box -107 -267 -103 -183; paint metal1
box -132 -267 -103 -261; paint metal1
box -132 -267 -126 -261; paint m2contact
box 329 -1 413 3; paint metal1
box 329 -1 335 28; paint metal1
box 329 22 335 28; paint m2contact
box 679 -1 763 3; paint metal1
box 679 -1 685 28; paint metal1
box 679 22 685 28; paint m2contact
box 1029 -1 1113 3; paint metal1
box 1029 -1 1035 28; paint metal1
box 1029 22 1035 28; paint m2contact
box 1379 -1 1463 3; paint metal1
box 1379 -1 1385 28; paint metal1
box 1379 22 1385 28; paint m2contact
box 1729 -1 1813 3; paint metal1
box 1729 -1 1735 28; paint metal1
box 1729 22 1735 28; paint m2contact
box 2079 -1 2163 3; paint metal1
box 2079 -1 2085 28; paint metal1
box 2079 22 2085 28; paint m2contact
box 2429 97 2463 101; paint metal1
box 2429 65 2435 101; paint metal1
box 2429 65 2435 71; paint m2contact
box 2779 97 2813 101; paint metal1
box 2779 65 2785 101; paint metal1
box 2779 65 2785 71; paint m2contact
box 3129 -1 3213 3; paint metal1
box 3129 -1 3135 28; paint metal1
box 3129 22 3135 28; paint m2contact
box 3395 -517 3399 -433; paint metal1
box 3395 -439 3424 -433; paint metal1
box 3418 -439 3424 -433; paint m2contact
box 3493 -817 3497 -783; paint metal1
box 3461 -789 3497 -783; paint metal1
box 3461 -789 3467 -783; paint m2contact
box 3493 -1167 3497 -1133; paint metal1
box 3461 -1139 3497 -1133; paint metal1
box 3461 -1139 3467 -1133; paint m2contact
box 3493 -1517 3497 -1483; paint metal1
box 3461 -1489 3497 -1483; paint metal1
box 3461 -1489 3467 -1483; paint m2contact
box 3493 -1867 3497 -1833; paint metal1
box 3461 -1839 3497 -1833; paint metal1
box 3461 -1839 3467 -1833; paint m2contact
box 3493 -2217 3497 -2183; paint metal1
box 3461 -2189 3497 -2183; paint metal1
box 3461 -2189 3467 -2183; paint m2contact
box 3493 -2567 3497 -2533; paint metal1
box 3461 -2539 3497 -2533; paint metal1
box 3461 -2539 3467 -2533; paint m2contact
box 3493 -2917 3497 -2883; paint metal1
box 3461 -2889 3497 -2883; paint metal1
box 3461 -2889 3467 -2883; paint m2contact
box 3493 -3267 3497 -3233; paint metal1
box 3461 -3239 3497 -3233; paint metal1
box 3461 -3239 3467 -3233; paint m2contact
box 2929 -3601 2963 -3597; paint metal1
box 2957 -3601 2963 -3565; paint metal1
box 2957 -3571 2963 -3565; paint m2contact
box 2579 -3601 2613 -3597; paint metal1
box 2607 -3601 2613 -3565; paint metal1
box 2607 -3571 2613 -3565; paint m2contact
box 2179 -3503 2263 -3499; paint metal1
box 2257 -3528 2263 -3499; paint metal1
box 2257 -3528 2263 -3522; paint m2contact
box 1829 -3503 1913 -3499; paint metal1
box 1907 -3528 1913 -3499; paint metal1
box 1907 -3528 1913 -3522; paint m2contact
box 1479 -3503 1563 -3499; paint metal1
box 1557 -3528 1563 -3499; paint metal1
box 1557 -3528 1563 -3522; paint m2contact
box 1129 -3503 1213 -3499; paint metal1
box 1207 -3528 1213 -3499; paint metal1
box 1207 -3528 1213 -3522; paint m2contact
box 779 -3503 863 -3499; paint metal1
box 857 -3528 863 -3499; paint metal1
box 857 -3528 863 -3522; paint m2contact
box 429 -3503 513 -3499; paint metal1
box 507 -3528 513 -3499; paint metal1
box 507 -3528 513 -3522; paint m2contact
box 79 -3503 163 -3499; paint metal1
box 157 -3528 163 -3499; paint metal1
box 157 -3528 163 -3522; paint m2contact
box -14 -3224 52 -3216; paint metal5
box -14 -3224 -6 -3216; paint m5contact
box -42 -3224 -6 -3216; paint metal4
box -42 -3224 -34 -3216; paint m4contact
box -70 -3224 -34 -3216; paint metal3
box -70 -3224 -62 -3216; paint m3contact
box -136 -3224 -62 -3216; paint metal2
box -14 -2454 52 -2446; paint metal5
box -14 -2454 -6 -2446; paint m5contact
box -42 -2454 -6 -2446; paint metal4
box -42 -2454 -34 -2446; paint m4contact
box -70 -2454 -34 -2446; paint metal3
box -70 -2454 -62 -2446; paint m3contact
box -136 -2454 -62 -2446; paint metal2
box -14 -1054 52 -1046; paint metal5
box -14 -1054 -6 -1046; paint m5contact
box -42 -1054 -6 -1046; paint metal4
box -42 -1054 -34 -1046; paint m4contact
box -70 -1054 -34 -1046; paint metal3
box -70 -1054 -62 -1046; paint m3contact
box -136 -1054 -62 -1046; paint metal2
box -14 -354 52 -346; paint metal5
box -14 -354 -6 -346; paint m5contact
box -42 -354 -6 -346; paint metal4
box -42 -354 -34 -346; paint m4contact
box -70 -354 -34 -346; paint metal3
box -70 -354 -62 -346; paint m3contact
box -136 -354 -62 -346; paint metal2
box 3202 -324 3310 -316; paint metal5
box 3302 -324 3310 -316; paint m5contact
box 3302 -324 3340 -316; paint metal4
box 3332 -324 3340 -316; paint m4contact
box 3332 -324 3468 -316; paint metal3
box 3460 -324 3468 -316; paint m3contact
box 3202 -3184 3310 -3176; paint metal5
box 3302 -3184 3310 -3176; paint m5contact
box 3302 -3184 3340 -3176; paint metal4
box 3332 -3184 3340 -3176; paint m4contact
box 3332 -3184 3468 -3176; paint metal3
box 3460 -3184 3468 -3176; paint m3contact
box 56 -144 64 -32; paint metal5
box 56 -40 64 -32; paint m5contact
box 56 -40 64 -12; paint metal4
box 56 -20 64 -12; paint m4contact
box 56 -20 64 72; paint metal3
box 56 64 168 72; paint metal3
box 160 64 168 72; paint m3contact
box 3202 -3468 3210 -3384; paint metal5
box 3202 -3468 3210 -3460; paint m5contact
box 3202 -3488 3210 -3460; paint metal4
box 3202 -3488 3210 -3480; paint m4contact
box 3202 -3572 3210 -3480; paint metal3
box 3130 -3572 3210 -3564; paint metal3
box 3130 -3572 3138 -3564; paint m3contact
save chip_top
extract all
ext2sim alias on
ext2sim labels on
ext2sim
select top cell
expand
box -500 -3800 3800 300
drc on
drc check
drc catchup
set errlist [drc listall why]
set full_errs 0
foreach {msg boxes} $errlist {
    set n [llength $boxes]
    incr full_errs $n
    puts "CHIP_DRC_RULE $n | $msg | ex=[lrange $boxes 0 3]"
}
puts "FULL_CHIP_UNFILTERED_DRC $full_errs"
quit -noprompt
