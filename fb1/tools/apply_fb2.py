#!/usr/bin/env python3
"""Patcher of the fb1 and fb2 themes, for every screen size: base project + layout = our project.

A module; build.py in tools/ of the folder to build calls it after the generator.  It copies the
base project src35, which is only read, to ~/downloads/nextion/render/<folder> (what was there is
deleted) and changes the copy: pictures, fonts, page files, event code.  Run `nxwright check` on
the result.

Pictures are replaced in place or added at the END of the list, never in between: the flag code
of the base shows some of them by number, and so does xpic.

Event code added to that of the base:
  - fxtimer on every page moves the lights round the top box, see fx_code(), and on the voice
    pages it paints the RSSI bar, see meter_code();
  - the flag timers search a table of some 2,400 lines every 400 ms.  guard_flags() lets them do
    it only when the caller has changed, and makes sure that no old flag stays behind;
  - fix_flags() corrects that table and adds what it lacks, from flag_table.py.
"""
import json
import os
import re
import shutil
import tomllib

from PIL import Image

import size_cfg
from fb_plate import HOST, P, PANEL_FONTS, TOOLS
from flag_table import FLAGS, NAMES, PREFIXES

SRC = os.path.expanduser("~/downloads/nextion/m17-official/src35")
OUTDIR = os.path.expanduser("~/downloads/nextion/render/" + size_cfg.RENDER)
BASE_FONTS = [f"font-{i:02d}" for i in range(8)]
BASE_FLAG = (72, 50)
BLANK_FLAG = "picture-0019"     # shown while there is no caller
# For one callsign the flag code shows raw picture 287, which the base does not have: it is the
# first one we add.  It must be a blank flag, or a whole page would be drawn there.
RAW_FLAG = 287

BOX_KEYS = ("x", "y", "w", "h")
TEXT_KEYS = ("font", "bco", "pco", "xcen", "ycen", "isbr", "txt", "txt_maxl")

ONE_CALLER = {"FLAGCODE": ("t0", "p1", "t200")}     # timer: caller field, flag, country
FLAG_TIMERS = {"DMR": {"TS1_FLAGCODE": ("t0", "p1", "t200"), "TS2_FLAGCODE": ("t2", "p2", "t202")},
               **dict.fromkeys(("DStar", "YSF", "P25", "NXDN", "M17"), ONE_CALLER)}
# The flag table is a chain of "else if" for each length of prefix, 1, 2, 3, 4 and 6 characters.
# CHAIN: its first line, that length, its entries.  ENTRY: a prefix, picture and country, and what
# stands between them.
CHAIN = re.compile(r"([ \t]*substr t\d\.txt,tolets\d\.txt,\d,(\d)[ \t]*\n)(.*?)"
                   r"(?=\n[ \t]*\}[ \t]*(?:\n|\Z))", re.S)
ENTRY = re.compile(r'(tolets\d\.txt==")([^"]*)("\))[^\n]*(\n\s*\{\s*p\d\.pic=)(\S+)'
                   r'(\s+t20\d\.txt=")([^"]*)"')


# ------------------------------------------------------------------- files ----
def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def nx(page):
    return os.path.join(OUTDIR, "pages", page + ".nx")


def dump_page(page, comps):
    """The text of a .page.toml file.  All values are numbers or strings, as in JSON."""
    blocks = [("[page]", page)] + [("[[component]]", c) for c in comps]
    return "\n".join(head + "\n" + "".join(f"{k} = {json.dumps(v)}\n" for k, v in body.items())
                     for head, body in blocks)


def set_key(app, key, value):
    app, n = re.subn(r"^%s = .*$" % key, f"{key} = {json.dumps(value)}", app, count=1, flags=re.M)
    assert n == 1, f"app.toml has no {key}"
    return app


def set_list(app, key, names):
    lines = "".join(f'    "{name}",\n' for name in names)
    app, n = re.subn(r"^%s = \[.*?\]" % key, f"{key} = [\n{lines}]", app, count=1,
                     flags=re.M | re.S)
    assert n == 1, f"app.toml has no {key} list"
    return app


# -------------------------------------------------------------- components ----
def place(page, comps, layout):
    """Move the components of a page to their places in the layout and add the missing ones."""
    by_name = {c["name"]: c for c in comps}
    for name, new in layout.items():
        if new.get("new"):
            by_name[name] = {"name": name, "type": new["type"], "txt": "", "txt_maxl": 10}
            comps.append(by_name[name])
            print(f"  {page}: added {name}")
        c = by_name[name]
        assert c["type"] == new["type"], f"{page}.{name} is a {c['type']}, not a {new['type']}"
        c.update({k: new[k] for k in BOX_KEYS + TEXT_KEYS if k in new})
        if c["type"] == "text" and "isbr" not in new:
            c.pop("isbr", None)                 # some captions of the base wrap
        if c["type"] == "button":
            c["pic2"] = c["pic"]
    if page == "MMDVM":
        # The host sends most of these once.  Global fields keep them while Info is open.
        for name in HOST[page]:
            by_name[name]["vscope"] = 1


