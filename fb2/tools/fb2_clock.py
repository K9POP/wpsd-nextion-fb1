"""The clock of the home page: local time with its time zone, and UTC in a row below it.

The host sends one text, the local time in t2, "MM/DD/YY HH:MM:SS" (LC_TIME=C, %x %X).  It does not
say which time zone that is, so the zone is set here, TIME_ZONE.  From the date and the hour the panel
finds out whether daylight saving time is on, shows MST or MDT, and works out UTC.  Its code cannot
join texts, so the UTC row is made of cells, one per number, and the "/" and ":" between them are drawn
on the plate.  Minutes and seconds pass through.

season() and utc_from_local() do the same steps in the same order as the code utc_code() writes.
tools/test_utc.py checks both; change them together.
"""
from collections import namedtuple
from datetime import date, timedelta
from functools import lru_cache

import fb_plate as F
from fb_plate import C, P

# The time zone of the hotspot.  Set it to the one in the settings of the WPSD dashboard (there it is
# the key time_zone) and build again: the host does not send it to the display.
TIME_ZONE = "America/Denver"

# std, dst: abbreviation in winter and in summer.  offset: UTC minus standard time in whole hours,
# negative east of Greenwich; daylight saving time is one hour less.  rule: when the clocks change, a
# key of RULES, or None where they never do.  To add a zone, add its line here; for one with other
# dates also add a rule.  Zones off by half an hour, and zones south of the equator, where summer
# goes over New Year, would need more than that.
Zone = namedtuple("Zone", "std dst offset rule")
ZONES = {
    "America/New_York": Zone("EST", "EDT", 5, "US"),
    "America/Chicago": Zone("CST", "CDT", 6, "US"),
    "America/Denver": Zone("MST", "MDT", 7, "US"),
    "America/Phoenix": Zone("MST", "MST", 7, None),             # Arizona: the same all year
    "America/Los_Angeles": Zone("PST", "PDT", 8, "US"),
    "America/Anchorage": Zone("AKST", "AKDT", 9, "US"),
    "Pacific/Honolulu": Zone("HST", "HST", 10, None),
    "Europe/London": Zone("GMT", "BST", 0, "UK"),
    "UTC": Zone("UTC", "UTC", 0, None)}


def sunday(year, month, n):
    """Day of the n-th Sunday of a month; n = 0: the last one of the month before."""
    first = date(year, month, 1)
    return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))


# First and last moment of daylight saving time in a year: a date, and the hour on the clock on the
# wall before it is changed.
RULES = {
    "US": lambda year: ((sunday(year, 3, 2), 2), (sunday(year, 11, 1), 2)),
    "UK": lambda year: ((sunday(year, 4, 0), 1), (sunday(year, 11, 0), 2))}
YEARS = range(2024, 2046)       # the panel has a table of these; in other years it shows standard time


def zone_named(name):
    if name not in ZONES:
        raise SystemExit(f"fb2_clock.py: TIME_ZONE = {name!r} is not in the table ZONES.  Known: "
                         f"{', '.join(ZONES)}.  Add a line for it, or correct the name.")
    return ZONES[name]


ZONE = zone_named(TIME_ZONE)
DATE_ORDER = "MDY"              # how the host writes the date: "MDY" or "DMY"

MONTH_AT, DAY_AT = {"MDY": (0, 3), "DMY": (3, 0)}[DATE_ORDER]
YEAR_AT, HOUR_AT, REST_AT, LENGTH = 6, 9, 12, 17        # places in the text, and its length

CELLS = {   # component: first character, number of characters, what it shows
    "utc_mm": (MONTH_AT, 2, "UTC month"), "utc_dd": (DAY_AT, 2, "UTC day"),
    "utc_yy": (YEAR_AT, 2, "UTC year"), "utc_hh": (HOUR_AT, 2, "UTC hour"),
    "utc_ms": (REST_AT, 5, "UTC minutes and seconds")}
SEPARATORS = {2: "/", 5: "/", 11: ":"}                  # the other ":" is part of utc_ms
ZONE_CELL = "loc_tz"            # component with the abbreviation, left of t2
# Variables of the page.  Texts: the clock as it was last time, its date and hour, a scratch one.
# Numbers: month, day, year, hour, length of the month, scratch; begin and end of daylight saving time
# in this year as moment() writes them, 0 if it has none; UTC minus local time now.
TEXT_VARS = {"lastclk": 24, "lasthr": 12, "scr": 12}
NUMBER_VARS = ("um", "ud", "uy", "uh", "ul", "un", "zs", "ze", "zo")


