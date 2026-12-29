#!/usr/bin/env python3
"""Tests of the UTC row and of the time zone beside the local time.

    python3 fb2-3.5/tools/test_utc.py                       the calculation in Python
    ~/builds/nxvenv/bin/python fb2-3.5/tools/test_utc.py    also the panel's code, on nxwright's simulator

The second one runs what is in fb2-3.5/source, so build and copy first."""
import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "fb1", "tools")]

import fb2_clock                                    # noqa: E402
from fb2_clock import (CELLS, YEARS, ZONE_CELL, ZONES, Zone, cell_texts,      # noqa: E402
                       utc_code, utc_from_local, zone_named)

try:
    from nxwright.testing import SourceFolderRunner
except ImportError:
    SourceFolderRunner = None

FORM = "%m/%d/%y %H:%M:%S"
CASES = {
    "12/28/26 16:59:59": "12/28/26 23:59:59", "12/28/26 17:00:00": "12/29/26 00:00:00",
    "12/31/26 23:30:00": "01/01/27 06:30:00", "02/28/28 18:00:00": "02/29/28 01:00:00",
    "02/28/26 18:00:00": "03/01/26 01:00:00", "12/27/26 10:00:00": "12/27/26 17:00:00",
    # and: leap day itself, a month of 30 days in summer, a year that is not in the table
    "02/29/28 17:00:00": "03/01/28 00:00:00", "04/30/27 20:15:09": "05/01/27 02:15:09",
    "12/31/99 23:00:00": "01/01/00 06:00:00",
    # summer, and both changes of 2026
    "07/04/26 12:00:00": "07/04/26 18:00:00", "07/04/26 18:00:00": "07/05/26 00:00:00",
    "03/08/26 01:59:59": "03/08/26 08:59:59", "03/08/26 03:00:00": "03/08/26 09:00:00",
    "11/01/26 01:59:59": "11/01/26 07:59:59", "11/01/26 02:00:00": "11/01/26 09:00:00"}
SEASONS = {"12/28/26 17:00:00": "MST", "07/04/26 12:00:00": "MDT", "03/08/26 01:59:59": "MST",
           "03/08/26 02:00:00": "MDT", "11/01/26 01:59:59": "MDT", "11/01/26 02:00:00": "MST",
           "01/01/70 00:00:10": "MST"}          # a clock that has not been set yet
DENVER = ZONES["America/Denver"]


def local_times(name, step=timedelta(hours=1)):
    """Every hour of the years of the table: the text of the host, and what the row should show.
    Without the second pass of the hour that comes twice in autumn, which the text does not tell."""
    zone, at = ZoneInfo(name), datetime(YEARS[0], 1, 1, 12, 34, 56, tzinfo=timezone.utc)
    while at.year in YEARS:
        local = at.astimezone(zone)
        if not local.fold:
            yield local.strftime(FORM), at.strftime(FORM), local.tzname()
        at += step


@unittest.skipUnless(fb2_clock.DATE_ORDER == "MDY", "the cases are for MM/DD/YY")
class Calculation(unittest.TestCase):
    def test_cases(self):
        for local, utc in CASES.items():
            self.assertEqual(utc_from_local(local, DENVER), utc)

    def test_abbreviations(self):
        for local, name in SEASONS.items():
            self.assertEqual(cell_texts(local, DENVER)[ZONE_CELL], name, local)
            self.assertEqual(cell_texts(local, ZONES["America/Phoenix"])[ZONE_CELL], "MST")

    def test_arizona_stays_seven_hours_behind(self):
        for local, utc in (("07/04/26 12:00:00", "07/04/26 19:00:00"),
                           ("12/28/26 12:00:00", "12/28/26 19:00:00")):
            self.assertEqual(utc_from_local(local, ZONES["America/Phoenix"]), utc)

    def test_every_hour_against_the_time_zone_database(self):
        for name, zone in ZONES.items():
            for local, utc, abbreviation in local_times(name):
                texts = cell_texts(local, zone)
                self.assertEqual((utc_from_local(local, zone), texts[ZONE_CELL]),
                                 (utc, abbreviation), (name, local))

    def test_other_offsets(self):
        for offset in (0, 12, -1, -14):
            at = datetime(2026, 1, 1, 0, 34, 56)
            while at.year < 2031:
                self.assertEqual(utc_from_local(at.strftime(FORM), Zone("X", "X", offset, None)),
                                 (at + timedelta(hours=offset)).strftime(FORM))
                at += timedelta(hours=1)

    def test_unknown_zone_stops_the_build(self):
        with self.assertRaisesRegex(SystemExit, "Mars/Olympus.*not in the table"):
            zone_named("Mars/Olympus")

    def test_other_forms_show_nothing(self):
        for clock in ("", "12/28/2026 04:59:59 PM", "26/12/28 20:09"):
            self.assertEqual(set(cell_texts(clock).values()), {""})


