# fb1-4.3: live fields on the 480x272 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 290,60 185x25 | Jost 24 | `VA3ABCD/302123401` = 182 px |
| MMDVM | t1 | status | 8,60 180x25 | Jost 24 | `MMDVM STOPPED` = 145 px |
| MMDVM | t2 | date and time | 324,5 148x17 | Jost 16 | `12/17/2026 01:45:22 PM` = 143 px |
| MMDVM | t3 | IP address | 90,190 204x21 | Jost 16 | `wlan0:192.168.100.200` = 127 px |
| MMDVM | t4 | owner call | 144,3 170x23 | Jost 24 | `VA3ABCDEFG` = 113 px |
| MMDVM | t5 | owner DMR ID | 368,42 72x15 | Jost 16 | `302123401` = 62 px |
| MMDVM | t20 | CPU temperature | 386,164 86x21 | Jost 20 | `107.6 °F` = 48 px |
| MMDVM | t21 | CPU clock | 386,190 86x21 | Jost 16 | `2400 MHz` = 58 px |
| MMDVM | t22 | load average | 90,215 204x21 | Jost 16 | `10.42 10.37 10.21` = 101 px |
| MMDVM | t23 | disk free | 386,215 86x21 | Jost 16 | `117.6 GB` = 50 px |
| MMDVM | t30 | RX frequency | 8,86 154x26 | Roboto Mono 24 | `439.987500` = 110 px; `1296.000000`: fits |
| MMDVM | t31 | location | 90,164 204x21 | Jost 16 | `Grand Rapids, Michigan` = 127 px; `Rancho Santa Margarita, California`: fits |
| MMDVM | t32 | TX frequency | 290,86 154x26 | Roboto Mono 24 | `439.987500` = 110 px; `1296.000000`: fits |
| DMR | t0 | TS1 caller | 88,65 301x29 | Roboto Mono 24 | `1 N VA3ABCDEFGHJ` = 176 px |
| DMR | t1 | TS1 destination | 58,116 112x20 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t2 | TS2 caller | 88,167 301x29 | Roboto Mono 24 | `2 N VA3ABCDEFGHJ` = 176 px |
| DMR | t3 | TS2 destination | 58,217 112x20 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t4 | TS1 RSSI | 395,81 77x19 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t5 | TS2 RSSI | 395,182 77x19 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t6 | TS1 BER | 395,116 77x20 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t7 | TS2 BER | 395,218 77x19 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t8 | TS2 talker alias | 88,196 301x21 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 88,95 301x21 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 174,116 215x20 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t11 | TS2 talkgroup name | 174,217 215x20 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t200 | TS1 country | 150,43 280x19 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DMR | t202 | TS2 country | 150,145 280x18 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DStar | t0 | caller MY1/MY2 | 90,67 382x43 | Roboto Mono 40 | `N N0CALL  /ID51` = 270 px |
| DStar | t1 | UR call | 10,154 266x31 | Roboto Mono 32 | `VA3ABCDE` = 120 px |
| DStar | t2 | via reflector | 10,205 266x31 | Roboto Mono 32 | `via REF030 C` = 180 px |
| DStar | t3 | RSSI | 294,154 176x31 | Roboto Mono 32 | `-101dBm` = 105 px |
| DStar | t4 | BER | 294,205 176x31 | Roboto Mono 32 | `12.5%` = 75 px |
| DStar | t200 | country | 150,42 280x18 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| YSF | t0 | caller | 90,67 382x43 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| YSF | t1 | destination DG-ID | 10,154 266x31 | Roboto Mono 32 | `DG-ID 127` = 135 px |
| YSF | t2 | origin | 10,205 266x31 | Roboto Mono 32 | `at AMERICALINK` = 210 px |
| YSF | t3 | RSSI | 294,154 176x31 | Roboto Mono 32 | `-101dBm` = 105 px |
| YSF | t4 | BER | 294,205 176x31 | Roboto Mono 32 | `12.5%` = 75 px |
| YSF | t200 | country | 150,42 280x18 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| P25 | t0 | caller | 90,67 382x43 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| P25 | t1 | destination | 10,154 266x31 | Roboto Mono 32 | `TG1234567` = 135 px |
| P25 | t2 | RSSI | 294,154 176x31 | Roboto Mono 32 | `-101dBm` = 105 px |
| P25 | t3 | BER | 294,205 176x31 | Roboto Mono 32 | `12.5%` = 75 px |
| P25 | t200 | country | 150,42 280x18 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| NXDN | t0 | caller | 90,67 382x43 | Roboto Mono 40 | `N VA3ABCDEFG` = 216 px |
| NXDN | t1 | destination | 10,154 266x31 | Roboto Mono 32 | `TG65000` = 105 px |
| NXDN | t2 | RSSI | 294,154 176x31 | Roboto Mono 32 | `-101dBm` = 105 px |
| NXDN | t3 | BER | 294,205 176x31 | Roboto Mono 32 | `12.5%` = 75 px |
| NXDN | t200 | country | 150,42 280x18 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| POCSAG | t0 | RIC | 96,45 340x34 | Roboto Mono 32 | `RIC: 2504009` = 180 px |
| POCSAG | t1 | message | 10,106 460x129 | Jost 24 | 200 characters in 4 lines |
| M17 | t0 | caller | 90,67 382x43 | Roboto Mono 40 | `N VA3ABCDEF` = 198 px |
| M17 | t1 | destination | 10,154 266x31 | Roboto Mono 32 | `M17-USA A` = 135 px |
| M17 | t2 | RSSI | 294,154 176x31 | Roboto Mono 32 | `-101dBm` = 105 px |
| M17 | t3 | BER | 294,205 176x31 | Roboto Mono 32 | `12.5%` = 75 px |
| M17 | t200 | country | 150,42 280x18 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |

## Lettering left out because it would be too small to read

- MMDVM: MULTI MODE DIGITAL VOICE MODEM
- DMR: MULTI MODE DIGITAL VOICE MODEM
- DStar: MULTI MODE DIGITAL VOICE MODEM
- YSF: MULTI MODE DIGITAL VOICE MODEM
- P25: MULTI MODE DIGITAL VOICE MODEM
- NXDN: MULTI MODE DIGITAL VOICE MODEM
- POCSAG: MULTI MODE DIGITAL VOICE MODEM
- M17: MULTI MODE DIGITAL VOICE MODEM
- Info: MULTI MODE DIGITAL VOICE MODEM
- WPSD: MULTI MODE DIGITAL VOICE MODEM