# -------------------------------------------------------------- event code ----
def block(condition, body):
    return [f"if({condition})", "{"] + ["  " + line for line in body] + ["}"]


def add_event(page, event, code):
    """Put code first in an event of the page, or add the event."""
    src = read(nx(page)) if os.path.exists(nx(page)) else ""
    body = "".join(f"  {line}\n" for line in code)
    m = re.search(r"^on %s:[ \t]*\n" % re.escape(event), src, re.M)
    if m:
        src = src[:m.end()] + body + src[m.end():]
    else:
        src = (src.rstrip("\n") + "\n\n" if src.strip() else "") + f"on {event}:\n{body}"
    write(nx(page), src)


def fx_code(steps, atlas):
    """fxtimer.  Each tick paints one step: for both lights one crop of the picture `atlas` per
    edge of the box they lie on.  Steps come in groups of ten, so a tick compares some thirty
    times at most, not once per step."""
    code = ["fxs0++"] + block(f"fxs0>={len(steps)}", ["fxs0=0"])
    for first in range(0, len(steps), 10):
        group = []
        for n in range(first, min(first + 10, len(steps))):
            group += block(f"fxs0=={n}", [f"xpic {crop},{atlas}" for crop in steps[n]])
        code += block(f"fxs0>={first}", block(f"fxs0<{first + 10}", group))
    return code


def meter_code(field, levels, meter, atlas):
    """RSSI bar of a field, painted only when its text has changed.  "-78dBm": the first digit, or
    the first two if it begins with 1, are looked up in `meter`, which gives the lit segments.  An
    empty text, or one it does not know, leaves the bar dark."""
    last = "rssi" + field[1:]
    code = [f"{last}.txt={field}.txt", 'digits.txt=""', f"substr {field}.txt,digits.txt,1,1"]
    code += block('digits.txt=="1"', [f"substr {field}.txt,digits.txt,1,2"]) + ["fxs1=0"]
    for digits, lit in meter.items():
        code += block(f'digits.txt=="{digits}"', [f"fxs1={lit}"])
    for lit, crops in levels.items():
        code += block(f"fxs1=={lit}", [f"xpic {crop},{atlas}" for crop in crops])
    return block(f"{field}.txt!={last}.txt", code)


def guard_flags(page, timer, caller, flag, country):
    """Wrap the event of a flag timer: nothing to do unless the caller has changed.  The table
    leaves flag and country alone when it does not know a prefix, so they are cleared first."""
    src = read(nx(page))
    m = re.search(r"^on %s\.timer:[ \t]*\n(.*?)(?=^on |\Z)" % timer, src, re.M | re.S)
    assert m and f"substr {caller}.txt," in m[1], f"{page}.nx: {timer} does not read {caller}"
    last = "last" + caller[1:]
    head = "".join(f"  {line}\n" for line in (
        f"if({caller}.txt!={last}.txt)", "{", f"{last}.txt={caller}.txt",
        f"{flag}.pic=@pic({BLANK_FLAG})", f'{country}.txt=""'))
    write(nx(page), f"{src[:m.start(1)]}{head}{m[1].rstrip()}\n  }}\n\n{src[m.end():]}")


def fix_flags(page):
    """Compare every entry of the flag table with flag_table.py, and add the prefixes it lacks.
    Returns how many entries were corrected and added."""
    fixed = added = 0

    def chain(m):
        nonlocal fixed, added
        seen = set()

        def entry(e):
            nonlocal fixed
            prefix = PREFIXES.get(e[2], e[2])
            seen.add(prefix)
            picture, country = FLAGS.get(prefix, (e[5], NAMES.get(e[7], e[7])))
            if (prefix, picture, country) == (e[2], e[5], e[7]):
                return e[0]
            fixed += 1
            return f'{e[1]}{prefix}{e[3]}//{country}{e[4]}{picture}{e[6]}{country}"'

        body = ENTRY.sub(entry, m[3])
        like = ENTRY.search(body)               # new entries are written like the first one
        for prefix, (picture, country) in FLAGS.items():
            if len(prefix) == int(m[2]) and prefix not in seen:
                added += 1
                body += (f"\n  }}else if({like[1]}{prefix}{like[3]}//{country}"
                         f'{like[4]}{picture}{like[6]}{country}"')
        return m[1] + body

    src = CHAIN.sub(chain, read(nx(page)))
    assert fixed and added, f"{page}.nx: this is not the flag table of the base"
    write(nx(page), src)
    return fixed, added


def clear_dmr():
    """The load event of DMR empties t0-t7.  t8-t11 are new."""
    old = "on DMR.load:" + "".join(f'\n  t{i}.txt=""' for i in range(8))
    src = read(nx("DMR"))
    assert old in src, "DMR.load does not clear t0-t7 as expected"
    new = old + "".join(f'\n  t{i}.txt=""' for i in range(8, 12))
    write(nx("DMR"), src.replace(old, new, 1))


