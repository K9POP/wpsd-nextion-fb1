# fb2-4.3: live fields on the 480x272 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 338,243 138x15 | Jost 16 | `VA3ABCD/302123401` = 123 px |
| MMDVM | t1 | status | 76,218 248x19 | Jost 16 | `MMDVM STOPPED` = 101 px |
| MMDVM | t2 | date and time | 353,5 119x14 | Roboto Mono 16 | `12/17/26 13:45:22` = 119 px; `12/28/2026 04:59:59 PM`: cut after 17 of 22 |
| MMDVM | t3 | IP address | 86,146 146x17 | Jost 16 | `wlan0:192.168.100.200` = 127 px |
| MMDVM | t4 | owner call | 144,3 170x23 | Jost 24 | `VA3ABCDEFG` = 113 px |
| MMDVM | t5 | owner DMR ID | 376,218 96x19 | Jost 16 | `302123401` = 62 px |
| MMDVM | t20 | CPU temperature | 86,163 64x17 | Jost 20 | `107.6 °F` = 48 px |
| MMDVM | t21 | CPU clock | 152,163 80x17 | Jost 16 | `2400 MHz` = 58 px |
| MMDVM | t22 | load average | 86,180 146x17 | Jost 16 | `10.42 10.37 10.21` = 101 px |
| MMDVM | t23 | disk free | 86,197 146x17 | Jost 16 | `117.6 GB` = 50 px |
| MMDVM | t30 | RX frequency | 10,66 220x35 | Roboto Mono 32 | `439.987500` = 150 px; `1296.000000`: fits |
| MMDVM | t31 | location | 86,129 146x17 | Jost 16 | `Grand Rapids, Michigan` = 127 px; `Rancho Santa Margarita, California`: cut after 25 of 34 |
| MMDVM | t32 | TX frequency | 250,66 220x35 | Roboto Mono 32 | `439.987500` = 150 px; `1296.000000`: fits |
| MMDVM | utc_mm | UTC month | 353,19 14x13 | Roboto Mono 16 | `12` = 14 px |
| MMDVM | utc_dd | UTC day | 374,19 14x13 | Roboto Mono 16 | `17` = 14 px |
| MMDVM | utc_yy | UTC year | 395,19 14x13 | Roboto Mono 16 | `26` = 14 px |
| MMDVM | utc_hh | UTC hour | 416,19 14x13 | Roboto Mono 16 | `20` = 14 px |
| MMDVM | utc_ms | UTC minutes and seconds | 437,19 35x13 | Roboto Mono 16 | `45:22` = 35 px |
| MMDVM | loc_tz | local time zone | 329,5 21x14 | Roboto Mono 16 | `MST` = 21 px |
| DMR | t0 | TS1 caller | 88,98 254x32 | Roboto Mono 24 | `1 N VA3ABCDEFGHJ` = 176 px |
| DMR | t1 | TS1 destination | 129,43 146x27 | Roboto Mono 24 | `TG3112345` = 99 px |
| DMR | t2 | TS2 caller | 88,181 254x32 | Roboto Mono 24 | `2 N VA3ABCDEFGHJ` = 176 px |
| DMR | t3 | TS2 destination | 321,43 146x27 | Roboto Mono 24 | `TG3112345` = 99 px |
| DMR | t4 | TS1 RSSI | 382,104 92x20 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t5 | TS2 RSSI | 382,187 92x20 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t6 | TS1 BER | 419,131 55x20 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t7 | TS2 BER | 419,214 55x21 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t8 | TS1 talker alias | 88,131 300x20 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS2 talker alias | 88,214 300x21 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 104,77 172x17 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t11 | TS2 talkgroup name | 104,161 172x17 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t200 | TS1 country | 282,77 188x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DMR | t202 | TS2 country | 282,161 188x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DStar | t0 | caller MY1/MY2 | 90,77 380x39 | Roboto Mono 32 | `N N0CALL  /ID51` = 225 px |
| DStar | t1 | UR call | 200,43 270x27 | Roboto Mono 24 | `VA3ABCDE` = 88 px |
| DStar | t2 | via reflector | 264,162 211x28 | Roboto Mono 24 | `via REF030 C` = 132 px |
| DStar | t3 | RSSI | 8,162 136x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| DStar | t4 | BER | 154,162 100x28 | Roboto Mono 24 | `12.5%` = 55 px |
| DStar | t200 | country | 90,118 380x19 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| YSF | t0 | caller | 90,77 380x39 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| YSF | t1 | destination DG-ID | 200,43 270x27 | Roboto Mono 24 | `DG-ID 127` = 99 px |
| YSF | t2 | origin | 264,162 211x28 | Roboto Mono 24 | `at AMERICALINK` = 154 px |
| YSF | t3 | RSSI | 8,162 136x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| YSF | t4 | BER | 154,162 100x28 | Roboto Mono 24 | `12.5%` = 55 px |
| YSF | t200 | country | 90,118 380x19 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| P25 | t0 | caller | 90,77 380x39 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| P25 | t1 | destination | 200,43 270x27 | Roboto Mono 24 | `TG1234567` = 99 px |
| P25 | t2 | RSSI | 8,162 136x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| P25 | t3 | BER | 154,162 100x28 | Roboto Mono 24 | `12.5%` = 55 px |
| P25 | t200 | country | 90,118 380x19 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| NXDN | t0 | caller | 90,77 380x39 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| NXDN | t1 | destination | 200,43 270x27 | Roboto Mono 24 | `TG65000` = 77 px |
| NXDN | t2 | RSSI | 8,162 136x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| NXDN | t3 | BER | 154,162 100x28 | Roboto Mono 24 | `12.5%` = 55 px |
| NXDN | t200 | country | 90,118 380x19 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| POCSAG | t0 | RIC | 136,43 334x27 | Roboto Mono 24 | `RIC: 2504009` = 132 px |
| POCSAG | t1 | message | 10,95 460x140 | Jost 24 | 200 characters in 4 lines |
| M17 | t0 | caller | 90,77 380x39 | Roboto Mono 32 | `N VA3ABCDEF` = 165 px |
| M17 | t1 | destination | 200,43 270x27 | Roboto Mono 24 | `M17-USA A` = 99 px |
| M17 | t2 | RSSI | 8,162 136x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| M17 | t3 | BER | 154,162 100x28 | Roboto Mono 24 | `12.5%` = 55 px |
| M17 | t200 | country | 90,118 380x19 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |

