# fb1-5.0: live fields on the 800x480 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 483,105 309x45 | Jost 40 | `VA3ABCD/302123401` = 302 px |
| MMDVM | t1 | status | 13,105 300x45 | Jost 40 | `MMDVM STOPPED` = 245 px |
| MMDVM | t2 | date and time | 540,9 247x30 | Jost 24 | `12/17/2026 01:45:22 PM` = 209 px |
| MMDVM | t3 | IP address | 150,335 340x37 | Jost 32 | `wlan0:192.168.100.200` = 247 px |
| MMDVM | t4 | owner call | 240,5 283x42 | Jost 40 | `VA3ABCDEFG` = 187 px |
| MMDVM | t5 | owner DMR ID | 613,74 120x27 | Jost 24 | `302123401` = 91 px |
| MMDVM | t20 | CPU temperature | 643,290 144x37 | Jost 36 | `107.6 °F` = 86 px |
| MMDVM | t21 | CPU clock | 643,335 144x37 | Jost 32 | `2400 MHz` = 111 px |
| MMDVM | t22 | load average | 150,380 340x37 | Jost 32 | `10.42 10.37 10.21` = 190 px |
| MMDVM | t23 | disk free | 643,380 144x37 | Jost 32 | `117.6 GB` = 95 px |
| MMDVM | t30 | RX frequency | 13,152 257x46 | Roboto Mono 40 | `439.987500` = 180 px; `1296.000000`: fits |
| MMDVM | t31 | location | 150,290 340x37 | Jost 32 | `Grand Rapids, Michigan` = 246 px; `Rancho Santa Margarita, California`: cut after 31 of 34 |
| MMDVM | t32 | TX frequency | 483,152 257x46 | Roboto Mono 40 | `439.987500` = 180 px; `1296.000000`: fits |
| DMR | t0 | TS1 caller | 147,116 501x51 | Roboto Mono 40 | `1 N VA3ABCDEFGHJ` = 288 px |
| DMR | t1 | TS1 destination | 97,204 186x36 | Roboto Mono 32 | `TG3112345` = 135 px |
| DMR | t2 | TS2 caller | 147,294 501x51 | Roboto Mono 40 | `2 N VA3ABCDEFGHJ` = 288 px |
| DMR | t3 | TS2 destination | 97,383 186x36 | Roboto Mono 32 | `TG3112345` = 135 px |
| DMR | t4 | TS1 RSSI | 658,143 129x34 | Roboto Mono 32 | `-101dBm` = 105 px |
| DMR | t5 | TS2 RSSI | 658,321 129x35 | Roboto Mono 32 | `-101dBm` = 105 px |
| DMR | t6 | TS1 BER | 658,206 129x34 | Roboto Mono 32 | `12.5%` = 75 px |
| DMR | t7 | TS2 BER | 658,384 129x35 | Roboto Mono 32 | `12.5%` = 75 px |
| DMR | t8 | TS2 talker alias | 147,347 501x36 | Jost 32 | `N VA3ABCD Jonathan Smith Ohio` = 345 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 147,168 501x36 | Jost 32 | `N VA3ABCD Jonathan Smith Ohio` = 345 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 290,204 358x36 | Jost 32 | `North America Regional` = 245 px; `Pacific Northwest Digital Net`: fits |
| DMR | t11 | TS2 talkgroup name | 290,383 358x36 | Jost 32 | `North America Regional` = 245 px; `Pacific Northwest Digital Net`: fits |
| DMR | t200 | TS1 country | 250,77 467x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| DMR | t202 | TS2 country | 250,255 467x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| DStar | t0 | caller MY1/MY2 | 150,119 637x75 | Roboto Mono 72 | `N N0CALL  /ID51` = 495 px |
| DStar | t1 | UR call | 17,272 443x55 | Roboto Mono 40 | `VA3ABCDE` = 144 px |
| DStar | t2 | via reflector | 17,362 443x55 | Roboto Mono 40 | `via REF030 C` = 216 px |
| DStar | t3 | RSSI | 490,272 293x55 | Roboto Mono 40 | `-101dBm` = 126 px |
| DStar | t4 | BER | 490,362 293x55 | Roboto Mono 40 | `12.5%` = 90 px |
| DStar | t200 | country | 250,74 467x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| YSF | t0 | caller | 150,119 637x75 | Roboto Mono 72 | `N VA3ABCDEFG` = 396 px |
| YSF | t1 | destination DG-ID | 17,272 443x55 | Roboto Mono 40 | `DG-ID 127` = 162 px |
| YSF | t2 | origin | 17,362 443x55 | Roboto Mono 40 | `at AMERICALINK` = 252 px |
| YSF | t3 | RSSI | 490,272 293x55 | Roboto Mono 40 | `-101dBm` = 126 px |
| YSF | t4 | BER | 490,362 293x55 | Roboto Mono 40 | `12.5%` = 90 px |
| YSF | t200 | country | 250,74 467x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| P25 | t0 | caller | 150,119 637x75 | Roboto Mono 72 | `N VA3ABCDEFG` = 396 px |
| P25 | t1 | destination | 17,272 443x55 | Roboto Mono 40 | `TG1234567` = 162 px |
| P25 | t2 | RSSI | 490,272 293x55 | Roboto Mono 40 | `-101dBm` = 126 px |
| P25 | t3 | BER | 490,362 293x55 | Roboto Mono 40 | `12.5%` = 90 px |
| P25 | t200 | country | 250,74 467x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| NXDN | t0 | caller | 150,119 637x75 | Roboto Mono 72 | `N VA3ABCDEFG` = 396 px |
| NXDN | t1 | destination | 17,272 443x55 | Roboto Mono 40 | `TG65000` = 126 px |
| NXDN | t2 | RSSI | 490,272 293x55 | Roboto Mono 40 | `-101dBm` = 126 px |
| NXDN | t3 | BER | 490,362 293x55 | Roboto Mono 40 | `12.5%` = 90 px |
| NXDN | t200 | country | 250,74 467x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| POCSAG | t0 | RIC | 160,80 567x60 | Roboto Mono 60 | `RIC: 2504009` = 324 px |
| POCSAG | t1 | message | 17,188 766x228 | Jost 40 | 200 characters in 4 lines |
| M17 | t0 | caller | 150,119 637x75 | Roboto Mono 72 | `N VA3ABCDEF` = 363 px |
| M17 | t1 | destination | 17,272 443x55 | Roboto Mono 40 | `M17-USA A` = 162 px |
| M17 | t2 | RSSI | 490,272 293x55 | Roboto Mono 40 | `-101dBm` = 126 px |
| M17 | t3 | BER | 490,362 293x55 | Roboto Mono 40 | `12.5%` = 90 px |
| M17 | t200 | country | 250,74 467x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |

## Lettering left out because it would be too small to read

None.