@unittest.skipUnless(SourceFolderRunner, "nxwright is not installed for this Python")
class PanelCode(unittest.TestCase):
    """The code on the panel gives the same as the calculation."""

    @classmethod
    def setUpClass(cls):
        cls.screen = SourceFolderRunner(os.path.join(HERE, "..", "source"))

    def tick(self, clock, before=None, screen=None):
        given = {k: v for k, v in (before or {}).items()
                 if k.split(".")[0] in {ZONE_CELL, *CELLS, *fb2_clock.TEXT_VARS, *fb2_clock.NUMBER_VARS}}
        return (screen or self.screen).run("MMDVM", [("fxtimer", "timer")], {**given, "t2.txt": clock},
                               blank_fields=True)

    def check(self, clock, before=None, screen=None, zone=fb2_clock.ZONE):
        values, want = self.tick(clock, before, screen), cell_texts(clock, zone)
        self.assertEqual({c: values[c + ".txt"] for c in want}, want, clock)
        self.assertFalse(values.get("refusals"))
        return values

    def test_source_is_up_to_date(self):
        with open(os.path.join(HERE, "..", "source", "pages", "MMDVM.nx"), encoding="utf-8") as fh:
            self.assertIn("".join(f"  {line}\n" for line in utc_code()), fh.read())

    def test_cases(self):
        for clock in (*CASES, *SEASONS):
            self.check(clock)

    def test_changes_of_every_year(self):
        """The hours around both changes, in all years of the table and next to it."""
        for year in range(YEARS[0] - 1, YEARS[-1] + 2):
            for moments in fb2_clock.switches(DENVER).get(year % 100, (30802, 110102)):
                month, day = moments // 10000, moments // 100 % 100
                for hour in (0, 1, 2, 3):
                    self.check(f"{month:02d}/{day:02d}/{year % 100:02d} {hour:02d}:00:00")

    def test_code_for_other_zones(self):
        """The same page with the code for a zone without summer time, one without a difference
        in winter and a negative one in summer, and one three hours east of the Rockies."""
        for name in ("America/Phoenix", "Europe/London", "America/New_York", "UTC"):
            zone = ZONES[name]
            with tempfile.TemporaryDirectory() as folder:
                source = os.path.join(folder, "source")
                shutil.copytree(os.path.join(HERE, "..", "source"), source)
                path = os.path.join(source, "pages", "MMDVM.nx")
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
                old, new = ("".join(f"  {line}\n" for line in code)
                            for code in (utc_code(), utc_code(zone)))
                self.assertIn(old, text)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text.replace(old, new))
                screen = SourceFolderRunner(source)
                for clock in (*CASES, *SEASONS, "03/29/26 00:59:59", "03/29/26 02:00:00",
                              "10/25/26 01:59:59", "10/25/26 02:00:00", "08/01/26 00:30:00"):
                    self.check(clock, screen=screen, zone=zone)

    def test_every_day_of_a_leap_cycle(self):
        at = datetime(2027, 1, 1, 17, 0, 1)
        while at.year < 2029:
            self.check(at.strftime(FORM))
            at += timedelta(days=1)

    def test_running_clock_and_other_forms(self):
        values = None
        for clock in ("", "12/28/26 16:59:58", "12/28/26 16:59:59", "12/28/26 17:00:00",
                      "12/28/2026 05:00:01 PM", "12/28/26 17:00:02", "03/08/27 01:59:59",
                      "03/14/27 01:59:59", "03/14/27 03:00:00", "11/07/27 01:59:59",
                      "11/07/27 02:00:00"):
            values = self.check(clock, values)


if __name__ == "__main__":
    unittest.main()
