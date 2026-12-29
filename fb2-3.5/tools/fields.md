# fb2-3.5: live fields on the 480x320 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 338,286 138x18 | Jost 16 | `VA3ABCD/302123401` = 123 px |
| MMDVM | t1 | status | 76,257 248x22 | Jost 24 | `MMDVM STOPPED` = 145 px |
| MMDVM | t2 | date and time | 353,6 119x16 | Roboto Mono 16 | `12/17/26 13:45:22` = 119 px; `12/28/2026 04:59:59 PM`: cut after 17 of 22 |
| MMDVM | t3 | IP address | 86,172 146x20 | Jost 16 | `wlan0:192.168.100.200` = 127 px |
| MMDVM | t4 | owner call | 144,3 170x28 | Jost 32 | `VA3ABCDEFG` = 149 px |
| MMDVM | t5 | owner DMR ID | 376,257 96x22 | Jost 24 | `302123401` = 91 px |
| MMDVM | t20 | CPU temperature | 86,192 64x20 | Jost 20 | `107.6 °F` = 48 px |
| MMDVM | t21 | CPU clock | 152,192 80x20 | Jost 16 | `2400 MHz` = 58 px |
| MMDVM | t22 | load average | 86,212 146x20 | Jost 16 | `10.42 10.37 10.21` = 101 px |
| MMDVM | t23 | disk free | 86,232 146x20 | Jost 16 | `117.6 GB` = 50 px |
| MMDVM | t30 | RX frequency | 10,78 220x41 | Roboto Mono 40 | `439.987500` = 180 px; `1296.000000`: fits |
| MMDVM | t31 | location | 86,152 146x20 | Jost 16 | `Grand Rapids, Michigan` = 127 px; `Rancho Santa Margarita, California`: cut after 25 of 34 |
| MMDVM | t32 | TX frequency | 250,78 220x41 | Roboto Mono 40 | `439.987500` = 180 px; `1296.000000`: fits |
| MMDVM | utc_mm | UTC month | 353,22 14x16 | Roboto Mono 16 | `12` = 14 px |
| MMDVM | utc_dd | UTC day | 374,22 14x16 | Roboto Mono 16 | `17` = 14 px |
| MMDVM | utc_yy | UTC year | 395,22 14x16 | Roboto Mono 16 | `26` = 14 px |
| MMDVM | utc_hh | UTC hour | 416,22 14x16 | Roboto Mono 16 | `20` = 14 px |
| MMDVM | utc_ms | UTC minutes and seconds | 437,22 35x16 | Roboto Mono 16 | `45:22` = 35 px |
| MMDVM | loc_tz | local time zone | 328,6 21x16 | Roboto Mono 16 | `MST` = 21 px |
| DMR | t0 | TS1 caller | 88,115 254x38 | Roboto Mono 32 | `1 N VA3ABCDEFGHJ` = 240 px |
| DMR | t1 | TS1 destination | 129,50 146x32 | Roboto Mono 32 | `TG3112345` = 135 px |
| DMR | t2 | TS2 caller | 88,213 254x38 | Roboto Mono 32 | `2 N VA3ABCDEFGHJ` = 240 px |
| DMR | t3 | TS2 destination | 321,50 146x32 | Roboto Mono 32 | `TG3112345` = 135 px |
| DMR | t4 | TS1 RSSI | 382,122 92x24 | Roboto Mono 24 | `-101dBm` = 77 px |
| DMR | t5 | TS2 RSSI | 382,220 92x24 | Roboto Mono 24 | `-101dBm` = 77 px |
| DMR | t6 | TS1 BER | 419,154 55x24 | Roboto Mono 24 | `12.5%` = 55 px |
| DMR | t7 | TS2 BER | 419,252 55x24 | Roboto Mono 24 | `12.5%` = 55 px |
| DMR | t8 | TS2 talker alias | 88,252 300x24 | Jost 24 | `N VA3ABCD Jonathan Smith Ohio` = 258 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 88,154 300x24 | Jost 24 | `N VA3ABCD Jonathan Smith Ohio` = 258 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 104,91 172x20 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t11 | TS2 talkgroup name | 104,189 172x20 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t200 | TS1 country | 282,91 188x20 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DMR | t202 | TS2 country | 282,189 188x20 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DStar | t0 | caller MY1/MY2 | 90,90 380x46 | Roboto Mono 40 | `N N0CALL  /ID51` = 270 px |
| DStar | t1 | UR call | 200,50 270x32 | Roboto Mono 32 | `VA3ABCDE` = 120 px |
| DStar | t2 | via reflector | 264,190 211x34 | Roboto Mono 32 | `via REF030 C` = 180 px |
| DStar | t3 | RSSI | 8,190 136x34 | Roboto Mono 32 | `-101dBm` = 105 px |
| DStar | t4 | BER | 154,190 100x34 | Roboto Mono 32 | `12.5%` = 75 px |
| DStar | t200 | country | 90,139 380x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| YSF | t0 | caller | 90,90 380x46 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| YSF | t1 | destination DG-ID | 200,50 270x32 | Roboto Mono 32 | `DG-ID 127` = 135 px |
| YSF | t2 | origin | 264,190 211x34 | Roboto Mono 32 | `at AMERICALINK` = 210 px |
| YSF | t3 | RSSI | 8,190 136x34 | Roboto Mono 32 | `-101dBm` = 105 px |
| YSF | t4 | BER | 154,190 100x34 | Roboto Mono 32 | `12.5%` = 75 px |
| YSF | t200 | country | 90,139 380x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| P25 | t0 | caller | 90,90 380x46 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| P25 | t1 | destination | 200,50 270x32 | Roboto Mono 32 | `TG1234567` = 135 px |
| P25 | t2 | RSSI | 8,190 136x34 | Roboto Mono 32 | `-101dBm` = 105 px |
| P25 | t3 | BER | 154,190 100x34 | Roboto Mono 32 | `12.5%` = 75 px |
| P25 | t200 | country | 90,139 380x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| NXDN | t0 | caller | 90,90 380x46 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| NXDN | t1 | destination | 200,50 270x32 | Roboto Mono 32 | `TG65000` = 105 px |
| NXDN | t2 | RSSI | 8,190 136x34 | Roboto Mono 32 | `-101dBm` = 105 px |
| NXDN | t3 | BER | 154,190 100x34 | Roboto Mono 32 | `12.5%` = 75 px |
| NXDN | t200 | country | 90,139 380x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| POCSAG | t0 | RIC | 136,50 334x32 | Roboto Mono 32 | `RIC: 2504009` = 180 px |
| POCSAG | t1 | message | 10,112 460x164 | Jost 24 | 200 characters in 4 lines |
| M17 | t0 | caller | 90,90 380x46 | Roboto Mono 40 | `N VA3ABCDEF` = 198 px |
| M17 | t1 | destination | 200,50 270x32 | Roboto Mono 32 | `M17-USA A` = 135 px |
| M17 | t2 | RSSI | 8,190 136x34 | Roboto Mono 32 | `-101dBm` = 105 px |
| M17 | t3 | BER | 154,190 100x34 | Roboto Mono 32 | `12.5%` = 75 px |
| M17 | t200 | country | 90,139 380x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |

## Fields whose text runs when it is too long

Up to `Surely fits` characters it stands still whatever it says.  Above that it runs in
Roboto Mono (count); in Jost only if the width that the panel adds up is more than the
box (width).  The room is what the field takes.  The other fields cannot get too long, see `FIXED` in fb2_scroll.py.

| Page | Field | Shows | Surely fits | Rule | Room, characters |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 11 | width | 30 |
| MMDVM | t1 | status | 14 | width | 35 |
| MMDVM | t3 | IP address | 12 | width | 35 |
| MMDVM | t4 | owner call | 7 | width | 12 |
| MMDVM | t5 | owner DMR ID | 5 | width | 12 |
| MMDVM | t30 | RX frequency | 12 | count | 15 |
| MMDVM | t31 | location | 12 | width | 64 |
| MMDVM | t32 | TX frequency | 12 | count | 15 |
| DMR | t0 | TS1 caller | 16 | count | 35 |
| DMR | t1 | TS1 destination | 9 | count | 16 |
| DMR | t2 | TS2 caller | 16 | count | 35 |
| DMR | t3 | TS2 destination | 9 | count | 16 |
| DMR | t8 | TS2 talker alias | 17 | width | 40 |
| DMR | t9 | TS1 talker alias | 17 | width | 40 |
| DMR | t10 | TS1 talkgroup name | 14 | width | 48 |
| DMR | t11 | TS2 talkgroup name | 14 | width | 48 |
| DStar | t0 | caller MY1/MY2 | 21 | count | 35 |
| DStar | t1 | UR call | 18 | count | 20 |
| DStar | t2 | via reflector | 14 | count | 20 |
| YSF | t0 | caller | 21 | count | 35 |
| YSF | t1 | destination DG-ID | 18 | count | 20 |
| YSF | t2 | origin | 14 | count | 20 |
| P25 | t0 | caller | 21 | count | 35 |
| P25 | t1 | destination | 18 | count | 20 |
| NXDN | t0 | caller | 21 | count | 35 |
| NXDN | t1 | destination | 18 | count | 20 |
| POCSAG | t0 | RIC | 22 | count | 24 |
| M17 | t0 | caller | 21 | count | 35 |
| M17 | t1 | destination | 18 | count | 20 |

## Lettering left out because it would be too small to read

None.
