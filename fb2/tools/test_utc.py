#!/usr/bin/env python3
"""Tests of the UTC row.

    python3 fb2/tools/test_utc.py                       the calculation in Python
    ~/builds/nxvenv/bin/python fb2/tools/test_utc.py    also the panel's code, on nxwright's simulator

The second one runs what is in fb2/source, so build and copy first."""
import os
import sys
import unittest
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "fb1", "tools")]

import fb2_clock                                    # noqa: E402
from fb2_clock import CELLS, cell_texts, utc_code, utc_from_local     # noqa: E402

try:
    from nxwright.testing import SourceFolderRunner
except ImportError:
    SourceFolderRunner = None

FORM = "%m/%d/%y %H:%M:%S"
CASES = {
    "12/28/26 16:59:59": "12/28/26 23:59:59", "12/28/26 17:00:00": "12/29/26 00:00:00",
    "12/31/26 23:30:00": "01/01/27 06:30:00", "02/28/28 18:00:00": "02/29/28 01:00:00",
    "02/28/26 18:00:00": "03/01/26 01:00:00", "12/27/26 10:00:00": "12/27/26 17:00:00",
    # and: leap day itself, a month of 30 days, the end of the century
    "02/29/28 17:00:00": "03/01/28 00:00:00", "04/30/27 20:15:09": "05/01/27 03:15:09",
    "12/31/99 23:00:00": "01/01/00 06:00:00"}


@unittest.skipUnless((fb2_clock.UTC_OFFSET_HOURS, fb2_clock.DATE_ORDER) == (7, "MDY"),
                     "the cases are for UTC-7 and MM/DD/YY")
class Calculation(unittest.TestCase):
    def test_cases(self):
        for local, utc in CASES.items():
            self.assertEqual(utc_from_local(local), utc)

    def test_every_hour_of_five_years(self):
        for offset in (7, 0, 12, -1, -14):
            at = datetime(2026, 1, 1, 0, 34, 56)
            while at.year < 2031:
                self.assertEqual(utc_from_local(at.strftime(FORM), offset),
                                 (at + timedelta(hours=offset)).strftime(FORM))
                at += timedelta(hours=1)

    def test_other_forms_show_nothing(self):
        for clock in ("", "12/28/2026 04:59:59 PM", "26/12/28 20:09"):
            self.assertEqual(set(cell_texts(clock).values()), {""})


@unittest.skipUnless(SourceFolderRunner, "nxwright is not installed for this Python")
class PanelCode(unittest.TestCase):
    """The code on the panel gives the same as the calculation."""

    @classmethod
    def setUpClass(cls):
        cls.screen = SourceFolderRunner(os.path.join(HERE, "..", "source"))

    def tick(self, clock, before=None):
        given = {k: v for k, v in (before or {}).items()
                 if k.split(".")[0] in {*CELLS, *fb2_clock.TEXT_VARS, *fb2_clock.NUMBER_VARS}}
        return self.screen.run("MMDVM", [("fxtimer", "timer")], {**given, "t2.txt": clock},
                               blank_fields=True)

    def check(self, clock, before=None):
        values = self.tick(clock, before)
        self.assertEqual({c: values[c + ".txt"] for c in CELLS}, cell_texts(clock), clock)
        self.assertFalse(values.get("refusals"))
        return values

    def test_source_is_up_to_date(self):
        with open(os.path.join(HERE, "..", "source", "pages", "MMDVM.nx"), encoding="utf-8") as fh:
            self.assertIn("".join(f"  {line}\n" for line in utc_code()), fh.read())

    def test_cases(self):
        for clock in CASES:
            self.check(clock)

    def test_every_day_of_a_leap_cycle(self):
        at = datetime(2027, 1, 1, 17, 0, 1)
        while at.year < 2029:
            self.check(at.strftime(FORM))
            at += timedelta(days=1)

    def test_running_clock_and_other_forms(self):
        values = None
        for clock in ("", "12/28/26 16:59:58", "12/28/26 16:59:59", "12/28/26 17:00:00",
                      "12/28/2026 05:00:01 PM", "12/28/26 17:00:02"):
            values = self.check(clock, values)


if __name__ == "__main__":
    unittest.main()
