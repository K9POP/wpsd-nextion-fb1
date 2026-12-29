# fb2-2.8: live fields on the 320x240 screen

Written by the generator, measured with the panel's own fonts.  Boxes are
x,y wxh in pixels; the last column is the longest text that was tested.

| Page | Field | Shows | Box | Font | Longest text tested |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 225,215 92x13 | Jost 12 | `VA3ABCD/302123401` = 84 px |
| MMDVM | t1 | status | 51,192 165x17 | Jost 16 | `MMDVM STOPPED` = 101 px |
| MMDVM | t2 | date and time | 230,5 85x12 | Roboto Mono 12 | `12/17/26 13:45:22` = 85 px; `12/28/2026 04:59:59 PM`: cut after 17 of 22 |
| MMDVM | t3 | IP address | 57,129 98x15 | Jost 12 | `wlan0:192.168.100.200` = 86 px |
| MMDVM | t4 | owner call | 96,2 113x21 | Jost 24 | `VA3ABCDEFG` = 113 px |
| MMDVM | t5 | owner DMR ID | 251,192 64x17 | Jost 16 | `302123401` = 62 px |
| MMDVM | t20 | CPU temperature | 57,144 43x15 | Jost 14 | `107.6 °F` = 35 px |
| MMDVM | t21 | CPU clock | 101,144 54x15 | Jost 14 | `2400 MHz` = 46 px |
| MMDVM | t22 | load average | 57,159 98x15 | Jost 14 | `10.42 10.37 10.21` = 77 px |
| MMDVM | t23 | disk free | 57,174 98x15 | Jost 14 | `117.6 GB` = 38 px |
| MMDVM | t30 | RX frequency | 7,59 146x30 | Roboto Mono 24 | `439.987500` = 110 px; `1296.000000`: fits |
| MMDVM | t31 | location | 57,114 98x15 | Jost 12 | `Grand Rapids, Michigan` = 85 px; `Rancho Santa Margarita, California`: cut after 26 of 34 |
| MMDVM | t32 | TX frequency | 167,59 146x30 | Roboto Mono 24 | `439.987500` = 110 px; `1296.000000`: fits |
| MMDVM | utc_mm | UTC month | 230,17 10x12 | Roboto Mono 12 | `12` = 10 px |
| MMDVM | utc_dd | UTC day | 245,17 10x12 | Roboto Mono 12 | `17` = 10 px |
| MMDVM | utc_yy | UTC year | 260,17 10x12 | Roboto Mono 12 | `26` = 10 px |
| MMDVM | utc_hh | UTC hour | 275,17 10x12 | Roboto Mono 12 | `20` = 10 px |
| MMDVM | utc_ms | UTC minutes and seconds | 290,17 25x12 | Roboto Mono 12 | `45:22` = 25 px |
| MMDVM | loc_tz | local time zone | 213,5 15x12 | Roboto Mono 12 | `MST` = 15 px |
| DMR | t0 | TS1 caller | 59,86 169x29 | Roboto Mono 16 | `1 N VA3ABCDEFGHJ` = 112 px |
| DMR | t1 | TS1 destination | 86,38 97x24 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t2 | TS2 caller | 59,160 169x28 | Roboto Mono 16 | `2 N VA3ABCDEFGHJ` = 112 px |
| DMR | t3 | TS2 destination | 214,38 97x24 | Roboto Mono 16 | `TG3112345` = 63 px |
| DMR | t4 | TS1 RSSI | 255,92 61x18 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t5 | TS2 RSSI | 255,165 61x18 | Roboto Mono 16 | `-101dBm` = 49 px |
| DMR | t6 | TS1 BER | 279,116 37x18 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t7 | TS2 BER | 279,189 37x18 | Roboto Mono 16 | `12.5%` = 35 px |
| DMR | t8 | TS2 talker alias | 59,189 200x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t9 | TS1 talker alias | 59,116 200x18 | Jost 16 | `N VA3ABCD Jonathan Smith Ohio` = 178 px; `N VA3ABCD Jonathan Smithson, Ohio`: fits |
| DMR | t10 | TS1 talkgroup name | 69,68 115x15 | Jost 14 | `North America Regional` = 100 px; `Pacific Northwest Digital Net`: cut after 27 of 29 |
| DMR | t11 | TS2 talkgroup name | 69,142 115x15 | Jost 14 | `North America Regional` = 100 px; `Pacific Northwest Digital Net`: cut after 27 of 29 |
| DMR | t200 | TS1 country | 188,68 125x15 | Jost 14 | `St VINCENT/GRENADINES` = 115 px |
| DMR | t202 | TS2 country | 188,142 125x15 | Jost 14 | `St VINCENT/GRENADINES` = 115 px |
| DStar | t0 | caller MY1/MY2 | 60,68 253x34 | Roboto Mono 32 | `N N0CALL  /ID51` = 225 px |
| DStar | t1 | UR call | 133,38 180x24 | Roboto Mono 24 | `VA3ABCDE` = 88 px |
| DStar | t2 | via reflector | 176,143 141x25 | Roboto Mono 24 | `via REF030 C` = 132 px |
| DStar | t3 | RSSI | 5,143 91x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| DStar | t4 | BER | 103,143 66x25 | Roboto Mono 24 | `12.5%` = 55 px |
| DStar | t200 | country | 60,104 253x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| YSF | t0 | caller | 60,68 253x34 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| YSF | t1 | destination DG-ID | 133,38 180x24 | Roboto Mono 24 | `DG-ID 127` = 99 px |
| YSF | t2 | origin | 176,143 141x25 | Roboto Mono 16 | `at AMERICALINK` = 98 px |
| YSF | t3 | RSSI | 5,143 91x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| YSF | t4 | BER | 103,143 66x25 | Roboto Mono 24 | `12.5%` = 55 px |
| YSF | t200 | country | 60,104 253x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| P25 | t0 | caller | 60,68 253x34 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| P25 | t1 | destination | 133,38 180x24 | Roboto Mono 24 | `TG1234567` = 99 px |
| P25 | t2 | RSSI | 5,143 91x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| P25 | t3 | BER | 103,143 66x25 | Roboto Mono 24 | `12.5%` = 55 px |
| P25 | t200 | country | 60,104 253x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| NXDN | t0 | caller | 60,68 253x34 | Roboto Mono 32 | `N VA3ABCDEFG` = 180 px |
| NXDN | t1 | destination | 133,38 180x24 | Roboto Mono 24 | `TG65000` = 77 px |
| NXDN | t2 | RSSI | 5,143 91x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| NXDN | t3 | BER | 103,143 66x25 | Roboto Mono 24 | `12.5%` = 55 px |
| NXDN | t200 | country | 60,104 253x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |
| POCSAG | t0 | RIC | 91,38 222x24 | Roboto Mono 24 | `RIC: 2504009` = 132 px |
| POCSAG | t1 | message | 7,84 306x123 | Jost 16 | 200 characters in 4 lines |
| M17 | t0 | caller | 60,68 253x34 | Roboto Mono 32 | `N VA3ABCDEF` = 165 px |
| M17 | t1 | destination | 133,38 180x24 | Roboto Mono 24 | `M17-USA A` = 99 px |
| M17 | t2 | RSSI | 5,143 91x25 | Roboto Mono 24 | `-101dBm` = 77 px |
| M17 | t3 | BER | 103,143 66x25 | Roboto Mono 24 | `12.5%` = 55 px |
| M17 | t200 | country | 60,104 253x17 | Jost 16 | `St VINCENT/GRENADINES` = 148 px |

