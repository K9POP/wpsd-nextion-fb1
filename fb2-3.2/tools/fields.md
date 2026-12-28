# fb2-3.2: live fields on the 400x240 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 282,215 115x13 | Jost 14 | `VA3ABCD/302123401` = 95 px |
| MMDVM | t1 | status | 63,192 207x17 | Jost 16 | `MMDVM STOPPED` = 101 px |
| MMDVM | t2 | date and time | 270,5 123x15 | Jost 14 | `12/17/2026 01:45:22 PM` = 111 px |
| MMDVM | t3 | IP address | 72,125 121x15 | Jost 14 | `wlan0:192.168.100.200` = 102 px |
| MMDVM | t4 | owner call | 120,2 142x21 | Jost 24 | `VA3ABCDEFG` = 113 px |
| MMDVM | t5 | owner DMR ID | 313,192 80x17 | Jost 16 | `302123401` = 62 px |
| MMDVM | t20 | CPU temperature | 72,141 53x15 | Jost 14 | `107.6 °F` = 35 px |
| MMDVM | t21 | CPU clock | 127,141 66x15 | Jost 16 | `2400 MHz` = 58 px |
| MMDVM | t22 | load average | 72,157 121x15 | Jost 16 | `10.42 10.37 10.21` = 101 px |
| MMDVM | t23 | disk free | 72,173 121x15 | Jost 16 | `117.6 GB` = 50 px |
| MMDVM | t30 | RX frequency | 8,54 184x34 | Roboto Mono 32 | `439.987500` = 150 px; `1296.000000`: fits |
| MMDVM | t31 | location | 72,110 121x15 | Jost 14 | `Grand Rapids, Michigan` = 105 px; `Rancho Santa Margarita, California`: cut after 28 of 34 |
| MMDVM | t32 | TX frequency | 208,54 184x34 | Roboto Mono 32 | `439.987500` = 150 px; `1296.000000`: fits |
| DMR | t0 | TS1 caller | 73,86 212x29 | Roboto Mono 24 | `1 N VA3ABCDEFGHJ` = 176 px |
| DMR | t1 | TS1 destination | 108,38 121x24 | Roboto Mono 24 | `TG3112345` = 99 px |
| DMR | t2 | TS2 caller | 73,160 212x28 | Roboto Mono 24 | `2 N VA3ABCDEFGHJ` = 176 px |
| DMR | t3 | TS2 destination | 268,38 121x24 | Roboto Mono 24 | `TG3112345` = 99 px |
| DMR | t4 | TS1 RSSI | 318,92 77x18 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t5 | TS2 RSSI | 318,165 77x18 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t6 | TS1 BER | 349,116 46x18 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t7 | TS2 BER | 349,189 46x18 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t8 | TS2 talker alias | 73,189 250x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 73,116 250x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 87,68 143x15 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: cut after 26 of 29 |
| DMR | t11 | TS2 talkgroup name | 87,142 143x15 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: cut after 26 of 29 |
| DMR | t200 | TS1 country | 235,68 157x15 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DMR | t202 | TS2 country | 235,142 157x15 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DStar | t0 | caller MY1/MY2 | 75,68 317x34 | Roboto Mono 32 | `N N0CALL  /ID51` = 225 px |
| DStar | t1 | UR call | 167,38 225x24 | Roboto Mono 24 | `VA3ABCDE` = 88 px |
| DStar | t2 | via reflector | 220,143 176x25 | Roboto Mono 24 | `via REF030 C` = 132 px |
| DStar | t3 | RSSI | 7,143 113x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| DStar | t4 | BER | 128,143 84x25 | Roboto Mono 24 | `12.5%` = 55 px |
| DStar | t200 | country | 75,104 317x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| YSF | t0 | caller | 75,68 317x34 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| YSF | t1 | destination DG-ID | 167,38 225x24 | Roboto Mono 24 | `DG-ID 127` = 99 px |
| YSF | t2 | origin | 220,143 176x25 | Roboto Mono 24 | `at AMERICALINK` = 154 px |
| YSF | t3 | RSSI | 7,143 113x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| YSF | t4 | BER | 128,143 84x25 | Roboto Mono 24 | `12.5%` = 55 px |
| YSF | t200 | country | 75,104 317x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| P25 | t0 | caller | 75,68 317x34 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| P25 | t1 | destination | 167,38 225x24 | Roboto Mono 24 | `TG1234567` = 99 px |
| P25 | t2 | RSSI | 7,143 113x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| P25 | t3 | BER | 128,143 84x25 | Roboto Mono 24 | `12.5%` = 55 px |
| P25 | t200 | country | 75,104 317x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| NXDN | t0 | caller | 75,68 317x34 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| NXDN | t1 | destination | 167,38 225x24 | Roboto Mono 24 | `TG65000` = 77 px |
| NXDN | t2 | RSSI | 7,143 113x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| NXDN | t3 | BER | 128,143 84x25 | Roboto Mono 24 | `12.5%` = 55 px |
| NXDN | t200 | country | 75,104 317x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| POCSAG | t0 | RIC | 113,38 279x24 | Roboto Mono 24 | `RIC: 2504009` = 132 px |
| POCSAG | t1 | message | 8,84 384x123 | Jost 16 | 200 characters in 3 lines |
| M17 | t0 | caller | 75,68 317x34 | Roboto Mono 32 | `N VA3ABCDEF` = 165 px |
| M17 | t1 | destination | 167,38 225x24 | Roboto Mono 24 | `M17-USA A` = 99 px |
| M17 | t2 | RSSI | 7,143 113x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| M17 | t3 | BER | 128,143 84x25 | Roboto Mono 24 | `12.5%` = 55 px |
| M17 | t200 | country | 75,104 317x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |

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
- DMR: MODE:
- DStar: MULTI MODE DIGITAL VOICE MODEM
- DStar: MODE:
- DStar: TIER II
- DStar: ICOM DV
- DStar: C4FM
- DStar: PHASE 1
- DStar: 6.25 kHz
- DStar: DAPNET
- DStar: OPEN
- YSF: MULTI MODE DIGITAL VOICE MODEM
- YSF: MODE:
- YSF: TIER II
- YSF: ICOM DV
- YSF: C4FM
- YSF: PHASE 1
- YSF: 6.25 kHz
- YSF: DAPNET
- YSF: OPEN
- P25: MULTI MODE DIGITAL VOICE MODEM
- P25: MODE:
- P25: TIER II
- P25: ICOM DV
- P25: C4FM
- P25: PHASE 1
- P25: 6.25 kHz
- P25: DAPNET
- P25: OPEN
- NXDN: MULTI MODE DIGITAL VOICE MODEM
- NXDN: MODE:
- NXDN: TIER II
- NXDN: ICOM DV
- NXDN: C4FM
- NXDN: PHASE 1
- NXDN: 6.25 kHz
- NXDN: DAPNET
- NXDN: OPEN
- POCSAG: MULTI MODE DIGITAL VOICE MODEM
- POCSAG: MODE:
- M17: MULTI MODE DIGITAL VOICE MODEM
- M17: MODE:
- M17: TIER II
- M17: ICOM DV
- M17: C4FM
- M17: PHASE 1
- M17: 6.25 kHz
- M17: DAPNET
- M17: OPEN
- Info: MULTI MODE DIGITAL VOICE MODEM
- WPSD: MULTI MODE DIGITAL VOICE MODEM
