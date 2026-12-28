# fb1-3.2: live fields on the 400x240 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 242,53 154x22 | Jost 16 | `VA3ABCD/302123401` = 123 px |
| MMDVM | t1 | status | 7,53 150x22 | Jost 16 | `MMDVM STOPPED` = 101 px |
| MMDVM | t2 | date and time | 270,5 123x15 | Jost 14 | `12/17/2026 01:45:22 PM` = 111 px |
| MMDVM | t3 | IP address | 75,167 170x19 | Jost 16 | `wlan0:192.168.100.200` = 127 px |
| MMDVM | t4 | owner call | 120,2 142x21 | Jost 24 | `VA3ABCDEFG` = 113 px |
| MMDVM | t5 | owner DMR ID | 307,37 60x13 | Jost 14 | `302123401` = 48 px |
| MMDVM | t20 | CPU temperature | 322,145 71x19 | Jost 20 | `107.6 °F` = 48 px |
| MMDVM | t21 | CPU clock | 322,167 71x19 | Jost 16 | `2400 MHz` = 58 px |
| MMDVM | t22 | load average | 75,190 170x19 | Jost 16 | `10.42 10.37 10.21` = 101 px |
| MMDVM | t23 | disk free | 322,190 71x19 | Jost 16 | `117.6 GB` = 50 px |
| MMDVM | t30 | RX frequency | 7,76 128x23 | Roboto Mono 24 | `439.987500` = 110 px; `1296.000000`: fits |
| MMDVM | t31 | location | 75,145 170x19 | Jost 16 | `Grand Rapids, Michigan` = 127 px; `Rancho Santa Margarita, California`: cut after 30 of 34 |
| MMDVM | t32 | TX frequency | 242,76 128x23 | Roboto Mono 24 | `439.987500` = 110 px; `1296.000000`: fits |
| DMR | t0 | TS1 caller | 73,58 251x25 | Roboto Mono 24 | `1 N VA3ABCDEFGHJ` = 176 px |
| DMR | t1 | TS1 destination | 48,102 94x18 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t2 | TS2 caller | 73,147 251x26 | Roboto Mono 24 | `2 N VA3ABCDEFGHJ` = 176 px |
| DMR | t3 | TS2 destination | 48,191 94x18 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t4 | TS1 RSSI | 329,71 64x18 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t5 | TS2 RSSI | 329,161 64x17 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t6 | TS1 BER | 329,103 64x17 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t7 | TS2 BER | 329,192 64x17 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t8 | TS2 talker alias | 73,173 251x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 73,84 251x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 145,102 179x18 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t11 | TS2 talkgroup name | 145,191 179x18 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: fits |
| DMR | t200 | TS1 country | 125,38 233x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DMR | t202 | TS2 country | 125,128 233x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DStar | t0 | caller MY1/MY2 | 75,59 318x38 | Roboto Mono 32 | `N N0CALL  /ID51` = 225 px |
| DStar | t1 | UR call | 8,136 222x28 | Roboto Mono 24 | `VA3ABCDE` = 88 px |
| DStar | t2 | via reflector | 8,181 222x28 | Roboto Mono 24 | `via REF030 C` = 132 px |
| DStar | t3 | RSSI | 245,136 147x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| DStar | t4 | BER | 245,181 147x28 | Roboto Mono 24 | `12.5%` = 55 px |
| DStar | t200 | country | 125,37 233x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| YSF | t0 | caller | 75,59 318x38 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| YSF | t1 | destination DG-ID | 8,136 222x28 | Roboto Mono 24 | `DG-ID 127` = 99 px |
| YSF | t2 | origin | 8,181 222x28 | Roboto Mono 24 | `at AMERICALINK` = 154 px |
| YSF | t3 | RSSI | 245,136 147x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| YSF | t4 | BER | 245,181 147x28 | Roboto Mono 24 | `12.5%` = 55 px |
| YSF | t200 | country | 125,37 233x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| P25 | t0 | caller | 75,59 318x38 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| P25 | t1 | destination | 8,136 222x28 | Roboto Mono 24 | `TG1234567` = 99 px |
| P25 | t2 | RSSI | 245,136 147x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| P25 | t3 | BER | 245,181 147x28 | Roboto Mono 24 | `12.5%` = 55 px |
| P25 | t200 | country | 125,37 233x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| NXDN | t0 | caller | 75,59 318x38 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| NXDN | t1 | destination | 8,136 222x28 | Roboto Mono 24 | `TG65000` = 77 px |
| NXDN | t2 | RSSI | 245,136 147x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| NXDN | t3 | BER | 245,181 147x28 | Roboto Mono 24 | `12.5%` = 55 px |
| NXDN | t200 | country | 125,37 233x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| POCSAG | t0 | RIC | 80,40 283x30 | Roboto Mono 32 | `RIC: 2504009` = 180 px |
| POCSAG | t1 | message | 8,94 384x114 | Jost 16 | 200 characters in 3 lines |
| M17 | t0 | caller | 75,59 318x38 | Roboto Mono 32 | `N VA3ABCDEF` = 165 px |
| M17 | t1 | destination | 8,136 222x28 | Roboto Mono 24 | `M17-USA A` = 99 px |
| M17 | t2 | RSSI | 245,136 147x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| M17 | t3 | BER | 245,181 147x28 | Roboto Mono 24 | `12.5%` = 55 px |
| M17 | t200 | country | 125,37 233x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |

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