## Fields whose text runs when it is too long

Up to `Surely fits` characters it stands still whatever it says.  Above that it runs in
Roboto Mono (count); in Jost only if the width that the panel adds up is more than the
box (width).  The room is what the field takes.  The other fields cannot get too long, see `FIXED` in fb2_scroll.py.

| Page | Field | Shows | Surely fits | Rule | Room, characters |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 11 | width | 30 |
| MMDVM | t1 | status | 20 | width | 35 |
| MMDVM | t3 | IP address | 12 | width | 35 |
| MMDVM | t4 | owner call | 10 | width | 12 |
| MMDVM | t5 | owner DMR ID | 8 | width | 12 |
| MMDVM | t30 | RX frequency | 14 | count | 15 |
| MMDVM | t31 | location | 12 | width | 64 |
| MMDVM | t32 | TX frequency | 14 | count | 15 |
| DMR | t0 | TS1 caller | 23 | count | 35 |
| DMR | t1 | TS1 destination | 13 | count | 16 |
| DMR | t2 | TS2 caller | 23 | count | 35 |
| DMR | t3 | TS2 destination | 13 | count | 16 |
| DMR | t8 | TS1 talker alias | 25 | width | 40 |
| DMR | t9 | TS2 talker alias | 25 | width | 40 |
| DMR | t10 | TS1 talkgroup name | 14 | width | 48 |
| DMR | t11 | TS2 talkgroup name | 14 | width | 48 |
| DStar | t0 | caller MY1/MY2 | 25 | count | 35 |
| DStar | t2 | via reflector | 19 | count | 20 |
| YSF | t0 | caller | 25 | count | 35 |
| YSF | t2 | origin | 19 | count | 20 |
| P25 | t0 | caller | 25 | count | 35 |
| NXDN | t0 | caller | 25 | count | 35 |
| M17 | t0 | caller | 25 | count | 35 |

## Lettering left out because it would be too small to read

- MMDVM: MULTI MODE DIGITAL VOICE MODEM
- MMDVM: TIER II
- MMDVM: ICOM DV
- MMDVM: C4FM
- MMDVM: PHASE 1
- MMDVM: 6.25 kHz
- MMDVM: DAPNET
- MMDVM: OPEN
- DMR: MULTI MODE DIGITAL VOICE MODEM
- DStar: MULTI MODE DIGITAL VOICE MODEM
- DStar: TIER II
- DStar: ICOM DV
- DStar: C4FM
- DStar: PHASE 1
- DStar: 6.25 kHz
- DStar: DAPNET
- DStar: OPEN
- YSF: MULTI MODE DIGITAL VOICE MODEM
- YSF: TIER II
- YSF: ICOM DV
- YSF: C4FM
- YSF: PHASE 1
- YSF: 6.25 kHz
- YSF: DAPNET
- YSF: OPEN
- P25: MULTI MODE DIGITAL VOICE MODEM
- P25: TIER II
- P25: ICOM DV
- P25: C4FM
- P25: PHASE 1
- P25: 6.25 kHz
- P25: DAPNET
- P25: OPEN
- NXDN: MULTI MODE DIGITAL VOICE MODEM
- NXDN: TIER II
- NXDN: ICOM DV
- NXDN: C4FM
- NXDN: PHASE 1
- NXDN: 6.25 kHz
- NXDN: DAPNET
- NXDN: OPEN
- POCSAG: MULTI MODE DIGITAL VOICE MODEM
- M17: MULTI MODE DIGITAL VOICE MODEM
- M17: TIER II
- M17: ICOM DV
- M17: C4FM
- M17: PHASE 1
- M17: 6.25 kHz
- M17: DAPNET
- M17: OPEN
- Info: MULTI MODE DIGITAL VOICE MODEM
- WPSD: MULTI MODE DIGITAL VOICE MODEM
