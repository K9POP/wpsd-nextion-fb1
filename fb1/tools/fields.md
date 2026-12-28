# fb1: live fields on the 480x320 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 290,70 185x30 | Jost 24 | `VA3ABCD/302123401` = 182 px |
| MMDVM | t1 | status | 8,70 180x30 | Jost 24 | `MMDVM STOPPED` = 145 px |
| MMDVM | t2 | date and time | 324,6 148x20 | Jost 16 | `12/17/2026 01:45:22 PM` = 143 px |
| MMDVM | t3 | IP address | 90,223 204x25 | Jost 24 | `wlan0:192.168.100.200` = 192 px |
| MMDVM | t4 | owner call | 144,3 170x28 | Jost 32 | `VA3ABCDEFG` = 149 px |
| MMDVM | t5 | owner DMR ID | 368,49 72x18 | Jost 16 | `302123401` = 62 px |
| MMDVM | t20 | CPU temperature | 386,193 86x25 | Jost 28 | `107.6 °F` = 69 px |
| MMDVM | t21 | CPU clock | 386,223 86x25 | Jost 24 | `2400 MHz` = 85 px |
| MMDVM | t22 | load average | 90,253 204x25 | Jost 24 | `10.42 10.37 10.21` = 146 px |
| MMDVM | t23 | disk free | 386,253 86x25 | Jost 24 | `117.6 GB` = 72 px |
| MMDVM | t30 | RX frequency | 8,101 154x31 | Roboto Mono 32 | `439.987500` = 150 px; `1296.000000`: cut after 10 of 11 |
| MMDVM | t31 | location | 90,193 204x25 | Jost 24 | `Grand Rapids, Michigan` = 185 px; `Rancho Santa Margarita, California`: cut after 24 of 34 |
| MMDVM | t32 | TX frequency | 290,101 154x31 | Roboto Mono 32 | `439.987500` = 150 px; `1296.000000`: cut after 10 of 11 |
| DMR | t0 | TS1 caller | 88,77 301x34 | Roboto Mono 32 | `1 N VA3ABCDEFGHJ` = 240 px |
| DMR | t1 | TS1 destination | 58,136 112x24 | Roboto Mono 24 | `TG3112345` = 99 px |
| DMR | t2 | TS2 caller | 88,196 301x34 | Roboto Mono 32 | `2 N VA3ABCDEFGHJ` = 240 px |
| DMR | t3 | TS2 destination | 58,255 112x24 | Roboto Mono 24 | `TG3112345` = 99 px |
| DMR | t4 | TS1 RSSI | 395,95 77x23 | Roboto Mono 24 | `-101dBm` = 77 px |
| DMR | t5 | TS2 RSSI | 395,214 77x23 | Roboto Mono 24 | `-101dBm` = 77 px |
| DMR | t6 | TS1 BER | 395,137 77x23 | Roboto Mono 24 | `12.5%` = 55 px |
| DMR | t7 | TS2 BER | 395,256 77x23 | Roboto Mono 24 | `12.5%` = 55 px |
| DMR | t8 | TS2 talker alias | 88,231 301x24 | Jost 24 | `N VA3ABCD Jonathan Smith Ohio` = 258 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 88,112 301x24 | Jost 24 | `N VA3ABCD Jonathan Smith Ohio` = 258 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 174,136 215x24 | Jost 24 | `North America Regional` = 184 px; `Pacific Northwest Digital Net`: cut after 27 of 29 |
| DMR | t11 | TS2 talkgroup name | 174,255 215x24 | Jost 24 | `North America Regional` = 184 px; `Pacific Northwest Digital Net`: cut after 27 of 29 |
| DMR | t200 | TS1 country | 150,51 280x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| DMR | t202 | TS2 country | 150,170 280x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| DStar | t0 | caller MY1/MY2 | 90,79 382x50 | Roboto Mono 40 | `N N0CALL  /ID51` = 270 px |
| DStar | t1 | UR call | 10,181 266x37 | Roboto Mono 32 | `VA3ABCDE` = 120 px |
| DStar | t2 | via reflector | 10,241 266x37 | Roboto Mono 32 | `via REF030 C` = 180 px |
| DStar | t3 | RSSI | 294,181 176x37 | Roboto Mono 32 | `-101dBm` = 105 px |
| DStar | t4 | BER | 294,241 176x37 | Roboto Mono 32 | `12.5%` = 75 px |
| DStar | t200 | country | 150,49 280x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| YSF | t0 | caller | 90,79 382x50 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| YSF | t1 | destination DG-ID | 10,181 266x37 | Roboto Mono 32 | `DG-ID 127` = 135 px |
| YSF | t2 | origin | 10,241 266x37 | Roboto Mono 32 | `at AMERICALINK` = 210 px |
| YSF | t3 | RSSI | 294,181 176x37 | Roboto Mono 32 | `-101dBm` = 105 px |
| YSF | t4 | BER | 294,241 176x37 | Roboto Mono 32 | `12.5%` = 75 px |
| YSF | t200 | country | 150,49 280x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| P25 | t0 | caller | 90,79 382x50 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| P25 | t1 | destination | 10,181 266x37 | Roboto Mono 32 | `TG1234567` = 135 px |
| P25 | t2 | RSSI | 294,181 176x37 | Roboto Mono 32 | `-101dBm` = 105 px |
| P25 | t3 | BER | 294,241 176x37 | Roboto Mono 32 | `12.5%` = 75 px |
| P25 | t200 | country | 150,49 280x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| NXDN | t0 | caller | 90,79 382x50 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| NXDN | t1 | destination | 10,181 266x37 | Roboto Mono 32 | `TG65000` = 105 px |
| NXDN | t2 | RSSI | 294,181 176x37 | Roboto Mono 32 | `-101dBm` = 105 px |
| NXDN | t3 | BER | 294,241 176x37 | Roboto Mono 32 | `12.5%` = 75 px |
| NXDN | t200 | country | 150,49 280x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |
| POCSAG | t0 | RIC | 96,53 340x40 | Roboto Mono 40 | `RIC: 2504009` = 216 px |
| POCSAG | t1 | message | 10,125 460x152 | Jost 24 | 200 characters in 4 lines |
| M17 | t0 | caller | 90,79 382x50 | Roboto Mono 40 | `N VA3ABCDEF` = 198 px |
| M17 | t1 | destination | 10,181 266x37 | Roboto Mono 32 | `M17-USA A` = 135 px |
| M17 | t2 | RSSI | 294,181 176x37 | Roboto Mono 32 | `-101dBm` = 105 px |
| M17 | t3 | BER | 294,241 176x37 | Roboto Mono 32 | `12.5%` = 75 px |
| M17 | t200 | country | 150,49 280x22 | Jost 24 | `St VINCENT/GRENADINES` = 212 px |

## Lettering left out because it would be too small to read

None.
