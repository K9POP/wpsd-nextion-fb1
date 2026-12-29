#!/usr/bin/env python3
"""The lights as the panel's own code paints them, on nxwright's simulator.

    ~/builds/nxvenv/bin/python fb2-3.5/tools/test_lights.py

It runs the app in fb2-3.5/source, so build and copy first.  The host's side is played with the texts
it sends (Display-Driver, Nextion.cpp)."""
import io
import json
import os
import sys
import unittest

from PIL import Image, ImageChops
from nxwright.testing import AppSimulation

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "source")
with open(os.path.join(HERE, "fb2_layout.json"), encoding="utf-8") as fh:
    LAYOUT = json.load(fh)
LANES = LAYOUT["anim"]["laps"]
TICK = LAYOUT["anim"]["ms"] / 1000
CALLS = {"t0": "N AA1AA", "t2": "2 R AA1AA", "t1": "A message"}     # a text for each gate


def shot(app):
    return Image.open(io.BytesIO(app.screen()["png"])).convert("RGB")


def crops(lane, key):
    """Places on the screen that a lane paints."""
    return [tuple(map(int, c.split(",")[:4])) for c in
            (lane[key] if key == "plain" else [c for step in lane["steps"] for c in step])]


def lit(im, plate, lane):
    """The border of a lane is not the plain one."""
    return any(ImageChops.difference(im.crop(b), plate.crop(b)).getbbox()
               for x, y, w, h in set(crops(lane, "steps")) for b in [(x, y, x + w, y + h)])


class Lights(unittest.TestCase):
    def open(self, page):
        """The app, and the page before the first tick: borders without a light."""
        app = AppSimulation(SOURCE, page=page)
        return app, shot(app)

    def test_calls_come_and_go(self):
        for page, lanes in LANES.items():
            if page == "MMDVM" or not lanes:
                continue
            app, plate = self.open(page)
            gated = [lane for lane in lanes if lane["gate"]]
            free = [lane for lane in lanes if not lane["gate"]]
            idle = {"POCSAG": ("Waiting", "")}.get(page, ("Listening", "1 Listening", ""))
            app.wait(3 * TICK)
            for lane in gated:
                self.assertFalse(lit(shot(app), plate, lane), f"{page} {lane['name']}: no call yet")
            for lane in free:
                self.assertTrue(lit(shot(app), plate, lane), f"{page} {lane['name']}: tile")
            for turn in range(6):               # calls that end at different places of the lap
                lane = gated[turn % len(gated)]
                app.send(f'{lane["gate"]}.txt="{CALLS[lane["gate"]]}"')
                app.wait((9 + 4 * turn) * TICK)
                im = shot(app)
                for other in gated:
                    self.assertEqual(lit(im, plate, other), other is lane, f"{page} {other['name']}")
                quiet = "" if lane["gate"] == "t1" else \
                    "2 Listening" if lane["gate"] == "t2" else idle[turn % 2]
                app.send(f'{lane["gate"]}.txt="{quiet}"')
                app.wait(1.5 * TICK)
                self.assertFalse(lit(shot(app), plate, lane), f"{page} {lane['name']}: not clean")

    def test_previews_show_what_the_panel_paints(self):
        """Every border, against the still picture of the page.  The panel has 5 or 6 bits a
        colour, so up to 8 levels of difference are rounding."""
        for page, lanes in LANES.items():
            if not lanes:
                continue
            app, _ = self.open(page)
            for lane in lanes:
                if lane["gate"]:
                    app.send(f'{lane["gate"]}.txt="{CALLS[lane["gate"]]}"')
            tick = LAYOUT["anim"]["lap"] // 11             # the moment of preview-<page>.png
            while app.value("fxs0") != tick:
                app.wait(TICK / 4)
            with Image.open(os.path.join(HERE, "..", "previews", f"preview-{page}.png")) as im:
                still = im.convert("RGB")
            panel = shot(app)
            for lane in lanes:
                for x, y, w, h in set(crops(lane, "steps")):
                    at = x, y, x + w, y + h
                    off = ImageChops.difference(panel.crop(at), still.crop(at)).getextrema()
                    self.assertLessEqual(max(high for _, high in off), 8, f"{page} {lane['name']}")

    def test_home_and_the_top_box(self):
        app, plate = self.open("MMDVM")
        app.wait(5 * TICK)
        one = shot(app)
        app.wait(20 * TICK)
        two = shot(app)
        for lane in LANES["MMDVM"]:
            self.assertTrue(lit(one, plate, lane) and lit(two, plate, lane))
        for box in ((0, 0, 480, 44), (242, 130, 478, 253)):         # top box, tiles
            self.assertIsNone(ImageChops.difference(one.crop(box), two.crop(box)).getbbox())

    def test_rx_and_tx_start_side_by_side_and_part(self):
        """RX: from the middle of its right edge down.  TX: from the middle of its left edge down
        too, which is counter-clockwise.  They mirror each other, and a lap is half as long."""
        app, plate = self.open("MMDVM")

        def at(tick):
            app.wait(TICK / 4)
            while app.value("fxs0") != tick:
                app.wait(TICK / 4)
            app.wait(TICK / 4)
            return shot(app).crop((0, 46, 480, 129))

        def ends(im, box):
            """First and last lit row of an upright edge."""
            off = ImageChops.difference(im.crop(box), plate.crop((0, 46, 480, 129)).crop(box))
            return off.convert("L").getbbox()

        at(43)                                      # 0 is also the value before the first tick
        first = at(88 - 44)
        self.assertEqual(at(0).tobytes(), first.tobytes())
        for left in (236, 242):                     # edges in the middle, 2 px wide, rows 46..128
            _, top, _, bottom = ends(first, (left, 10, left + 2, 74))
            self.assertAlmostEqual(bottom + 10 + 46, 88, delta=1)       # the head: 48 + 80 / 2
        third = at(2)
        for left in (236, 242):
            self.assertGreater(ends(third, (left, 10, left + 2, 74))[3], bottom)
        later = at(11)                              # a quarter of a lap: both on the lower edge
        self.assertTrue(ends(later, (60, 80, 230, 82)) and ends(later, (250, 80, 420, 82)))

    def test_pages_without_lights(self):
        for page in ("Info", "WPSD"):
            app = AppSimulation(SOURCE, page=page)
            app.wait(5)
            before = shot(app)
            app.wait(5)
            self.assertIsNone(ImageChops.difference(before, shot(app)).getbbox())

    def test_no_line_is_refused(self):
        for page in LANES:
            app = AppSimulation(SOURCE, page=page)
            app.wait(20)
            self.assertEqual([entry["line"] for entry in app.log() if "refused" in entry["line"]], [])
        app.send("xpic 0,0,1,1,0,0,999")                # the log does tell
        self.assertTrue(any("refused" in entry["line"] for entry in app.log()))


if __name__ == "__main__":
    unittest.main()