# -------------------------------------------------------------------- main ----
def apply(layout_name):
    layout = json.loads(read(os.path.join(TOOLS, layout_name)))
    pages, (width, height), flag = layout["pages"], layout["size"], tuple(layout["flag"])
    used = {c["font"] for info in pages.values() for c in info["components"].values() if "font" in c}
    fonts = sorted(used | set(BASE_FONTS))
    # everything needed must be there before the last result is deleted
    for path in [os.path.join(SRC, "app.toml")] + [os.path.join(PANEL_FONTS, f + ".zi") for f in fonts]:
        if not os.path.exists(path):
            raise SystemExit(f"missing: {path}")

    if os.path.exists(OUTDIR):
        shutil.rmtree(OUTDIR)
    shutil.copytree(SRC, OUTDIR)
    app = read(os.path.join(OUTDIR, "app.toml"))
    base = tomllib.loads(app)
    assert base["fonts"] == BASE_FONTS, f"unexpected fonts in src35: {base['fonts']}"
    pictures = list(base["pictures"])

    def picture(name):
        return os.path.join(OUTDIR, "pictures", name + ".png")

    # flags of the base, scaled in place
    scaled = 0
    for name in pictures if flag != BASE_FLAG else ():
        with Image.open(picture(name)) as im:
            if im.size != BASE_FLAG:
                continue
            small = im.convert("RGB").resize(flag, Image.LANCZOS)
        small.save(picture(name))
        scaled += 1
    # pictures of the base we use for something else: full pages, buttons, mode logos
    shutil.copyfile(os.path.join(TOOLS, layout["blank_flag"]), picture(BLANK_FLAG))
    for info in pages.values():
        for name, png in info["replace"].items():
            shutil.copyfile(os.path.join(TOOLS, png), picture(name))

    # new pictures: blank flag, page plates, lights
    def append(png):
        name = f"picture-{len(pictures):04d}"
        assert name not in pictures, f"{name} exists already"
        shutil.copyfile(os.path.join(TOOLS, png), picture(name))
        pictures.append(name)
        return name

    assert len(pictures) == RAW_FLAG, f"src35 has {len(pictures)} pictures, expected {RAW_FLAG}"
    append(layout["blank_flag"])
    plates = {page: append(info["plate"]) for page, info in pages.items() if info["bg"]}
    append(layout["anim"]["atlas"])
    atlas = len(pictures) - 1                   # xpic wants the number in the list

    for name in fonts:      # all of them: the fonts of the base are turned for its own screen
        shutil.copyfile(os.path.join(PANEL_FONTS, name + ".zi"),
                        os.path.join(OUTDIR, "fonts", name + ".zi"))
    app = set_key(set_key(app, "screen", layout["model"]), "rotation", layout["rotation"])
    write(os.path.join(OUTDIR, "app.toml"),
          set_list(set_list(app, "pictures", pictures), "fonts", fonts))
    print(f"{layout['name']}: {scaled} flags scaled, pictures {RAW_FLAG}..{atlas} added, "
          f"fonts {fonts[0]}..{fonts[-1]} ({len(fonts)})")

    program = os.path.join(OUTDIR, "program.nx")
    src = read(program)
    assert src.startswith("int sys0=0,sys1=0,sys2=0\n"), "program.nx does not start as expected"
    write(program, src.replace("\n", "\nint fxs0=0,fxs1=0\n", 1))   # step of the lights, RSSI bar

    clear_dmr()
    for page, info in pages.items():
        path = os.path.join(OUTDIR, "pages", page + ".page.toml")
        doc = tomllib.loads(read(path))
        head, comps = doc["page"], doc["component"]
        head.update(w=width, h=height, bco=P["bg"])
        place(page, comps, info["components"])
        if page in plates:
            comps.insert(0, {"name": "bg", "type": "picture", "x": 0, "y": 0, "w": width,
                             "h": height, "pic": plates[page]})

        def note(name, maxl):
            """A string variable of the page: a text as it was last time, or a scratch one."""
            comps.append({"name": name, "type": "variable", "sta": 1, "txt": "", "txt_maxl": maxl})

        flags = ""
        for timer, (caller, flag_comp, country) in FLAG_TIMERS.get(page, {}).items():
            guard_flags(page, timer, caller, flag_comp, country)
            note("last" + caller[1:], info["components"][caller]["txt_maxl"])
        if page in FLAG_TIMERS:
            flags = ", flag table: {} entries corrected, {} added".format(*fix_flags(page))
        steps = layout["anim"]["laps"][info["lap"]]
        code = fx_code(steps, atlas)
        for field, levels in info["meters"].items():
            code += meter_code(field, levels, layout["anim"]["meter"], atlas)
            note("rssi" + field[1:], info["components"][field]["txt_maxl"])
        if info["meters"]:
            note("digits", 2)
        comps.append({"name": "fxtimer", "type": "timer"})
        write(path, dump_page(head, comps))
        add_event(page, page + ".load", [f"fxtimer.tim={layout['anim']['ms']}"])
        add_event(page, "fxtimer.timer", code)
        print(f"  {page}: {len(comps)} components, lights in {len(steps)} steps, "
              f"RSSI bars: {len(info['meters'])}{flags}")
    print("wrote", OUTDIR)
