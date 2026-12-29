"""Texts that are wider than their box run through it, as on a news ticker.

The panel has no command that measures a text.  For Roboto Mono it is enough to count: every
character is equally wide.  For Jost a text of up to `limit` characters, the box divided by the
widest glyph, W, fits whatever it says.  Of a longer one the panel adds up the widths, once, when the
text is new: spstr finds the place of a character in a list sorted by width.  So a text runs if, and
only if, it would be cut.

The field of the host is only read.  The moving text is in a second text component, MARK + number,
with the same box, font and colours.  It lies below the field in the component list, so when the
page opens the field is on top.  After that whoever was written last is on top: the panel draws a
component alone when its text changes.  A new text of the host therefore shows at once, and gates,
flags, RSSI bars and the UTC row go on reading the whole text in the field.

Marquee does the same steps in the same order as the code scroll_code() writes.
tools/test_scroll.py checks both; change them together.
"""
import fb_plate as F

EVERY = 2           # ticks of fxtimer per step of one character: 0.4 s
HOLD = 6            # steps a text stands still at its beginning
GAP = "    "        # between its end and its beginning
MARK = "mq"         # mq31 runs over t31.  mqt31: the text as it was last time, mqp31: the step,
#                     mqe31: steps of a round, 0 = stands still
COUNT = "mqc"       # int of program.nx: ticks since the last step
SHARED_TEXT, SHARED_GAP = "mqw", "mqg"          # the text as it is shown now; blanks
SHARED_CHAR = "mqs"                             # one character
SHARED_NUMBERS = ("mqn", "mql", "mqx")          # first character shown; characters left; width

# Fields whose texts cannot get too long, so they keep their code: readings with a unit, the names
# of the flag table (test_scroll.py measures all of them), the wrapped message of POCSAG and the
# clock.  The host writes the clock anew every second; it has 17 characters in the C locale.
FIXED = {"MMDVM": {"t2", "loc_tz", "t20", "t21", "t22", "t23"},
         "DMR": {"t4", "t5", "t6", "t7", "t200", "t202"},
         "DStar": {"t3", "t4", "t200"}, "YSF": {"t3", "t4", "t200"},
         **{page: {"t2", "t3", "t200"} for page in ("P25", "NXDN", "M17")}, "POCSAG": {"t1"}}
# Room for free texts, so that the panel does not cut them before they can run.
MAXL = {("MMDVM", "t31"): 64, ("DMR", "t10"): 48, ("DMR", "t11"): 48}


def glyph_widths(font):
    """The printable characters, widest first, and the steps their widths go down in: (number of
    characters that are wider than the next width, by how much).  " and \\ are left out, code would
    have to escape them.  They, and what is not ASCII, count as the widest."""
    chars = [chr(code) for code in range(32, 127) if chr(code) not in '"\\']
    chars.sort(key=lambda ch: (-font.width(ch), ch))
    widths = [font.width(ch) for ch in chars]
    steps = [(n, widths[n - 1] - widths[n]) for n in range(1, len(chars)) if widths[n - 1] > widths[n]]
    return "".join(chars), steps, widths[0], widths[-1]


def text_width(font, text):
    """Width of a text as the panel adds it up."""
    chars, steps, high, low = glyph_widths(font)
    width = 0
    for ch in text:
        at = len(chars.split(ch)[0])
        width += low + sum(more for n, more in steps if at < n)
        if at >= len(chars):
            width += high - low
    return width


def widen(pl):
    for (page, name), maxl in MAXL.items():
        if page == pl.name:
            pl.comps[name]["txt_maxl"] = maxl


