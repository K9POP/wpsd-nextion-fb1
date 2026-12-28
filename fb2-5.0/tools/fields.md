# fb2-5.0: live fields on the 800x480 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 563,429 230x27 | Jost 24 | `VA3ABCD/302123401` = 182 px |
| MMDVM | t1 | status | 127,385 413x33 | Jost 32 | `MMDVM STOPPED` = 194 px |
| MMDVM | t2 | date and time | 540,9 247x30 | Jost 24 | `12/17/2026 01:45:22 PM` = 209 px |
| MMDVM | t3 | IP address | 143,251 244x30 | Jost 24 | `wlan0:192.168.100.200` = 192 px |
| MMDVM | t4 | owner call | 240,5 283x42 | Jost 40 | `VA3ABCDEFG` = 187 px |
| MMDVM | t5 | owner DMR ID | 627,385 160x33 | Jost 32 | `302123401` = 119 px |
| MMDVM | t20 | CPU temperature | 143,282 107x30 | Jost 28 | `107.6 °F` = 69 px |
| MMDVM | t21 | CPU clock | 253,282 134x30 | Jost 24 | `2400 MHz` = 85 px |
| MMDVM | t22 | load average | 143,314 244x30 | Jost 24 | `10.42 10.37 10.21` = 146 px |
| MMDVM | t23 | disk free | 143,345 244x30 | Jost 24 | `117.6 GB` = 72 px |
| MMDVM | t30 | RX frequency | 17,108 366x68 | Roboto Mono 64 | `439.987500` = 290 px; `1296.000000`: fits |
| MMDVM | t31 | location | 143,219 244x30 | Jost 24 | `Grand Rapids, Michigan` = 185 px; `Rancho Santa Margarita, California`: cut after 30 of 34 |
| MMDVM | t32 | TX frequency | 417,108 366x68 | Roboto Mono 64 | `439.987500` = 290 px; `1296.000000`: fits |
| DMR | t0 | TS1 caller | 147,173 423x57 | Roboto Mono 40 | `1 N VA3ABCDEFGHJ` = 288 px |
| DMR | t1 | TS1 destination | 215,75 243x48 | Roboto Mono 40 | `TG3112345` = 162 px |
| DMR | t2 | TS2 caller | 147,320 423x57 | Roboto Mono 40 | `2 N VA3ABCDEFGHJ` = 288 px |
| DMR | t3 | TS2 destination | 535,75 243x48 | Roboto Mono 40 | `TG3112345` = 162 px |
| DMR | t4 | TS1 RSSI | 637,183 153x36 | Roboto Mono 32 | `-101dBm` = 105 px |
| DMR | t5 | TS2 RSSI | 637,330 153x36 | Roboto Mono 32 | `-101dBm` = 105 px |
| DMR | t6 | TS1 BER | 698,231 92x36 | Roboto Mono 32 | `12.5%` = 75 px |
| DMR | t7 | TS2 BER | 698,378 92x36 | Roboto Mono 32 | `12.5%` = 75 px |
| DMR | t8 | TS2 talker alias | 147,378 500x36 | Jost 32 | `N VA3ABCD Jonathan Smith Ohio` = 345 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 147,231 500x36 | Jost 32 | `N VA3ABCD Jonathan Smith Ohio` = 345 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 173,137 287x30 | Jost 24 | `North America Regional` = 184 px; `Pacific Northwest Digital Net`: fits |
| DMR | t11 | TS2 talkgroup name | 173,284 287x30 | Jost 24 | `North America Regional` = 184 px; `Pacific Northwest Digital Net`: fits |
| DMR | t200 | TS1 country | 470,137 313x30 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| DMR | t202 | TS2 country | 470,284 313x30 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| DStar | t0 | caller MY1/MY2 | 150,135 633x69 | Roboto Mono 64 | `N N0CALL  /ID51` = 435 px |
| DStar | t1 | UR call | 333,75 450x48 | Roboto Mono 40 | `VA3ABCDE` = 144 px |
| DStar | t2 | via reflector | 440,285 352x51 | Roboto Mono 40 | `via REF030 C` = 216 px |
| DStar | t3 | RSSI | 13,285 227x51 | Roboto Mono 40 | `-101dBm` = 126 px |
| DStar | t4 | BER | 257,285 166x51 | Roboto Mono 40 | `12.5%` = 90 px |
| DStar | t200 | country | 150,209 633x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| YSF | t0 | caller | 150,135 633x69 | Roboto Mono 64 | `N VA3ABCDEFG` = 348 px |
| YSF | t1 | destination DG-ID | 333,75 450x48 | Roboto Mono 40 | `DG-ID 127` = 162 px |
| YSF | t2 | origin | 440,285 352x51 | Roboto Mono 40 | `at AMERICALINK` = 252 px |
| YSF | t3 | RSSI | 13,285 227x51 | Roboto Mono 40 | `-101dBm` = 126 px |
| YSF | t4 | BER | 257,285 166x51 | Roboto Mono 40 | `12.5%` = 90 px |
| YSF | t200 | country | 150,209 633x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| P25 | t0 | caller | 150,135 633x69 | Roboto Mono 64 | `N VA3ABCDEFG` = 348 px |
| P25 | t1 | destination | 333,75 450x48 | Roboto Mono 40 | `TG1234567` = 162 px |
| P25 | t2 | RSSI | 13,285 227x51 | Roboto Mono 40 | `-101dBm` = 126 px |
| P25 | t3 | BER | 257,285 166x51 | Roboto Mono 40 | `12.5%` = 90 px |
| P25 | t200 | country | 150,209 633x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| NXDN | t0 | caller | 150,135 633x69 | Roboto Mono 64 | `N VA3ABCDEFG` = 348 px |
| NXDN | t1 | destination | 333,75 450x48 | Roboto Mono 40 | `TG65000` = 126 px |
| NXDN | t2 | RSSI | 13,285 227x51 | Roboto Mono 40 | `-101dBm` = 126 px |
| NXDN | t3 | BER | 257,285 166x51 | Roboto Mono 40 | `12.5%` = 90 px |
| NXDN | t200 | country | 150,209 633x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |
| POCSAG | t0 | RIC | 227,75 556x48 | Roboto Mono 40 | `RIC: 2504009` = 216 px |
| POCSAG | t1 | message | 17,168 766x246 | Jost 40 | 200 characters in 4 lines |
| M17 | t0 | caller | 150,135 633x69 | Roboto Mono 64 | `N VA3ABCDEF` = 319 px |
| M17 | t1 | destination | 333,75 450x48 | Roboto Mono 40 | `M17-USA A` = 162 px |
| M17 | t2 | RSSI | 13,285 227x51 | Roboto Mono 40 | `-101dBm` = 126 px |
| M17 | t3 | BER | 257,285 166x51 | Roboto Mono 40 | `12.5%` = 90 px |
| M17 | t200 | country | 150,209 633x33 | Jost 32 | `St VINCENT/GRENADINES` = 281 px |

## Lettering left out because it would be too small to read

None.
