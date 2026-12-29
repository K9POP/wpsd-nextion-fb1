#!/usr/bin/env python3
"""Tests of the running texts.

    python3 fb2-3.5/tools/test_scroll.py                       the steps in Python
    ~/builds/nxvenv/bin/python fb2-3.5/tools/test_scroll.py    also the panel's code, on nxwright's simulator

They read fb2_layout.json and fb2-3.5/source, so build and copy first."""
import io
import json
import os
import re
import sys
import unittest

from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "source")
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "fb1", "tools")]

import fb2_scroll as R                              # noqa: E402
import fb_plate as F                                # noqa: E402
import panel_font                                   # noqa: E402

try:
    from nxwright.testing import AppSimulation, SourceFolderRunner
except ImportError:
    AppSimulation = SourceFolderRunner = None

with open(os.path.join(HERE, "fb2_layout.json"), encoding="utf-8") as fh:
    LAYOUT = json.load(fh)
FIELDS = {(page, name): at for page, fields in LAYOUT["anim"]["scroll"].items()
          for name, at in fields.items()}
TICK = LAYOUT["anim"]["ms"] / 1000
PLACE = "Hometown, Some County, USA, DM78ot"
SHORT = "DM78ot"
# free texts, wide and narrow ones, and characters that the list of widths does not have
TEXTS = (PLACE, SHORT, "", "Hometown, USA", "WWWWWWWWWWWW", "WWWWWWWWWWWWW", "i" * 30, "i" * 60,
         "Kansas City EM29", "N VA3ABCD Jonathan Smithson, Ohio", 'A "big" town & more, 100% (yes)!',
         "Z\u00fcrich, Switzerland, JN47", "1296.0000 MHz", "TG16777215")


def component(page, name):
    return LAYOUT["pages"][page]["components"][name]


class Steps(unittest.TestCase):
    def test_width_is_that_of_the_font(self):
        for (page, name), at in FIELDS.items():
            font = F.pfont(at["font"])
            for text in TEXTS:
                if all(32 <= ord(ch) < 127 and ch not in '"\\' for ch in text):
                    self.assertEqual(R.text_width(font, text), font.width(text))
                else:
                    self.assertGreaterEqual(R.text_width(font, text), font.width(text))

    def test_runs_exactly_when_it_would_be_cut(self):
        for (page, name), at in FIELDS.items():
            for text in TEXTS:
                if any(ord(ch) > 126 or ch in '"\\' for ch in text):
                    continue
                cut = F.pfont(at["font"]).width(text) > component(page, name)["w"]
                self.assertEqual(R.Marquee(at).step(text) is not None, cut, (page, name, text))

    def test_every_character_comes_to_the_left_edge(self):
        at = FIELDS["MMDVM", "t31"]
        marquee, seen = R.Marquee(at), []
        whole = PLACE + R.GAP
        for _ in range(2 * (len(whole) + R.HOLD)):
            window = marquee.step(PLACE)
            if window is not None:
                self.assertIn(window, whole + PLACE)
                self.assertTrue(window.endswith(PLACE))
                seen.append(len(whole) + len(PLACE) - len(window))
        self.assertEqual(seen, 2 * list(range(len(whole))))

    def test_other_fields_fit(self):
        """Names of the flag table, and readings: they have no code to run."""
        for page, names in R.FIXED.items():
            for name in names & {"t200", "t202"}:
                c = component(page, name)
                with open(os.path.join(SOURCE, "pages", page + ".nx"), encoding="utf-8") as fh:
                    countries = set(re.findall(name + r'\.txt="([^"]*)"', fh.read()))
                self.assertGreater(len(countries), 100)
                for country in countries:
                    self.assertLessEqual(F.pfont(c["font"]).width(country), c["w"], country)
                    self.assertLessEqual(len(country), c["txt_maxl"], country)
        for page, name, text in (("MMDVM", "t20", "107.66 \u00b0F"), ("MMDVM", "t21", "2400 MHz"),
                                 ("MMDVM", "t22", "100.00 100.00 100.00"), ("MMDVM", "t23", "100%"),
                                 ("DMR", "t4", "-120dBm"), ("DMR", "t6", "50.0%"),
                                 ("M17", "t2", "-120dBm"), ("M17", "t3", "100.0%")):
            c = component(page, name)
            self.assertLessEqual(F.pfont(c["font"]).width(text), c["w"], (page, name))


def shot(app):
    return Image.open(io.BytesIO(app.screen()["png"])).convert("RGB")