## Fields whose text runs when it is too long

Up to `Surely fits` characters it stands still whatever it says.  Above that it runs in
Roboto Mono (count); in Jost only if the width that the panel adds up is more than the
box (width).  The room is what the field takes.  The other fields cannot get too long, see `FIXED` in fb2_scroll.py.

| Page | Field | Shows | Surely fits | Rule | Room, characters |
|---|---|---|---|---|---|
| MMDVM | t0 | owner call/ID | 11 | width | 30 |
| MMDVM | t1 | status | 13 | width | 35 |
| MMDVM | t3 | IP address | 12 | width | 35 |
| MMDVM | t4 | owner call | 6 | width | 12 |
| MMDVM | t5 | owner DMR ID | 5 | width | 12 |
| MMDVM | t30 | RX frequency | 13 | count | 15 |
| MMDVM | t31 | location | 12 | width | 64 |
| MMDVM | t32 | TX frequency | 13 | count | 15 |
| DMR | t0 | TS1 caller | 24 | count | 35 |
| DMR | t1 | TS1 destination | 13 | count | 16 |
| DMR | t2 | TS2 caller | 24 | count | 35 |
| DMR | t3 | TS2 destination | 13 | count | 16 |
| DMR | t8 | TS2 talker alias | 16 | width | 40 |
| DMR | t9 | TS1 talker alias | 16 | width | 40 |
| DMR | t10 | TS1 talkgroup name | 11 | width | 48 |
| DMR | t11 | TS2 talkgroup name | 11 | width | 48 |
| DStar | t0 | caller MY1/MY2 | 16 | count | 35 |
| DStar | t1 | UR call | 16 | count | 20 |
| DStar | t2 | via reflector | 12 | count | 20 |
| YSF | t0 | caller | 16 | count | 35 |
| YSF | t1 | destination DG-ID | 16 | count | 20 |
| P25 | t0 | caller | 16 | count | 35 |
| P25 | t1 | destination | 16 | count | 20 |
| NXDN | t0 | caller | 16 | count | 35 |
| NXDN | t1 | destination | 16 | count | 20 |
| POCSAG | t0 | RIC | 20 | count | 24 |
| M17 | t0 | caller | 16 | count | 35 |
| M17 | t1 | destination | 16 | count | 20 |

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
