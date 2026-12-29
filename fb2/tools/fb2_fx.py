"""The lights of fb2: one light that circles on the border of a box.  Also run(), the build.

A box with a light is a "lane".  Lane() describes one; pages collect them in pl.lanes.  The light
runs round it: a head lighter than the border, and a tail that fades back to the border's own
colour.  A lane takes LAP ticks of fxtimer for a lap, whatever its size: the time the lights of the
top box needed.  It can have a lap of its own, which must divide LAP, a place to start other than
the top left corner, and run counter-clockwise.  The top box itself has no light any more.

A lane without `gate` runs all the time.  One with a gate runs while that text field shows
something; when the field goes quiet the panel paints the plain border once.

Nothing here changes the kit in fb1/tools, which fb1 needs as it is.
"""
import itertools
import json
import math
import os
import shutil
from functools import lru_cache

from PIL import Image, ImageDraw

import fb2_clock
import fb2_scroll
import fb_plate as F
import size_cfg
import panel_font
from fb_plate import DH, DW, K, OUT, P, PREVIEWS, S, mix, rgb

LAP = len(F.lane(*F.LANES["bar"]))      # 88 ticks, 17.6 s: a lap round the top box, as it was
HEAD_LIGHT = 0.62                       # how far the head goes from the border's colour to white
LIGHT = F.FX_TAIL * F.FX_W              # length of a light: as before, but on a small box at
SHARE = 4                               # most a quarter of the way round
GIFS = os.path.expanduser("~/downloads/theme-previews/" + size_cfg.RENDER)

# What the host writes into a caller field when nobody is talking (Display-Driver, Nextion.cpp:
# clear...Int).  It never empties these fields.  On POCSAG it writes "Waiting" into t0 and empties
# the message, t1.
IDLE = ("Listening", "1 Listening", "2 Listening", "Waiting")


# ------------------------------------------------------------------- atlas ----
class Atlas:
    """The one picture xpic cuts from.  The RSSI bars stay where the kit has them (METER_Y); the
    pieces of the lanes are packed around them.  Equal pieces are stored once."""

    def __init__(self):
        self.ids, self.pieces = {}, []

    def add(self, im):
        key = im.size, im.tobytes()
        if key not in self.ids:
            self.ids[key] = len(self.pieces)
            self.pieces.append(im)
        return self.ids[key]

    def pack(self):
        """Lay the pieces out in shelves, the lowest first."""
        kit = F.fx_atlas()
        bars = kit.crop((0, F.METER_Y, kit.width, kit.height))
        width = max([kit.width, DW] + [im.width for im in self.pieces])
        self.at, x, y, shelf, below = {}, 0, 0, 0, False
        for n in sorted(range(len(self.pieces)), key=lambda n: self.pieces[n].size[::-1]):
            im = self.pieces[n]
            if x + im.width > width:
                x, y, shelf = 0, y + shelf, 0
            if not below and y + im.height > F.METER_Y:
                x, y, shelf, below = 0, F.METER_Y + bars.height, 0, True
            self.at[n] = x, y
            x, shelf = x + im.width, max(shelf, im.height)
        self.im = Image.new("RGB", (width, max(y + shelf, F.METER_Y + bars.height)), rgb(P["bg"]))
        self.im.paste(bars, (0, F.METER_Y))
        for n, at in self.at.items():
            self.im.paste(self.pieces[n], at)
        return self.im

    def crop(self, piece):
        """x, y, w, h, piece, x and y in it -> what xpic wants, but for the picture's number."""
        x, y, w, h, n, dx, dy = piece
        return ",".join(map(str, (x, y, w, h, self.at[n][0] + dx, self.at[n][1] + dy)))