def scrollers(pl):
    """Fields of a page that take longer texts than surely fit: name -> limit, width of the box,
    font, room of the running text."""
    out = {}
    for name in F.HOST[pl.name]:
        c = pl.comps.get(name)
        if not c or c.get("hidden") or name in FIXED[pl.name] or name.startswith("utc_"):
            continue
        font = F.pfont(c["font"])
        fit = c["w"] // glyph_widths(font)[2]
        if fit < c["txt_maxl"]:
            # enough to fill the box with narrow letters
            fill = -(-c["w"] // font.width("r"))
            out[name] = {"limit": fit, "w": c["w"], "font": c["font"],
                         "room": min(fill, 2 * c["txt_maxl"] + len(GAP))}
    return out


class Marquee:
    """One field.  step() returns what the running text is set to, or None if it is left alone."""

    def __init__(self, field):
        self.field, self.last, self.at, self.round = field, "", 0, 0

    def fits(self, text):
        return len(text) <= self.field["limit"] or (
            text_width(F.pfont(self.field["font"]), text) <= self.field["w"])

    def step(self, text):
        if text != self.last:
            self.last, self.at = text, -1
            self.round = 0 if self.fits(text) else len(text) + HOLD + len(GAP)
        if self.round > 0:
            self.at += 1
            if self.at >= self.round:
                self.at = 0
            if self.at == 0 or self.at > HOLD:
                return self.window(text)
        return None

    def window(self, text):
        first = max(0, self.at - HOLD)
        left = self.round - HOLD - first            # characters and blanks before it starts again
        if left > len(GAP):
            return text[first:first + left - len(GAP)] + GAP + text
        return GAP[:left] + text


def block(condition, *body):
    return [f"if({condition})", "{"] + ["  " + line for line in body] + ["}"]


def measure_code(name, at, end):
    """Set `end` to 0 if the text of a field fits."""
    font, fit = F.pfont(at["font"]), at["limit"]
    chars, steps, high, low = glyph_widths(font)
    if not steps:                               # a fixed-width font
        return block(f"{end}<={fit}", f"{end}=0")
    n, place, width = (f"{var}.val" for var in SHARED_NUMBERS)
    return [f"{width}=0", *block(
        f"{end}>{fit}", f"for({n}=0;{n}<{end};{n}++)", "{", *("  " + line for line in (
            f"substr {name}.txt,{SHARED_CHAR}.txt,{n},1",
            f'spstr "{chars}",{SHARED_TEXT}.txt,{SHARED_CHAR}.txt,0',
            f"strlen {SHARED_TEXT}.txt,{place}", f"{width}+={low}",
            *(line for count, more in steps for line in block(f"{place}<{count}", f"{width}+={more}")),
            *block(f"{place}>={len(chars)}", f"{width}+={high - low}"))), "}"),
        *block(f"{width}<={at['w']}", f"{end}=0")]


def scroll_code(fields):
    """The same for the panel, for all fields of a page: fields as scrollers() gives them."""
    if not fields:
        return []
    first, left, _ = SHARED_NUMBERS
    code = [f"{COUNT}=0"]
    for name, at in fields.items():
        n = name[1:]
        last, pos, end = f"{MARK}t{n}.txt", f"{MARK}p{n}.val", f"{MARK}e{n}.val"
        code += block(
            f"{name}.txt!={last}", f"{last}={name}.txt", f"strlen {name}.txt,{end}", f"{pos}=-1",
            *measure_code(name, at, end), *block(f"{end}>0", f"{end}+={HOLD + len(GAP)}"))
        code += block(
            f"{end}>0", f"{pos}++", *block(f"{pos}>={end}", f"{pos}=0"),
            *block(f"{pos}==0||{pos}>{HOLD}",
                   f"{first}.val={pos}-{HOLD}", *block(f"{first}.val<0", f"{first}.val=0"),
                   f"{left}.val={end}-{HOLD}-{first}.val",
                   *block(f"{left}.val<={len(GAP)}",
                          f"substr {SHARED_GAP}.txt,{SHARED_TEXT}.txt,0,{left}.val"),
                   *block(f"{left}.val>{len(GAP)}", f"{left}.val-={len(GAP)}",
                          f"substr {name}.txt,{SHARED_TEXT}.txt,{first}.val,{left}.val",
                          f'{SHARED_TEXT}.txt+="{GAP}"'),
                   f"{SHARED_TEXT}.txt+={name}.txt", f"{MARK}{n}.txt={SHARED_TEXT}.txt"))
    return [f"{COUNT}++", *block(f"{COUNT}>={EVERY}", *code)]


def components(comps, fields):
    """The components of a page with those the running texts need."""
    if not fields:
        return comps
    out, texts, numbers = [], {}, list(SHARED_NUMBERS)
    for c in comps:
        if c["name"] in fields:
            n = c["name"][1:]
            run = {k: v for k, v in c.items() if k != "vscope"}
            out.append({**run, "name": MARK + n, "xcen": 0, "txt": "",
                        "txt_maxl": fields[c["name"]]["room"]})
            texts[f"{MARK}t{n}"] = "", c["txt_maxl"]
            numbers += [f"{MARK}p{n}", f"{MARK}e{n}"]
        out.append(c)
    # it also takes the list of characters
    texts[SHARED_TEXT] = "", max(96, max(2 * maxl for _, maxl in texts.values()) + len(GAP))
    texts[SHARED_CHAR] = "", 1
    texts[SHARED_GAP] = GAP, len(GAP)
    return out + [{"name": n, "type": "variable", "sta": 1, "txt": txt, "txt_maxl": maxl}
                  for n, (txt, maxl) in texts.items()] + [
                 {"name": n, "type": "variable", "sta": 0, "val": 0} for n in numbers]