# ------------------------------------------------------------- the calculation ----
def month_length(month, year):
    """Two-digit years are 2000 to 2099.  2000 was a leap year, so every fourth one is."""
    if month in (4, 6, 9, 11):
        return 30
    if month == 2:
        return 29 if year % 4 == 0 else 28
    return 31


def moment(month, day, hour):
    """Month, day and hour as one number, MMDDHH, which grows through the year."""
    return (month * 100 + day) * 100 + hour


@lru_cache(maxsize=None)
def switches(zone):
    """Year -> first and last moment of daylight saving time, for the years of the table."""
    if not zone.rule:
        return {}
    return {year % 100: tuple(moment(day.month, day.day, hour) for day, hour in RULES[zone.rule](year))
            for year in YEARS}


def season(month, day, year, hour, zone=ZONE):
    """Abbreviation, and UTC minus local time, at a local time.  In the hour that comes twice when
    daylight saving time ends, the text of the host is the same both times; the first one counts."""
    start, end = switches(zone).get(year, (0, 0))
    if start <= moment(month, day, hour) < end:
        return zone.dst, zone.offset - 1
    return zone.std, zone.offset


def numbers_of(clock):
    """Month, day, year and hour of a text in t2."""
    return tuple(int(clock[at:at + 2]) for at in (MONTH_AT, DAY_AT, YEAR_AT, HOUR_AT))


def utc_from_local(clock, zone=ZONE):
    """What the UTC row shows for a text in t2; "" for one of another form."""
    if len(clock) != LENGTH:
        return ""
    month, day, year, hour = numbers_of(clock)
    _, offset = season(month, day, year, hour, zone)
    hour += offset
    if hour >= 24:
        hour -= 24
        day += 1
        if day > month_length(month, year):
            day = 1
            month += 1
            if month > 12:
                month = 1
                year += 1
                if year > 99:
                    year = 0
    if hour < 0:
        hour += 24
        day -= 1
        if day < 1:
            month -= 1
            if month < 1:
                month = 12
                year -= 1
                if year < 0:
                    year = 99
            day = month_length(month, year)
    first, second = (month, day) if DATE_ORDER == "MDY" else (day, month)
    return f"{first:02d}/{second:02d}/{year:02d} {hour:02d}:{clock[REST_AT:]}"


def block(condition, *body):
    return [f"if({condition})", "{"] + ["  " + line for line in body] + ["}"]


def season_code(zone):
    """Set zo to UTC minus local time, and scr to the abbreviation.  Years with the same dates share
    their place in the table: there are only seven different ones."""
    code = [f"zo.val={zone.offset}", f'scr.txt="{zone.std}"']
    if not zone.rule:
        return code
    dates = {}
    for year, pair in switches(zone).items():
        dates.setdefault(pair, []).append(year)
    code += ["zs.val=0", "ze.val=0"]
    for (start, end), years in sorted(dates.items()):
        code += block("||".join(f"uy.val=={year}" for year in years), f"zs.val={start}", f"ze.val={end}")
    return code + [
        "un.val=um.val*100", "un.val+=ud.val", "un.val*=100", "un.val+=uh.val",
        *block("un.val>=zs.val&&un.val<ze.val", f"zo.val={zone.offset - 1}", f'scr.txt="{zone.dst}"')]


