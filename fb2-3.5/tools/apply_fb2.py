"""Patcher of fb2: the one of the kit, fb1/tools/apply_fb2.py, with the lights and the clock of fb2.

build.py finds this module before the kit's, because fb2-3.5/tools comes first on its path; the size
folders have the same build.py.  The kit does the pictures, fonts, components, flags and RSSI
bars.  What is different here:
  - fxtimer moves the lanes of a page (fb2_fx.py), each behind its gate;
  - pages without lanes (Info, WPSD) have no fxtimer;
  - on MMDVM fxtimer also works out the UTC row (fb2_clock.py);
  - texts that are too long for their box run through it (fb2_scroll.py).
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import tomllib

import fb2_clock
import fb2_scroll
from fb_plate import REPO, TOOLS

_spec = importlib.util.spec_from_file_location(
    "kit_apply", os.path.join(REPO, "fb1", "tools", "apply_fb2.py"))
kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kit)

GATE, LIT = "fxs2", "fxs{}"     # int variables: gate open; the lane painted a light last time
FIRST_LIT = 3
STEP, OWN_STEP = "fxs0", "fxt{}"       # int variables: tick of the lap; that of a shorter lap


def chain(steps, atlas, step=STEP):
    """Paint one step of a lane.  Steps come in groups of ten, so a tick compares some thirty
    times at most, not once per step."""
    code = []
    for first in range(0, len(steps), 10):
        group = []
        for n in range(first, min(first + 10, len(steps))):
            group += kit.block(f"{step}=={n}", [f"xpic {crop},{atlas}" for crop in steps[n]])
        code += kit.block(f"{step}>={first}", kit.block(f"{step}<{first + 10}", group))
    return code


def own_steps(lanes, lap):
    """Lengths of the shorter laps -> the variable that counts them."""
    return {n: OWN_STEP.format(i) for i, n in
            enumerate(sorted({len(lane["steps"]) for lane in lanes} - {lap}))}


def fx_code(lanes, atlas, idle, lap):
    """The event of fxtimer.  All pages count the same ticks, fxs0.  Lanes with a shorter lap take
    the remainder."""
    if not lanes:
        return []
    code = ["fxs0++"] + kit.block(f"fxs0>={lap}", ["fxs0=0"])
    own = own_steps(lanes, lap)
    code += [f"{step}=fxs0%{n}" for n, step in own.items()]
    gated = 0
    for lane in lanes:
        paint = chain(lane["steps"], atlas, own.get(len(lane["steps"]), STEP))
        if not lane["gate"]:
            code += paint
            continue
        field, lit = lane["gate"], LIT.format(FIRST_LIT + gated)
        gated += 1
        code += [f"{GATE}=1"]
        for text in ("", *idle):
            code += kit.block(f'{field}.txt=="{text}"', [f"{GATE}=0"])
        code += kit.block(f"{GATE}==1", paint)
        # the call is over: the plain border once
        code += kit.block(f"{GATE}==0&&{lit}==1", [f"xpic {crop},{atlas}" for crop in lane["plain"]])
        code += [f"{lit}={GATE}"]
    return code


def event(page, name):
    """The code of an event, "" if the page has none."""
    m = re.search(r"^on %s:[ \t]*\n(.*?)(?=^on |\Z)" % re.escape(name), kit.read(kit.nx(page)),
                  re.M | re.S)
    return m[1] if m else ""


def drop_timer(page):
    """Take fxtimer off a page that has nothing to move."""
    src = re.sub(r"^on fxtimer\.timer:[ \t]*\n.*?(?=^on |\Z)", "", kit.read(kit.nx(page)),
                 flags=re.M | re.S)
    src = re.sub(r"^  fxtimer\.tim=\d+\n", "", src, flags=re.M)
    src = re.sub(r"^on [\w.]+:[ \t]*\n\s*(?=^on |\Z)", "", src, flags=re.M)     # empty events
    kit.write(kit.nx(page), src.rstrip("\n") + "\n" if src.strip() else "")


def edit_components(page, change):
    path = os.path.join(kit.OUTDIR, "pages", page + ".page.toml")
    doc = tomllib.loads(kit.read(path))
    kit.write(path, kit.dump_page(doc["page"], change(doc["component"])))


def apply(layout_name):
    with open(os.path.join(TOOLS, layout_name), encoding="utf-8") as fh:
        anim = json.load(fh)["anim"]
    laps, idle, lap = anim["laps"], anim["idle"], anim["lap"]
    kit.fx_code = lambda lanes, atlas: fx_code(lanes, atlas, idle, lap)
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            kit.apply(layout_name)
    finally:                                    # "steps" are lanes here
        print(re.sub(r"lights in (\d+) steps", r"lanes: \1", said.getvalue()), end="")

    lits = max(sum(bool(lane["gate"]) for lane in lanes) for lanes in laps.values())
    program = os.path.join(kit.OUTDIR, "program.nx")
    src, old = kit.read(program), "int fxs0=0,fxs1=0\n"
    assert old in src, "program.nx: the variables of the kit are not where they were"
    names = [GATE] + [LIT.format(FIRST_LIT + i) for i in range(lits)] + [fb2_scroll.COUNT]
    names += sorted({step for lanes in laps.values() for step in own_steps(lanes, lap).values()})
    kit.write(program, src.replace(old, old + "int " + ",".join(f"{n}=0" for n in names) + "\n", 1))

    for page, lanes in laps.items():
        if not lanes:
            drop_timer(page)
            edit_components(page, lambda comps: [c for c in comps if c["name"] != "fxtimer"])
    for page, fields in anim["scroll"].items():
        if fields:
            assert laps[page], f"{page}: running texts need fxtimer"
            kit.add_event(page, "fxtimer.timer", fb2_scroll.scroll_code(fields))
            edit_components(page, lambda comps: fb2_scroll.components(comps, fields))
    kit.add_event("MMDVM", "fxtimer.timer", fb2_clock.utc_code())
    edit_components("MMDVM", lambda comps: comps + [
        {"name": n, "type": "variable", "sta": 1, "txt": "", "txt_maxl": maxl}
        for n, maxl in fb2_clock.TEXT_VARS.items()] + [
        {"name": n, "type": "variable", "sta": 0, "val": 0} for n in fb2_clock.NUMBER_VARS])

    print("event code, bytes: page, fxtimer, whole page")
    for page in laps:
        print(f"  {page:7}{len(event(page, 'fxtimer.timer').encode()):8}"
              f"{len(kit.read(kit.nx(page)).encode()):8}")
