# Pure Magic script: place backprop_core in ring.mag, wire 31 pads + 5 unused pads + 8 power straps
# Run from newversion/layout/:
#   cp ../io_ring/ring.mag chip_top.mag
#   magic -dnull -noconsole -T ../io_ring/g180.tech27 < build_chip_top.tcl
path search +final_layout
load chip_top
# Core cell bbox origin is (79,161); placing at (41,-3385) gives exact transform DX=-38, DY=-3546 (0 lambda pin offset)
box 41 -3385 41 -3385
getcell backprop_core
select clear
box 568 -147 572 -118
paint metal1
box -22 -122 572 -118
paint metal1
box -22 -189 -18 -118
paint metal1
box -111 -189 -18 -185
paint metal1
box 1096 -147 1100 -28
paint metal1
box 1096 -32 1533 -28
paint metal1
box 1529 -32 1533 7
paint metal1
box 1632 -147 1636 -42
paint metal1
box 1632 -46 1883 -42
paint metal1
box 1879 -46 1883 7
paint metal1
box 2160 -147 2164 -56
paint metal1
box 2160 -60 2161 -56
paint metal1
box 2157 -60 2161 7
paint metal1
box 2688 -147 2692 -70
paint metal1
box 2583 -74 2688 -70
paint metal1
box 2579 -74 2583 7
paint metal1
box 3215 -362 3242 -358
paint metal1
box 3238 -362 3242 -94
paint metal1
box 2929 -98 3242 -94
paint metal1
box 2929 -98 2933 7
paint metal1
box 3215 -578 3256 -574
paint metal1
box 3252 -578 3256 -80
paint metal1
box 3207 -84 3256 -80
paint metal1
box 3207 -84 3211 7
paint metal1
box 3215 -794 3270 -790
paint metal1
box 3266 -794 3270 -583
paint metal1
box 3266 -587 3403 -583
paint metal1
box 3215 -1010 3284 -1006
paint metal1
box 3280 -1010 3284 -861
paint metal1
box 3280 -865 3403 -861
paint metal1
box 3215 -1226 3366 -1222
paint metal1
box 3362 -1226 3366 -1211
paint metal1
box 3362 -1215 3403 -1211
paint metal1
box 3215 -1442 3352 -1438
paint metal1
box 3348 -1561 3352 -1442
paint metal1
box 3348 -1565 3403 -1561
paint metal1
box 3215 -1658 3338 -1654
paint metal1
box 3334 -1911 3338 -1658
paint metal1
box 3334 -1915 3403 -1911
paint metal1
box 3215 -1874 3324 -1870
paint metal1
box 3320 -2261 3324 -1874
paint metal1
box 3320 -2265 3403 -2261
paint metal1
box 3215 -2090 3310 -2086
paint metal1
box 3306 -2611 3310 -2090
paint metal1
box 3306 -2615 3403 -2611
paint metal1
box 3215 -2306 3296 -2302
paint metal1
box 3292 -2961 3296 -2306
paint metal1
box 3292 -2965 3403 -2961
paint metal1
box 3215 -2522 3282 -2518
paint metal1
box 3278 -3311 3282 -2522
paint metal1
box 3278 -3315 3403 -3311
paint metal1
box 3215 -2738 3268 -2734
paint metal1
box 3264 -3496 3268 -2734
paint metal1
box 2881 -3496 3268 -3492
paint metal1
box 2881 -3507 2885 -3492
paint metal1
box 3215 -2954 3254 -2950
paint metal1
box 3250 -3488 3254 -2950
paint metal1
box 2531 -3488 3254 -3484
paint metal1
box 2531 -3507 2535 -3484
paint metal1
box 3215 -3170 3240 -3166
paint metal1
box 3236 -3480 3240 -3166
paint metal1
box 2181 -3480 3240 -3476
paint metal1
box 2181 -3507 2185 -3476
paint metal1
box 2928 -3472 2932 -3381
paint metal1
box 1763 -3472 2928 -3468
paint metal1
box 1759 -3507 1763 -3468
paint metal1
box 2640 -3464 2644 -3381
paint metal1
box 1413 -3464 2640 -3460
paint metal1
box 1409 -3507 1413 -3460
paint metal1
box 2352 -3456 2356 -3381
paint metal1
box 1063 -3456 2352 -3452
paint metal1
box 1059 -3507 1063 -3452
paint metal1
box 2064 -3448 2068 -3381
paint metal1
box 713 -3448 2064 -3444
paint metal1
box 709 -3507 713 -3444
paint metal1
box 1776 -3440 1780 -3381
paint metal1
box 363 -3440 1776 -3436
paint metal1
box 359 -3507 363 -3436
paint metal1
box 1480 -3432 1484 -3381
paint metal1
box 13 -3432 1480 -3428
paint metal1
box 9 -3507 13 -3428
paint metal1
box 1192 -3424 1196 -3381
paint metal1
box -68 -3424 1196 -3420
paint metal1
box -68 -3424 -64 -2913
paint metal1
box -111 -2917 -64 -2913
paint metal1
box 904 -3416 908 -3381
paint metal1
box -54 -3416 908 -3412
paint metal1
box -54 -3416 -50 -2563
paint metal1
box -111 -2567 -50 -2563
paint metal1
box 616 -3408 620 -3381
paint metal1
box -40 -3408 620 -3404
paint metal1
box -40 -3408 -36 -1863
paint metal1
box -111 -1867 -36 -1863
paint metal1
box 328 -3400 332 -3381
paint metal1
box -26 -3400 332 -3396
paint metal1
box -26 -3400 -22 -1513
paint metal1
box -111 -1517 -22 -1513
paint metal1
box 14 -2306 45 -2302
paint metal1
box 14 -2306 18 -1163
paint metal1
box -111 -1167 18 -1163
paint metal1
box 26 -1226 45 -1222
paint metal1
box 26 -1226 30 -813
paint metal1
box -111 -817 30 -813
paint metal1
box -107 -3067 -103 -2983
paint metal1
box -132 -3067 -103 -3061
paint metal1
box -132 -3067 -126 -3061
paint m2contact
box -107 -2717 -103 -2633
paint metal1
box -132 -2717 -103 -2711
paint metal1
box -132 -2717 -126 -2711
paint m2contact
box -107 -2367 -103 -2283
paint metal1
box -132 -2367 -103 -2361
paint metal1
box -132 -2367 -126 -2361
paint m2contact
box -107 -2017 -103 -1933
paint metal1
box -132 -2017 -103 -2011
paint metal1
box -132 -2017 -126 -2011
paint m2contact
box -107 -1667 -103 -1583
paint metal1
box -132 -1667 -103 -1661
paint metal1
box -132 -1667 -126 -1661
paint m2contact
box -107 -1317 -103 -1233
paint metal1
box -132 -1317 -103 -1311
paint metal1
box -132 -1317 -126 -1311
paint m2contact
box -107 -967 -103 -883
paint metal1
box -132 -967 -103 -961
paint metal1
box -132 -967 -126 -961
paint m2contact
box -107 -617 -103 -533
paint metal1
box -132 -617 -103 -611
paint metal1
box -132 -617 -126 -611
paint m2contact
box -205 -267 -201 -233
paint metal1
box -205 -267 -169 -261
paint metal1
box -175 -267 -169 -261
paint m2contact
box 329 -1 413 3
paint metal1
box 329 -1 335 28
paint metal1
box 329 22 335 28
paint m2contact
box 679 -1 763 3
paint metal1
box 679 -1 685 28
paint metal1
box 679 22 685 28
paint m2contact
box 1029 -1 1113 3
paint metal1
box 1029 -1 1035 28
paint metal1
box 1029 22 1035 28
paint m2contact
box 1379 -1 1463 3
paint metal1
box 1379 -1 1385 28
paint metal1
box 1379 22 1385 28
paint m2contact
box 1729 -1 1813 3
paint metal1
box 1729 -1 1735 28
paint metal1
box 1729 22 1735 28
paint m2contact
box 2079 97 2113 101
paint metal1
box 2079 65 2085 101
paint metal1
box 2079 65 2085 71
paint m2contact
box 2429 -1 2513 3
paint metal1
box 2429 -1 2435 28
paint metal1
box 2429 22 2435 28
paint m2contact
box 2779 -1 2863 3
paint metal1
box 2779 -1 2785 28
paint metal1
box 2779 22 2785 28
paint m2contact
box 3129 97 3163 101
paint metal1
box 3129 65 3135 101
paint metal1
box 3129 65 3135 71
paint m2contact
box 3395 -517 3399 -433
paint metal1
box 3395 -439 3424 -433
paint metal1
box 3418 -439 3424 -433
paint m2contact
box 3493 -817 3497 -783
paint metal1
box 3461 -789 3497 -783
paint metal1
box 3461 -789 3467 -783
paint m2contact
box 3493 -1167 3497 -1133
paint metal1
box 3461 -1139 3497 -1133
paint metal1
box 3461 -1139 3467 -1133
paint m2contact
box 3493 -1517 3497 -1483
paint metal1
box 3461 -1489 3497 -1483
paint metal1
box 3461 -1489 3467 -1483
paint m2contact
box 3493 -1867 3497 -1833
paint metal1
box 3461 -1839 3497 -1833
paint metal1
box 3461 -1839 3467 -1833
paint m2contact
box 3493 -2217 3497 -2183
paint metal1
box 3461 -2189 3497 -2183
paint metal1
box 3461 -2189 3467 -2183
paint m2contact
box 3493 -2567 3497 -2533
paint metal1
box 3461 -2539 3497 -2533
paint metal1
box 3461 -2539 3467 -2533
paint m2contact
box 3493 -2917 3497 -2883
paint metal1
box 3461 -2889 3497 -2883
paint metal1
box 3461 -2889 3467 -2883
paint m2contact
box 3493 -3267 3497 -3233
paint metal1
box 3461 -3239 3497 -3233
paint metal1
box 3461 -3239 3467 -3233
paint m2contact
box 2929 -3601 2963 -3597
paint metal1
box 2957 -3601 2963 -3565
paint metal1
box 2957 -3571 2963 -3565
paint m2contact
box 2579 -3601 2613 -3597
paint metal1
box 2607 -3601 2613 -3565
paint metal1
box 2607 -3571 2613 -3565
paint m2contact
box 2229 -3601 2263 -3597
paint metal1
box 2257 -3601 2263 -3565
paint metal1
box 2257 -3571 2263 -3565
paint m2contact
box 1829 -3503 1913 -3499
paint metal1
box 1907 -3528 1913 -3499
paint metal1
box 1907 -3528 1913 -3522
paint m2contact
box 1479 -3503 1563 -3499
paint metal1
box 1557 -3528 1563 -3499
paint metal1
box 1557 -3528 1563 -3522
paint m2contact
box 1129 -3503 1213 -3499
paint metal1
box 1207 -3528 1213 -3499
paint metal1
box 1207 -3528 1213 -3522
paint m2contact
box 779 -3503 863 -3499
paint metal1
box 857 -3528 863 -3499
paint metal1
box 857 -3528 863 -3522
paint m2contact
box 429 -3503 513 -3499
paint metal1
box 507 -3528 513 -3499
paint metal1
box 507 -3528 513 -3522
paint m2contact
box 79 -3503 163 -3499
paint metal1
box 157 -3528 163 -3499
paint metal1
box 157 -3528 163 -3522
paint m2contact
box -14 -3224 54 -3216
paint metal5
box -14 -3224 -6 -3216
paint m5contact
box -42 -3224 -6 -3216
paint metal4
box -42 -3224 -34 -3216
paint m4contact
box -70 -3224 -34 -3216
paint metal3
box -70 -3224 -62 -3216
paint m3contact
box -136 -3224 -62 -3216
paint metal2
box -14 -2454 54 -2446
paint metal5
box -14 -2454 -6 -2446
paint m5contact
box -42 -2454 -6 -2446
paint metal4
box -42 -2454 -34 -2446
paint m4contact
box -70 -2454 -34 -2446
paint metal3
box -70 -2454 -62 -2446
paint m3contact
box -136 -2454 -62 -2446
paint metal2
box -14 -1054 54 -1046
paint metal5
box -14 -1054 -6 -1046
paint m5contact
box -42 -1054 -6 -1046
paint metal4
box -42 -1054 -34 -1046
paint m4contact
box -70 -1054 -34 -1046
paint metal3
box -70 -1054 -62 -1046
paint m3contact
box -136 -1054 -62 -1046
paint metal2
box -14 -354 54 -346
paint metal5
box -14 -354 -6 -346
paint m5contact
box -42 -354 -6 -346
paint metal4
box -42 -354 -34 -346
paint m4contact
box -70 -354 -34 -346
paint metal3
box -70 -354 -62 -346
paint m3contact
box -136 -354 -62 -346
paint metal2
box 3196 -324 3310 -316
paint metal5
box 3302 -324 3310 -316
paint m5contact
box 3302 -324 3340 -316
paint metal4
box 3332 -324 3340 -316
paint m4contact
box 3332 -324 3468 -316
paint metal3
box 3460 -324 3468 -316
paint m3contact
box 3196 -3184 3310 -3176
paint metal5
box 3302 -3184 3310 -3176
paint m5contact
box 3302 -3184 3340 -3176
paint metal4
box 3332 -3184 3340 -3176
paint m4contact
box 3332 -3184 3468 -3176
paint metal3
box 3460 -3184 3468 -3176
paint m3contact
box 58 -138 66 -32
paint metal5
box 58 -40 66 -32
paint m5contact
box 58 -40 66 -12
paint metal4
box 58 -20 66 -12
paint m4contact
box 58 -20 66 72
paint metal3
box 58 64 168 72
paint metal3
box 160 64 168 72
paint m3contact
box 3196 -3468 3204 -3384
paint metal5
box 3196 -3468 3204 -3460
paint m5contact
box 3196 -3488 3204 -3460
paint metal4
box 3196 -3488 3204 -3480
paint m4contact
box 3196 -3572 3204 -3480
paint metal3
box 3130 -3572 3204 -3564
paint metal3
box 3130 -3572 3138 -3564
paint m3contact
select top cell
expand
drc on
drc check
drc catchup
set errlist [drc listall why]; set full_errs 0; set ring_errs 0
foreach {msg boxes} $errlist {
    set n [llength $boxes]
    incr full_errs $n
    puts "DRC_RULE $n $msg"
    foreach b $boxes {
        lassign $b x1 y1 x2 y2
        if {$x1 < 42 || $x2 > 3218 || $y1 < -3384 || $y2 > -144} {
            incr ring_errs
            puts "RING_ERR: $msg at $b"
        }
    }
}
puts "FULL_CHIP_UNFILTERED_DRC $full_errs"
puts "OUTSIDE_CORE_RING_DRC $ring_errs"
save chip_top
extract all
ext2sim alias on
ext2sim labels on
ext2sim
quit -noprompt