def utc_code(zone=ZONE):
    """The same for the panel.  It runs on every tick of fxtimer, but works only when t2 has
    changed, and writes the zone, the date and the hour only when date or hour have: a cell that is
    written is drawn again."""
    length = ["ul.val=31",
              *block("um.val==4||um.val==6||um.val==9||um.val==11", "ul.val=30"),
              *block("um.val==2", "ul.val=28", "un.val=uy.val%4", *block("un.val==0", "ul.val=29"))]
    offsets = {zone.offset, zone.offset - 1 if zone.rule else zone.offset}
    shift = ["uh.val+=zo.val"]
    if max(offsets) > 0:
        shift += block(
            "uh.val>=24", "uh.val-=24", "ud.val++", *length, *block(
                "ud.val>ul.val", "ud.val=1", "um.val++", *block(
                    "um.val>12", "um.val=1", "uy.val++", *block("uy.val>99", "uy.val=0"))))
    if min(offsets) < 0:
        shift += block(
            "uh.val<0", "uh.val+=24", "ud.val--", *block(
                "ud.val<1", "um.val--", *block(
                    "um.val<1", "um.val=12", "uy.val--", *block("uy.val<0", "uy.val=99")),
                *length, "ud.val=ul.val"))
    numbers = {"utc_mm": "um", "utc_dd": "ud", "utc_yy": "uy", "utc_hh": "uh"}
    read = [line for cell, var in numbers.items() for line in (
        f"substr t2.txt,scr.txt,{CELLS[cell][0]},2", f"covx scr.txt,{var}.val,0,0")]
    show = [f"covx {var}.val,{cell}.txt,2,0" for cell, var in numbers.items()]
    return block(
        "t2.txt!=lastclk.txt", "lastclk.txt=t2.txt", "strlen t2.txt,un.val",
        *block(f"un.val!={LENGTH}", 'lasthr.txt=""', *(f'{cell}.txt=""' for cell in (ZONE_CELL, *CELLS))),
        *block(f"un.val=={LENGTH}", f"substr t2.txt,utc_ms.txt,{REST_AT},5",
               f"substr t2.txt,scr.txt,0,{HOUR_AT + 2}",
               *block("scr.txt!=lasthr.txt", "lasthr.txt=scr.txt", *read,
                      *season_code(zone), f"{ZONE_CELL}.txt=scr.txt", *shift, *show)))


# ------------------------------------------------------------------ the fields ----
def cell_texts(clock, zone=ZONE):
    """Text of every cell, and of the zone, for a text in t2."""
    utc = utc_from_local(clock, zone)
    texts = {cell: utc[at:at + n] for cell, (at, n, _) in CELLS.items()}
    return {ZONE_CELL: season(*numbers_of(clock), zone)[0] if utc else "", **texts}


def add_clock(pl, live):
    """The well at the right of the top box with both rows, local time green and UTC yellow.
    place_cells() moves everything to its column when the font is known."""
    pl.box(318, 4, 158, 36, P["well"], P["line"], 1, 3 if F.K < 0.7 else 5)
    live("t2", 324, 6, 148, 16, "RM", 16, "green", "well", 2, grp="clock")
    wide = max(len(ZONE.std), len(ZONE.dst))
    pl.comps[ZONE_CELL] = C(324, 6, 148, 16, "RM", 16, "green", "well", txt_maxl=wide, grp="clock")
    for cell, (_, n, _) in CELLS.items():
        pl.comps[cell] = C(324, 22, 148, 16, "RM", 16, "yellow", "well", txt_maxl=n, grp="clock")
    pl.sample.update(cell_texts(pl.sample["t2"]))


def place_cells(pl):
    """Put every cell under the characters of t2 it belongs to, and the zone and the caption "UTC"
    in a column of their own left of them.  Both rows have the same font, all characters of which
    are equally wide, and end at the same right edge."""
    clock = pl.comps["t2"]
    font = F.pfont(clock["font"])
    chars = "0123456789/: UTC" + ZONE.std + ZONE.dst
    wide = {font.width(ch) for ch in chars}
    if len(wide) != 1 or any(ord(ch) not in font.entries for ch in chars):
        pl.probs.append(f"{pl.name}: {clock['font']} is not a fixed-width font with / and :")
    step = max(wide)
    left = clock["x"] + clock["w"] - LENGTH * step
    clock.update(x=left, w=LENGTH * step)           # makes room for the zone
    for cell, (at, n, _) in CELLS.items():
        pl.comps[cell].update(x=left + at * step, w=n * step)
    row = {k: pl.comps["utc_mm"][k] for k in ("y", "h", "font", "pco", "bco")}
    pl.baked += [dict(row, x=left + at * step, w=step, txt=ch) for at, ch in SEPARATORS.items()]
    zone = pl.comps[ZONE_CELL]
    zone["w"] = zone["txt_maxl"] * step
    zone["x"] = left - int(4 * F.K) - zone["w"]
    pl.baked.append(dict(row, x=zone["x"], w=3 * step, txt="UTC"))
