# Pure Magic script: import raw TritonRoute routed.def and build backprop_core.mag
# Run from newversion/layout/: magic -dnull -noconsole -T ../io_ring/g180.tech27 < build_core.tcl
path search +final_layout
lef read output.lef
def read routed.def

# Bridge 3- and 4-via stacks (Magic g180.tech27 only holds 2-via composite cuts per tile)
# OP_aa: bridge v4 (2161,3314) -> (2161,3323)
box 2159 3312 2163 3325; paint metal4
box 2159 3312 2163 3325; paint metal5
box 2159 3321 2164 3326; paint m5contact
box 2159 3312 2164 3317; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ar: bridge v3 (91,2324) -> (100,2324)
box 89 2322 102 2326; paint metal3
box 98 2322 103 2327; paint m4contact
box 87 2322 92 2327; erase m234contact; erase m4contact; paint metal3; paint metal4; paint m123contact
# IN_aa: bridge v4 (793,3197) -> (793,3188)
box 791 3186 795 3199; paint metal4
box 791 3186 796 3191; paint m5contact
box 791 3195 796 3200; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# OUT_aa: bridge v4 (1882,3386) -> (1882,3395)
box 1880 3384 1884 3397; paint metal4
box 1880 3384 1884 3397; paint metal5
box 1880 3393 1885 3398; paint m5contact
box 1880 3384 1885 3389; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# b__lsb: bridge v4 (928,1298) -> (928,1307)
box 926 1296 930 1309; paint metal4
box 926 1305 931 1310; paint m5contact
box 926 1296 931 1301; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# add__sub: bridge v4 (1774,2855) -> (1774,2846)
box 1772 2844 1776 2857; paint metal4
box 1772 2844 1777 2849; paint m5contact
box 1772 2853 1777 2858; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# Reset: bridge v4 (1171,956) -> (1198,956)
box 1169 954 1200 958; paint metal5
box 1196 954 1201 959; paint m5contact
box 1169 954 1174 959; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# Reset: bridge v4 (2800,731) -> (2751,731)
box 2749 729 2802 733; paint metal5
box 2749 729 2754 734; paint m5contact
box 2798 729 2803 734; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_52_6: bridge v4 (1243,389) -> (1252,389)
box 1241 387 1254 391; paint metal4
box 1241 387 1254 391; paint metal5
box 1250 387 1255 392; paint m5contact
# IN_ad_52_6: bridge v3 (1243,389) -> (1232,389)
box 1230 387 1245 391; paint metal3
box 1230 387 1245 391; paint metal4
box 1230 387 1235 392; paint m4contact
box 1239 387 1244 392; erase m345contact; erase m5contact; erase m234contact; erase m4contact; paint metal3; paint metal4; paint metal5; paint m123contact
# IN_ad_52_6: bridge v4 (1828,1271) -> (1828,1262)
box 1826 1260 1830 1273; paint metal4
box 1826 1260 1831 1265; paint m5contact
box 1826 1269 1831 1274; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_53_6: bridge v4 (1774,1415) -> (1765,1415)
box 1763 1413 1776 1417; paint metal4
box 1763 1413 1776 1417; paint metal5
box 1763 1413 1768 1418; paint m5contact
box 1772 1413 1777 1418; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_53_6: bridge v4 (1774,587) -> (1774,596)
box 1772 585 1776 598; paint metal4
box 1772 594 1777 599; paint m5contact
box 1772 585 1777 590; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_57_6: bridge v4 (1603,956) -> (1603,965)
box 1601 954 1605 967; paint metal4
box 1601 963 1606 968; paint m5contact
box 1601 954 1606 959; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_57_6: bridge v4 (1054,956) -> (1054,947)
box 1052 945 1056 958; paint metal4
box 1052 945 1057 950; paint m5contact
box 1052 954 1057 959; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_58_6: bridge v4 (1738,1181) -> (1738,1190)
box 1736 1179 1740 1192; paint metal4
box 1736 1188 1741 1193; paint m5contact
box 1736 1179 1741 1184; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_59_6: bridge v3 (82,1406) -> (91,1406)
box 80 1404 93 1408; paint metal3
box 89 1404 94 1409; paint m4contact
box 79 1404 84 1409; erase m234contact; erase m4contact; paint metal3; paint metal4; paint m123contact
# IN_ad_59_6: bridge v4 (1882,2378) -> (1882,2369)
box 1880 2367 1884 2380; paint metal4
box 1880 2367 1885 2372; paint m5contact
box 1880 2376 1885 2381; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# IN_ad_59_6: bridge v4 (1882,1415) -> (1873,1415)
box 1871 1413 1884 1417; paint metal4
box 1871 1413 1884 1417; paint metal5
box 1871 1413 1876 1418; paint m5contact
box 1880 1413 1885 1418; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# OUT_ad_50_6: bridge v4 (3016,1829) -> (3016,1820)
box 3014 1818 3018 1831; paint metal4
box 3014 1818 3019 1823; paint m5contact
box 3014 1827 3019 1832; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# OUT_ad_51_6: bridge v4 (3079,1829) -> (3079,1820)
box 3077 1818 3081 1831; paint metal4
box 3077 1818 3082 1823; paint m5contact
box 3077 1827 3082 1832; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# OUT_ad_52_6: bridge v4 (2890,1829) -> (2890,1820)
box 2888 1818 2892 1831; paint metal4
box 2888 1818 2893 1823; paint m5contact
box 2888 1827 2893 1832; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# OUT_ad_53_6: bridge v4 (2917,2000) -> (2917,1991)
box 2915 1989 2919 2002; paint metal4
box 2915 1989 2920 1994; paint m5contact
box 2915 1998 2920 2003; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# ctrl_ajoin__pre_ay: bridge v4 (1810,2513) -> (1810,2522)
box 1808 2511 1812 2524; paint metal4
box 1808 2520 1813 2525; paint m5contact
box 1808 2511 1813 2516; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# ctrl_ajoin__pre_ay: bridge v4 (1810,3107) -> (1810,3098)
box 1808 3096 1812 3109; paint metal4
box 1808 3096 1813 3101; paint m5contact
box 1808 3105 1813 3110; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# ctrl_aack__in_ac: bridge v4 (1369,2387) -> (1369,2396)
box 1367 2385 1371 2398; paint metal4
box 1367 2385 1371 2398; paint metal5
box 1367 2394 1372 2399; paint m5contact
box 1367 2385 1372 2390; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# ctrl_amac__step_arest_aa: bridge v4 (1225,2459) -> (1225,2450)
box 1223 2448 1227 2461; paint metal4
box 1223 2448 1227 2461; paint metal5
box 1223 2448 1228 2453; paint m5contact
box 1223 2457 1228 2462; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aadd__sum_51_6: bridge v3 (2215,461) -> (2224,461)
box 2213 459 2226 463; paint metal3
box 2222 459 2227 464; paint m4contact
box 2209 454 2214 459; erase m234contact; erase m4contact; paint metal3; paint metal4; paint m123contact
# dp_aa_512_6: bridge v4 (1513,713) -> (1513,704)
box 1511 702 1515 715; paint metal4
box 1511 702 1515 715; paint metal5
box 1511 702 1516 707; paint m5contact
box 1511 711 1516 716; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aa_518_6: bridge v4 (1900,2855) -> (1909,2855)
box 1898 2853 1911 2857; paint metal5
box 1907 2853 1912 2858; paint m5contact
box 1898 2853 1903 2858; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aa_519_6: bridge v4 (1630,2945) -> (1630,2936)
box 1628 2934 1632 2947; paint metal4
box 1628 2934 1633 2939; paint m5contact
box 1628 2943 1633 2948; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aa_520_6: bridge v4 (1792,2954) -> (1792,2945)
box 1790 2943 1794 2956; paint metal4
box 1790 2943 1795 2948; paint m5contact
box 1790 2952 1795 2957; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aacc__pick_ap1_515_6: bridge v4 (2098,2099) -> (2098,2108)
box 2096 2097 2100 2110; paint metal4
box 2096 2097 2100 2110; paint metal5
box 2096 2106 2101 2111; paint m5contact
box 2096 2097 2101 2102; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aacc__pick_ap1_516_6: bridge v4 (2179,2216) -> (2179,2225)
box 2177 2214 2181 2227; paint metal4
box 2177 2214 2181 2227; paint metal5
box 2177 2223 2182 2228; paint m5contact
box 2177 2214 2182 2219; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aalu22_ab__eff_512_6: bridge v4 (1657,1640) -> (1657,1631)
box 1655 1629 1659 1642; paint metal4
box 1655 1629 1660 1634; paint m5contact
box 1655 1638 1660 1643; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aalu22_ab__eff_513_6: bridge v4 (1639,857) -> (1639,866)
box 1637 855 1641 868; paint metal4
box 1637 864 1642 869; paint m5contact
box 1637 855 1642 860; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aalu22_ab__eff_515_6: bridge v4 (1783,1307) -> (1783,1316)
box 1781 1305 1785 1318; paint metal4
box 1781 1314 1786 1319; paint m5contact
box 1781 1305 1786 1310; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aalu22_ab__eff_516_6: bridge v4 (1927,2243) -> (1927,2234)
box 1925 2232 1929 2245; paint metal4
box 1925 2232 1930 2237; paint m5contact
box 1925 2241 1930 2246; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_aalu22_acy_54_6: bridge v4 (2521,497) -> (2530,497)
box 2519 495 2532 499; paint metal4
box 2519 495 2532 499; paint metal5
box 2528 495 2533 500; paint m5contact
box 2519 495 2524 500; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_areg__a_acm__hi: bridge v4 (1144,1865) -> (1135,1865)
box 1133 1863 1146 1867; paint metal5
box 1133 1863 1138 1868; paint m5contact
box 1142 1863 1147 1868; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact
# dp_areg__b_agated: bridge v4 (586,1307) -> (586,1298)
box 584 1296 588 1309; paint metal4
box 584 1296 589 1301; paint m5contact
box 584 1305 589 1310; erase m345contact; erase m5contact; paint metal4; paint metal5; paint m234contact

save backprop_core
quit -noprompt
