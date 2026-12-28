"""Corrections for the flag code of the base project (PD0DIB FLAG_CODE 2.2), used by apply_fb2.py.

The code compares the first 1, 2, 3, 4 and 6 characters of the caller with some 600 prefixes and
sets a flag picture and the name of the country.  About a sixth of the entries were wrong: pictures
of other countries, two picture numbers that do not exist, "Not Available" although the flag is in
the set, old names, misspellings.  Some prefixes were missing.

Pictures are those of the base project, picture-0018 to picture-0286; 0018 says "Not Available".
Two of them were told by a tiny coat of arms only: 0263 as Ascension, 0264 as Tristan da Cunha.
"""

NO_FLAG = 18

# picture, name of the country, its prefixes.  These replace what the base has for a prefix, and
# are added where the base has nothing.
FLAGS = {prefix: (f"@pic(picture-{number:04d})", country) for number, country, prefixes in (
    (NO_FLAG, "KOSOVO", "Z6"), (NO_FLAG, "NIUE", "E6"), (NO_FLAG, "St BARTHELEMY", "FJ"),
    (20, "AFGHANISTAN", "T6"), (21, "ALAND Isl", "OH0 OH0M"), (22, "ALASKA", "AL KL7"),
    (27, "ANTARCTICA", "CE9"), (35, "WILLIS Isl", "VK9W"), (59, "St.PAUL Isl", "CY9"),
    (64, "CEUTA/MELILLA", "EC9"), (68, "COCOS KEELING Isl", "VK9C"), (72, "COOK Isl", "E5"),
    (74, "COCOS Isl", "TI9"), (75, "GREECE", "SW SY"), (77, "CUBA", "CL"),
    (80, "DENMARK", "OU OV 5P 5Q"), (82, "DOMINICA", "J7"), (101, "GERMANY", "DN DP DQ DR"),
    (106, "FRENCH GUIANA", "FY"), (107, "GUINEA BISSAU", "J5"), (108, "GUINEA", "3X"),
    (121, "Isl of MAN", "2D"), (126, "JAPAN", "7J 7K 7L 7M 7N 8J 8N"), (130, "KENYA", "5Z"),
    (145, "MADAGASCAR", "5S"), (148, "MALAYSIA", "9M 9W"), (149, "MALDIVES", "8Q"),
    (150, "MALI", "TZ"), (174, "NIGERIA", "5O"), (177, "NORWAY", "LB"),
    (185, "PHILIPPINES", "DX DY 4D 4E 4F 4G 4H 4I"), (194, "RUSSIA", "U"),
    (198, "SAN ANDRES", "HK0"), (199, "SAN MARINO", "T7"), (205, "SERBIA", "YT YU 4N"),
    (215, "SOUTH SUDAN", "Z8"),
    (223, "SWEDEN", "SC2A"),            # the base took it for Mount Athos, which is SV2A
    (227, "TAIWAN", "BM BN BO BP BQ BU BW BX"),
    (231, "THE NETHERLANDS", "PC PF PG"), (236, "TRINIDAD/TOBAGO", "9Z"), (242, "UKRAINE", "UT"),
    (246, "USA", "AG KG4"),             # KG4 with three letters after it is an ordinary US call
    (250, "AVES Isl", "YV0"), (252, "VIRGIN Isl (UK)", "VP2V"), (253, "VIRGIN Isl (USA)", "KP2"),
    (255, "WALLIS/FUTUNA Isl", "FW"), (261, "BONAIRE", "PJ4"), (262, "CHAGOS", "VQ9"),
    (263, "ASCENSION Isl", "ZD8"), (264, "TRISTAN da CUNHA", "ZD9"), (266, "CURACAO", "PJ2"),
    (267, "DOMINICAN Rep", "HI"), (269, "FERNANDO NORONHA", "PY0F"), (271, "MARIANA Isl", "KH0"),
    (274, "PALAU", "T8"), (275, "SABA", "PJ6"), (276, "WESTERN SAHARA", "S0"),
    (277, "ST PIERRE & MIQUELON", "FP"), (278, "ST EUSTATIUS", "PJ5"), (279, "SINT MAARTEN", "PJ7"),
    (281, "St VINCENT/GRENADINES", "J8"), (284, "GUERNSEY-UK", "GP GU MP MU 2U"),
    (285, "JERSEY-UK", "MJ 2J"), (286, "NORTHERN IRELAND", "2I")) for prefix in prefixes.split()}

# prefix as the base has it -> the one that was meant.  Calls arrive in capitals.  "L" alone said
# Luxembourg for Norwegian and Argentine calls, and LX has an entry of its own; what was missing
# among the single letters is U, Russia.
PREFIXES = {"c2": "C2", "S": "SB", "L": "U", "T9": "E7", "3D6": "3DA", "KK0S": "HK0"}

NAMES = {   # misspelled, outdated, or different from page to page
    "AGUILLA": "ANGUILLA", "ANNABAN/PAGALU Isl": "ANNOBON/PAGALU Isl",
    "ANTICA/BARBUDA": "ANTIGUA/BARBUDA", "ARABIC EMIRATES": "ARAB EMIRATES",
    "AZERBAIDJAN": "AZERBAIJAN", "BOSNIA-HERZEGVINA": "BOSNIA-HERZEGOVINA",
    "BURKINO FASSO": "BURKINA FASO", "CEUTA/MELLILA": "CEUTA/MELILLA",
    "CHATMAN Isl": "CHATHAM Isl", "CHNIA": "CHINA", "CONGO Rep": "CONGO Dem.Rep",
    "CREECE": "GREECE", "DESECHO Isl": "DESECHEO Isl", "DODECANES/RHODOS": "DODECANESE/RHODES",
    "ERYTHREA": "ERITREA", "GALAPGOS Isl": "GALAPAGOS Isl", "GUADALOUPE": "GUADELOUPE",
    "GUATAMALA": "GUATEMALA", "KAMPUCHEA": "CAMBODIA", "KYRZYGSTAN": "KYRGYZSTAN",
    "KZAKHSTAN": "KAZAKHSTAN", "LIRIBATI-EAST": "KIRIBATI-EAST", "MACEDONIA": "NORTH MACEDONIA",
    "MICRONESIA (French)": "MICRONESIA", "MONT SERRAT": "MONTSERRAT", "MONTE NEGRO": "MONTENEGRO",
    "NIGARAGUA": "NICARAGUA", "PALESTINA": "PALESTINE",
    "RÉUNION": "REUNION",               # the fonts of the base have no accents
    "SAN TOME & PRINCIPE": "SAO TOME & PRINCIPE", "SOUTH GEORGIE Isl": "SOUTH GEORGIA Isl",
    "SURINAM": "SURINAME", "SWAZILAND": "ESWATINI", "Switzerland": "SWITZERLAND",
    "TEMOTO PROBINCE": "TEMOTU PROVINCE", "TUNESIA": "TUNISIA", "UNITED STATES": "USA",
    "USA SAMOA": "AMERICAN SAMOA", "Western SAMOA": "SAMOA"}