@unittest.skipUnless(AppSimulation, "nxwright is not installed for this Python")
class PanelCode(unittest.TestCase):
    def test_source_is_up_to_date(self):
        for page, fields in LAYOUT["anim"]["scroll"].items():
            with open(os.path.join(SOURCE, "pages", page + ".nx"), encoding="utf-8") as fh:
                self.assertIn("".join(f"  {line}\n" for line in R.scroll_code(fields)), fh.read())

    def test_same_steps_as_in_python(self):
        """Every field with every text, one after the other, the variables carried along."""
        screen = SourceFolderRunner(SOURCE)
        for (page, name), at in FIELDS.items():
            marquee, n, values = R.Marquee(at), name[1:], {}
            for text in TEXTS:
                text = text[:component(page, name)["txt_maxl"]]
                for _ in range(4 if at["limit"] != FIELDS["MMDVM", "t31"]["limit"] else 55):
                    want = marquee.step(text)
                    given = {k: v for k, v in values.items() if k.startswith(R.MARK)}
                    values = screen.run(page, [("fxtimer", "timer")],
                                        {**given, f"{name}.txt": text, f"{R.MARK}{n}.txt": "untouched",
                                         R.SHARED_GAP + ".txt": R.GAP, R.COUNT: R.EVERY - 1}, blank_fields=True)
                    self.assertFalse(values.get("refusals"))
                    self.assertEqual(values[f"{name}.txt"], text)       # the field stays as it is
                    got = values[f"{R.MARK}{n}.txt"]
                    self.assertEqual(got, "untouched" if want is None else want[:at["room"]],
                                     (page, name, text))

    def look(self, app, page, name, text):
        """The box of a field on the simulated screen shows this text.  A panel has 5 or 6 bits a
        colour, so small differences are rounding."""
        c = component(page, name)
        want = Image.new("RGB", F.rect(0, 0, F.W, F.H)[2:])
        panel_font.draw(want, F.pfont(c["font"]), c, text)
        off = ImageChops.difference(shot(app).crop(F.area(c)), want.crop(F.area(c)))
        self.assertLessEqual(max(high for _, high in off.getextrema()), 8, (page, name, text))

    def test_location_on_the_screen(self):
        app = AppSimulation(SOURCE, page="MMDVM")
        app.send(f't31.txt="{PLACE}"')
        self.look(app, "MMDVM", "t31", PLACE)
        app.wait(8)
        window = app.value("mq31.txt")
        self.assertFalse(PLACE.startswith(window[:10]))
        self.look(app, "MMDVM", "t31", window)
        # the same text again does not start it anew
        step = app.value("mqp31.val")
        app.send(f't31.txt="{PLACE}"')
        app.wait(2 * TICK * R.EVERY)
        self.assertGreater(app.value("mqp31.val"), step)
        self.look(app, "MMDVM", "t31", app.value("mq31.txt"))
        # Info and back: the field is global, the whole text is still there
        app.send("page Info")
        app.wait(1)
        app.send("page MMDVM")
        self.look(app, "MMDVM", "t31", PLACE)
        app.wait(6)
        self.assertEqual(app.value("t31.txt"), PLACE)
        self.look(app, "MMDVM", "t31", app.value("mq31.txt"))
        # a short one stands still at once, and stays
        app.send(f't31.txt="{SHORT}"')
        self.look(app, "MMDVM", "t31", SHORT)
        for _ in range(3):
            app.wait(3)
            self.look(app, "MMDVM", "t31", SHORT)

    def test_long_caller_and_the_end_of_the_call(self):
        for page, name, call, quiet in (("M17", "t0", "N N0CALL Alexander Portable", "Listening"),
                                        ("DMR", "t2", "2 N N0CALL Alexander", "2 Listening")):
            app = AppSimulation(SOURCE, page=page)
            app.wait(1)
            gate = "fxs3" if name == "t0" else "fxs4"       # the light of its box
            app.send(f'{name}.txt="{call}"')
            for _ in range(4):
                app.wait(3.1)
                self.assertEqual(app.value(gate), 1)
                self.assertEqual(app.value(f"{name}.txt"), call)
                self.look(app, page, name, app.value(f"mq{name[1:]}.txt"))
            app.send(f'{name}.txt="{quiet}"')
            app.wait(1)
            self.assertEqual(app.value(gate), 0)
            self.look(app, page, name, quiet)


if __name__ == "__main__":
    unittest.main()
