# fb1-2.4: live fields on the 320x240 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 193,53 124x22 | Jost 16 | `VA3ABCD/302123401` = 123 px |
| MMDVM | t1 | status | 5,53 120x22 | Jost 16 | `MMDVM STOPPED` = 101 px |
| MMDVM | t2 | date and time | 216,5 99x15 | Jost 12 | `12/17/2026 01:45:22 PM` = 94 px |
| MMDVM | t3 | IP address | 60,167 136x19 | Jost 16 | `wlan0:192.168.100.200` = 127 px |
| MMDVM | t4 | owner call | 96,2 113x21 | Jost 24 | `VA3ABCDEFG` = 113 px |
| MMDVM | t5 | owner DMR ID | 245,37 48x13 | Jost 14 | `302123401` = 48 px |
| MMDVM | t20 | CPU temperature | 257,145 58x19 | Jost 20 | `107.6 °F` = 48 px |
| MMDVM | t21 | CPU clock | 257,167 58x19 | Jost 16 | `2400 MHz` = 58 px |
| MMDVM | t22 | load average | 60,190 136x19 | Jost 16 | `10.42 10.37 10.21` = 101 px |
| MMDVM | t23 | disk free | 257,190 58x19 | Jost 16 | `117.6 GB` = 50 px |
| MMDVM | t30 | RX frequency | 5,76 103x23 | Roboto Mono 16 | `439.987500` = 70 px; `1296.000000`: fits |
| MMDVM | t31 | location | 60,145 136x19 | Jost 16 | `Grand Rapids, Michigan` = 127 px; `Rancho Santa Margarita, California`: cut after 24 of 34 |
| MMDVM | t32 | TX frequency | 193,76 103x23 | Roboto Mono 16 | `439.987500` = 70 px; `1296.000000`: fits |
| DMR | t0 | TS1 caller | 59,58 200x25 | Roboto Mono 24 | `1 N VA3ABCDEFGHJ` = 176 px |
| DMR | t1 | TS1 destination | 39,102 74x18 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t2 | TS2 caller | 59,147 200x26 | Roboto Mono 24 | `2 N VA3ABCDEFGHJ` = 176 px |
| DMR | t3 | TS2 destination | 39,191 74x18 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t4 | TS1 RSSI | 263,71 52x18 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t5 | TS2 RSSI | 263,161 52x17 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t6 | TS1 BER | 263,103 52x17 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t7 | TS2 BER | 263,192 52x17 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t8 | TS1 talker alias | 59,84 200x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS2 talker alias | 59,173 200x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 116,102 143x18 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: cut after 26 of 29 |
| DMR | t11 | TS2 talkgroup name | 116,191 143x18 | Jost 16 | `North America Regional` = 127 px; `Pacific Northwest Digital Net`: cut after 26 of 29 |
| DMR | t200 | TS1 country | 100,38 187x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DMR | t202 | TS2 country | 100,128 187x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| DStar | t0 | caller MY1/MY2 | 60,59 255x38 | Roboto Mono 32 | `N N0CALL  /ID51` = 225 px |
| DStar | t1 | UR call | 7,136 177x28 | Roboto Mono 24 | `VA3ABCDE` = 88 px |
| DStar | t2 | via reflector | 7,181 177x28 | Roboto Mono 24 | `via REF030 C` = 132 px |
| DStar | t3 | RSSI | 196,136 117x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| DStar | t4 | BER | 196,181 117x28 | Roboto Mono 24 | `12.5%` = 55 px |
| DStar | t200 | country | 100,37 187x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| YSF | t0 | caller | 60,59 255x38 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| YSF | t1 | destination DG-ID | 7,136 177x28 | Roboto Mono 24 | `DG-ID 127` = 99 px |
| YSF | t2 | origin | 7,181 177x28 | Roboto Mono 24 | `at AMERICALINK` = 154 px |
| YSF | t3 | RSSI | 196,136 117x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| YSF | t4 | BER | 196,181 117x28 | Roboto Mono 24 | `12.5%` = 55 px |
| YSF | t200 | country | 100,37 187x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| P25 | t0 | caller | 60,59 255x38 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| P25 | t1 | destination | 7,136 177x28 | Roboto Mono 24 | `TG1234567` = 99 px |
| P25 | t2 | RSSI | 196,136 117x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| P25 | t3 | BER | 196,181 117x28 | Roboto Mono 24 | `12.5%` = 55 px |
| P25 | t200 | country | 100,37 187x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| NXDN | t0 | caller | 60,59 255x38 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| NXDN | t1 | destination | 7,136 177x28 | Roboto Mono 24 | `TG65000` = 77 px |
| NXDN | t2 | RSSI | 196,136 117x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| NXDN | t3 | BER | 196,181 117x28 | Roboto Mono 24 | `12.5%` = 55 px |
| NXDN | t200 | country | 100,37 187x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| POCSAG | t0 | RIC | 64,40 227x30 | Roboto Mono 32 | `RIC: 2504009` = 180 px |
| POCSAG | t1 | message | 7,94 306x114 | Jost 16 | 200 characters in 4 lines |
| M17 | t0 | caller | 60,59 255x38 | Roboto Mono 32 | `N VA3ABCDEF` = 165 px |
| M17 | t1 | destination | 7,136 177x28 | Roboto Mono 24 | `M17-USA A` = 99 px |
| M17 | t2 | RSSI | 196,136 117x28 | Roboto Mono 24 | `-101dBm` = 77 px |
| M17 | t3 | BER | 196,181 117x28 | Roboto Mono 24 | `12.5%` = 55 px |
| M17 | t200 | country | 100,37 187x16 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |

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