# ------------------------------------------------------------------- lanes ----
class Lane:
    """The border of a box as the way of a light.  The box in design units, as it was drawn.
    start: "right" or "left", the light starts in the middle of that edge."""

    def __init__(self, name, x, y, w, h, color, width, r, gate=None, lap=LAP, start=None, ccw=False):
        assert LAP % lap == 0, f"{name}: a lap of {lap} ticks does not divide {LAP}"
        self.name, self.color, self.gate, self.lap = name, color, gate, lap
        self.turn = -1 if ccw else 1
        self.box = F.rect(x, y, w, h)
        self.t, self.sub = F.lw(width), min(int(r * K * S + 0.5), min(self.box[2:]) * S // 2 - 1)
        self.r = max(self.t, -(-self.sub // S))         # side of a corner, in whole pixels
        _, _, w, h = self.box
        self.bend = round(math.pi / 2 * (self.r - self.t / 2))      # way through a corner
        self.way = 2 * (w - 2 * self.r) + 2 * (h - 2 * self.r) + 4 * self.bend
        self.length = min(LIGHT, self.way // SHARE)
        first = next((at + side / 2 for at, side, heading, _ in self.straights()
                      if heading == {"right": "down", "left": "up"}.get(start)), 0)
        self.heads = [round(first + self.turn * n * self.way / lap) % self.way for n in range(lap)]
        self.reach = self.length + -(-self.way // lap)  # the light and what it has just left

    def behind(self, head, at):
        """How far a place on the way is behind the head."""
        return self.turn * (head - at) % self.way

    def step(self, tick):
        """What a tick paints.  The panel counts LAP ticks."""
        return self.steps[tick % self.lap]

    def glow(self, behind):
        """Light at a distance behind the head: full on the first sixth, then fading to 0."""
        full = self.length / 6
        if not 0 <= behind < self.length:
            return 0
        return HEAD_LIGHT * min(1, (self.length - behind) / (self.length - full))

    def mask(self):
        """How much of every pixel the border covers, drawn as Plate.dbox() draws it."""
        _, _, w, h = self.box
        big = Image.new("L", (w * S, h * S), 0)
        ImageDraw.Draw(big).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=self.sub,
                                              outline=255, width=self.t * S)
        return big.resize((w, h), Image.BOX)

    def straights(self):
        """The four sides: where on the way they begin, and x, y, w, h on the screen."""
        x, y, w, h = self.box
        r, t, along, up = self.r, self.t, w - 2 * self.r, h - 2 * self.r
        side, down = along + self.bend, along + up + 2 * self.bend
        return ((0, along, "right", (x + r, y, along, t)),
                (side, up, "down", (x + w - t, y + r, t, up)),
                (down, along, "left", (x + r, y + h - t, along, t)),
                (down + side, up, "up", (x, y + r, t, up)))

    def corners(self):
        """The four corners: where they begin on the way, their place in the box, and the pixel
        of the box where their circle has its centre, with the angle the light enters at."""
        _, _, w, h = self.box
        r, along, up, b = self.r, w - 2 * self.r, h - 2 * self.r, self.bend
        return ((along, w - r, 0, w - r, r, 270), (along + b + up, w - r, h - r, w - r, h - r, 0),
                (2 * along + 2 * b + up, 0, h - r, r, h - r, 90),
                (2 * along + 3 * b + 2 * up, 0, 0, r, r, 180))

    @lru_cache(maxsize=None)
    def strip(self, heading):
        """The light on a straight side, with a stretch of plain border behind it."""
        shades = [rgb(mix(self.color, "#FFFFFF", self.glow(self.reach - i - 0.5)))
                  for i in range(self.reach)]
        if heading in ("left", "up"):
            shades.reverse()
        im = Image.new("RGB", (self.reach, 1))
        im.putdata(shades)
        if heading in ("down", "up"):
            return im.transpose(Image.ROTATE_270).resize((self.t, self.reach), Image.NEAREST)
        return im.resize((self.reach, self.t), Image.NEAREST)

    def prepare(self, plate, atlas):
        """Cut the pieces of every tick from the finished plate and put them into the atlas."""
        bx, by, _, _ = self.box
        mask, base, r = self.mask().load(), rgb(self.color), self.r
        self.steps, self.plain = [], []
        for _, _, _, (x, y, w, h) in self.straights():
            self.plain.append((x, y, w, h, atlas.add(Image.new("RGB", (w, h), base)), 0, 0))
        bends = []
        for start, cx, cy, ox, oy, enter in self.corners():
            rest = plate.crop((bx + cx, by + cy, bx + cx + r, by + cy + r))
            self.plain.append((bx + cx, by + cy, r, r, atlas.add(rest), 0, 0))
            dots = []
            for j in range(r):
                for i in range(r):
                    cover = mask[cx + i, cy + j] / 255
                    if cover:
                        angle = math.degrees(math.atan2(cy + j + 0.5 - oy, cx + i + 0.5 - ox))
                        turned = ((angle - enter + 180) % 360 - 180) / 90
                        dots.append((i, j, cover, start + self.bend * min(1, max(0, turned))))
            bends.append((bx + cx, by + cy, rest, dots))
        for head in self.heads:
            pieces = []
            for start, length, heading, (x, y, w, h) in self.straights():
                # pixels of the side in reading direction, less than `reach` behind the head
                back = heading in ("left", "up")
                far = [self.behind(head, start + (length - i if back else i + 1) - 0.5)
                       for i in range(length)]
                lit = [i for i in range(length) if far[i] < self.reach]
                if not lit:
                    continue
                first, n = lit[0], len(lit)
                assert lit[-1] - first == n - 1, f"{self.name}: the light meets its own tail"
                if self.turn < 0:
                    heading = {"right": "left", "left": "right", "up": "down", "down": "up"}[heading]
                strip = atlas.add(self.strip(heading))
                skip = int(far[first] if heading in ("left", "up") else self.reach - far[first])
                pieces.append((x + first, y, n, h, strip, skip, 0) if heading in ("right", "left")
                              else (x, y + first, w, n, strip, 0, skip))
            for x, y, rest, dots in bends:
                if not any(self.behind(head, at) < self.reach for *_, at in dots):
                    continue
                im = rest.copy()
                px = im.load()
                for i, j, cover, at in dots:
                    glow = self.glow(self.behind(head, at)) * cover
                    if glow:
                        px[i, j] = tuple(min(255, round(p + (255 - b) * glow))
                                         for p, b in zip(px[i, j], base))
                pieces.append((x, y, r, r, atlas.add(im), 0, 0))
            self.steps.append(pieces)

    def finish(self, atlas):
        self.steps = [[atlas.crop(p) for p in pieces] for pieces in self.steps]
        self.plain = [atlas.crop(p) for p in self.plain]

    def runs(self, texts):
        """Whether the light circles while the fields show these texts, as the panel decides."""
        return not self.gate or texts.get(self.gate, "") not in ("", *IDLE)


class Player:
    """Plays the lights and the running texts of a page on a picture of it, as fxtimer does."""

    def __init__(self, pl, view, atlas):
        self.pl, self.now, self.atlas = pl, view.copy(), atlas
        self.lit = dict.fromkeys(pl.lanes, False)
        self.count = 0
        self.texts = {n: fb2_scroll.Marquee(at) for n, at in pl.scroll.items()}

    def scroll(self, texts):
        self.count += 1
        if self.count < fb2_scroll.EVERY:
            return
        self.count = 0
        for name, marquee in self.texts.items():
            window = marquee.step(texts.get(name, ""))
            if window is not None:
                c = {**self.pl.comps[name], "xcen": 0}
                panel_font.draw(self.now, F.pfont(c["font"]), c, window)

    def tick(self, n, texts):
        for lane in self.pl.lanes:
            on = lane.runs(texts)
            if on or self.lit[lane]:
                F.fx_paint(self.now, lane.step(n) if on else lane.plain, self.atlas)
            self.lit[lane] = on
        self.scroll(texts)
        return self.now.copy()


# ------------------------------------------------------------------ checks ----
def check_lanes(pl, plate, atlas):
    """Borders flat and free, no trace behind a light, and a clean border when a gate closes."""
    probs = []
    for lane in pl.lanes:
        x, y, w, h = lane.box
        for _, _, _, (sx, sy, sw, sh) in lane.straights():
            if plate.crop((sx, sy, sx + sw, sy + sh)).getcolors(1) != [(sw * sh, rgb(lane.color))]:
                probs.append(f"{pl.name}: the border of {lane.name} is not plain at {sx},{sy}")
        mask = lane.mask()
        for name, c in pl.comps.items():
            left, top, right, bottom = F.area(c)
            if "replaces" not in c and mask.crop((left - x, top - y, right - x, bottom - y)).getbbox():
                probs.append(f"{pl.name}.{name}: lies on the way of the light of {lane.name}")
        if F.fx_paint(plate.copy(), lane.plain, atlas).tobytes() != plate.tobytes():
            probs.append(f"{pl.name}: the plain border of {lane.name} differs from the plate")
    on = {lane.gate: "a call" for lane in pl.lanes if lane.gate}
    player = Player(pl, plate, atlas)
    for n in range(2 * LAP):
        want = plate.copy()
        for lane in pl.lanes:
            F.fx_paint(want, lane.step(n), atlas)
        if player.tick(n, on).tobytes() != want.tobytes():
            probs.append(f"{pl.name}: a light leaves a trace at tick {n}")
            break
        if want.tobytes() == plate.tobytes():
            probs.append(f"{pl.name}: no light to be seen at tick {n}")
    for n in range(LAP):                    # the call ends at any moment of the lap
        player = Player(pl, plate, atlas)
        player.tick(n, on)
        off, want = player.tick(n + 1, {}), plate.copy()
        for lane in pl.lanes:
            if not lane.gate:
                for step in (n, n + 1):
                    F.fx_paint(want, lane.step(step), atlas)
        if off.tobytes() != want.tobytes():
            probs.append(f"{pl.name}: something of the light stays when the call ends at tick {n}")
            break
    return probs


# ---------------------------------------------------------------- previews ----
F.COUNTRY.setdefault("", "picture-0019")        # no caller, no flag


def view_with(pl, plate, atlas, texts):
    """The page with other texts than its samples."""
    kept, pl.sample = pl.sample, {**pl.sample, **texts}
    try:
        return F.preview(pl, plate, atlas)
    finally:
        pl.sample = kept


def rare_shades(pl, view):
    """Colours a palette made by area would lose: the lights, and strong ones of small details."""
    lights = [rgb(mix(lane.color, "#FFFFFF", HEAD_LIGHT * i / 7)) for lane in pl.lanes
              for i in range(8)]
    seen = sorted(view.getcolors(DW * DH), reverse=True)
    return lights + [c for _, c in seen if max(c) - min(c) > 150][:60]


def motion(parts, name):
    """GIF at the real speed, looped, in previews/ and in GIFS.  parts: page, picture of it, texts,
    atlas and number of ticks, one after the other.  All frames share one palette, in which the
    lights and small bright details have a fixed share."""
    frames, colours = [], Image.new("RGB", (DW, 3 * DH * len(parts)), rgb(P["bg"]))
    spots = [(x, y) for y in range(0, DH, 4) for x in range(0, DW, 4)]
    for i, (pl, view, texts, atlas, ticks) in enumerate(parts):
        player = Player(pl, view, atlas)
        player.tick(LAP - 1, texts)                 # the first frame follows the last one
        frames += [player.tick(n, texts) for n in range(ticks)]
        top = 3 * DH * i
        colours.paste(view, (0, top))
        for (x, y), shade in zip(spots[:len(spots) // 2], itertools.cycle(rare_shades(pl, view))):
            colours.paste(shade, (x, top + DH + y, x + 4, top + DH + y + 4))
    colours = colours.quantize(255, kmeans=2)
    frames = [im.quantize(palette=colours, dither=0) for im in frames]
    path = os.path.join(PREVIEWS, name)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=F.FX_MS, loop=0)
    os.makedirs(GIFS, exist_ok=True)
    shutil.copy(path, GIFS)


CLOCKS = (  # local times of utc-check.png: winter, summer, and both changes of 2026 in the US
    "12/28/26 16:59:59", "12/28/26 17:00:00", "12/28/26 23:59:59",
    "07/04/26 12:00:00", "07/04/26 17:59:59", "07/04/26 18:00:00",
    "03/08/26 01:59:59", "03/08/26 03:00:00", "12/31/26 23:30:00",
    "11/01/26 01:59:59", "11/01/26 02:00:00", "11/01/26 17:00:00")


def clock_sheet(pl, plate, atlas):
    """The clock at some local times, enlarged."""
    zoom, cols = 3, 3
    x, y, w, h = F.rect(314, 0, 166, 44)
    wide, high = w * zoom + 10, h * zoom + 32
    sheet = Image.new("RGB", (cols * wide + 10, -(-len(CLOCKS) // cols) * high + 8), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, clock in enumerate(CLOCKS):
        texts = fb2_clock.cell_texts(clock)
        im = view_with(pl, plate, atlas, {"t2": clock, **texts}).crop((x, y, x + w, y + h))
        left, top = 10 + i % cols * wide, 8 + i // cols * high
        offset = fb2_clock.season(*fb2_clock.numbers_of(clock))[1]
        d.text((left, top), f"local {clock} {texts[fb2_clock.ZONE_CELL]} {-offset:+d}   "
                            f"UTC {fb2_clock.utc_from_local(clock)}", fill="white")
        sheet.paste(im.resize((w * zoom, h * zoom), Image.NEAREST), (left, top + 16))
    path = os.path.join(PREVIEWS, "utc-check.png")
    sheet.save(path)
    os.makedirs(GIFS, exist_ok=True)
    shutil.copy(path, GIFS)


# --------------------------------------------------------------------- run ----
def finish(pl):
    """Fonts and places of the components of a new page.  Returns the page."""
    pl.lanes = getattr(pl, "lanes", [])
    F.fit(pl)
    pl.bake()
    if "utc_mm" in pl.comps:
        fb2_clock.place_cells(pl)
    pl.scroll = fb2_scroll.scrollers(pl)
    return pl


def staged(pl):
    """A page only for the previews, with lights the panel does not have: page, plate, atlas."""
    finish(pl)
    plate, pack = pl.image(), Atlas()
    for lane in pl.lanes:
        lane.prepare(plate, pack)
    atlas = pack.pack()
    for lane in pl.lanes:
        lane.finish(pack)
    return pl, plate, atlas


def scroll_rows(pl):
    """Rows of fields.md: the fields that can run."""
    for name, at in pl.scroll.items():
        rule = "count" if pl.comps[name]["face"] == "RM" else "width"
        yield (f"| {pl.name} | {name} | {F.HOST[pl.name][name]} | {at['limit']} | {rule} | "
               f"{pl.comps[name]['txt_maxl']} |")


def run(builders, layout_name, scenes, stages):
    """fb_plate.run() for pages with lanes.  scenes: GIF name -> list of page, texts other than the
    samples, ticks.  stages: name -> builder of a page only for the scenes.  Returns the problems."""
    for folder in (OUT, PREVIEWS):
        os.makedirs(folder, exist_ok=True)
    F.load_fonts()
    F.HOST["MMDVM"].update({cell: shows for cell, (_, _, shows) in fb2_clock.CELLS.items()})
    F.HOST["MMDVM"][fb2_clock.ZONE_CELL] = "local time zone"
    problems = [f"palette: {n} {c} is not exact RGB565" for n, c in P.items() if not F.is565(c)]
    with open(os.path.join(F.REPO, "fb1", "tools", "inventory_all.json"), encoding="utf-8") as fh:
        base = {page: {c["name"] for c in comps} for page, comps in json.load(fh).items()}

    pack, built = Atlas(), {}
    for page in F.PAGES:
        pl = finish(builders[page]())
        for name, c in pl.comps.items():
            if name not in base[page]:
                c["new"] = True             # src35 lacks it, the patcher adds it
        built[page] = pl, pl.image()
        for lane in pl.lanes:
            lane.prepare(built[page][1], pack)
    atlas = pack.pack()
    atlas.save(os.path.join(OUT, "pic-anim.png"))
    Image.new("RGB", F.FLAG, rgb(P["black"])).save(os.path.join(OUT, "pic-flag-blank.png"))

    pages, stills, rows, runs, cuts = {}, [], [], [], []
    for page, (pl, plate) in built.items():
        for lane in pl.lanes:
            lane.finish(pack)
        problems += pl.probs + F.check_places(pl, plate) + F.check_content(pl, base[page])
        problems += F.check_meters(pl, plate, atlas)
        if pl.lanes:
            problems += check_lanes(pl, plate, atlas)
        for folder in (OUT, PREVIEWS):
            plate.save(os.path.join(folder, f"plate-{page}.png"))
        replace = {}
        for name, c in pl.comps.items():
            if "replaces" in c:             # the component's new picture is the plate under it
                png = f"pic-{page}-{name}.png"
                plate.crop(F.area(c)).save(os.path.join(OUT, png))
                replace[c["replaces"]] = "out/" + png
        view = F.preview(pl, plate, atlas)
        stills.append((page, Player(pl, view, atlas).tick(LAP // 11, pl.sample)))
        stills[-1][1].save(os.path.join(PREVIEWS, f"preview-{page}.png"))
        ticks = [i * LAP // 6 for i in range(6)]
        F.sheet([(f"{page}   tick {t} of {LAP}   {t * F.FX_MS / 1000:.1f} s",
                  Player(pl, view, atlas).tick(t, pl.sample)) for t in ticks],
                os.path.join(PREVIEWS, f"preview-anim-{page}.png"), cols=3)
        if page == "MMDVM":
            clock_sheet(pl, plate, atlas)
        rows += F.field_rows(pl)
        runs += scroll_rows(pl)
        cuts += [f"- {page}: {txt}" for txt in pl.cut]
        pages[page] = {
            "bg": all((c["w"], c["h"]) != (DW, DH) for c in pl.comps.values()),
            "plate": f"out/plate-{page}.png", "replace": replace, "lap": page,
            "meters": {field: {lit: F.meter_crops(*at, lit) for lit in sorted({0, *F.METER.values()})}
                       for field, at in pl.meters.items()},
            "components": {n: {k: v for k, v in c.items() if k not in F.META}
                           for n, c in pl.comps.items()}}
    F.sheet(stills, os.path.join(PREVIEWS, "preview-all.png"))
    shown = {page: (*of, atlas) for page, of in built.items()}
    shown.update({name: staged(build()) for name, build in stages.items()})
    for name, parts in scenes.items():
        cast = []
        for page, texts, ticks in parts:
            pl, plate, pieces = shown[page]
            cast.append((pl, view_with(pl, plate, pieces, texts), {**pl.sample, **texts}, pieces, ticks))
        motion(cast, name)
    shutil.copy(os.path.join(PREVIEWS, "home-anim.gif"),
                os.path.join(PREVIEWS, "preview-anim.gif"))             # its name in all themes

    with open(os.path.join(F.TOOLS, "fields.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# {size_cfg.RENDER}: live fields on the {DW}x{DH} screen\n\n"
                 "Written by the generator, measured with the panel's own fonts.  Boxes are\n"
                 "x,y wxh in pixels; the last column is the longest text that was tested.\n\n"
                 "| Page | Field | Shows | Box | Font | Longest text tested |\n"
                 "|---|---|---|---|---|---|\n" + "\n".join(rows)
                 + "\n\n## Fields whose text runs when it is too long\n\n"
                 "Up to `Surely fits` characters it stands still whatever it says.  Above that it runs in\n"
                 "Roboto Mono (count); in Jost only if the width that the panel adds up is more than the\n"
                 "box (width).  The room is what the field takes.  The other fields cannot get too long, see `FIXED` in fb2_scroll.py.\n\n"
                 "| Page | Field | Shows | Surely fits | Rule | Room, characters |\n"
                 "|---|---|---|---|---|---|\n" + "\n".join(runs)
                 + "\n\n## Lettering left out because it would be too small to read\n\n"
                 + ("\n".join(cuts) or "None.") + "\n")
    doc = {
        "name": size_cfg.RENDER, "model": size_cfg.MODEL, "rotation": size_cfg.ROTATION,
        "size": [DW, DH], "flag": list(F.FLAG), "palette": P,
        "notes": [
            "Generated; read by apply_fb2.py.  Paths are relative to this folder.",
            "bg=true: insert the plate as a full-page picture, first (bottom) component.  MMDVM",
            "and WPSD have p0 for that.  replace: overwrite these pictures in place.  New ones go",
            "to the end of the list, the flag code uses raw picture indexes.",
            "new=true components do not exist in src35.  hidden ones have pco == bco.",
            "laps: per page its lanes.  steps: per tick of fxtimer the crops xpic paints; `lap` ticks",
            "are counted, a lane with fewer steps goes round more often.  Crops are",
            "x,y,w,h,source x,source y in `atlas`.  gate: the light runs while this field shows",
            "something other than `idle`; plain: the crops that put the border back afterwards.",
            "meters: per RSSI field and number of lit segments the crops of its bar.  meter: first",
            "digits of the RSSI text -> lit segments.",
            "scroll: per page the fields whose text runs if it has more characters than `limit` and",
            "is wider than `w` in `font`;",
            "room: length of the text component that runs."],
        "blank_flag": "out/pic-flag-blank.png",
        "anim": {"atlas": "out/pic-anim.png", "ms": F.FX_MS, "lap": LAP, "idle": IDLE, "meter": F.METER,
                 "laps": {page: [{"name": lane.name, "gate": lane.gate, "steps": lane.steps,
                                  "plain": lane.plain if lane.gate else []} for lane in pl.lanes]
                          for page, (pl, _) in built.items()},
                 "scroll": {page: pl.scroll for page, (pl, _) in built.items()}},
        "pages": pages,
    }
    with open(os.path.join(F.TOOLS, layout_name), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)
    print(f"{size_cfg.RENDER}: wrote {layout_name}, fields.md, out/ and ../previews/")
    print(f"atlas: {atlas.width}x{atlas.height}, {len(pack.pieces)} pieces")
    for line in cuts:
        print("note: left out", line[2:])
    for p in problems:
        print("WARN", p)
    print("checks:", "OK" if not problems else f"{len(problems)} warning(s)")
    return problems
