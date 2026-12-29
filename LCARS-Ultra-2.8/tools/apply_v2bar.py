#!/usr/bin/env python3
"""Build the LCARS Ultra project (folder LCARS-Ultra, all 11 pages) from src35 + lcars_layout_v2.json + extra-fonts/.

Run lcars_plate_v2_bar.py first.  Deletes and rewrites
~/downloads/nextion/render/<RENDER> (see size_cfg.py; fresh copy of src35, which is only read) and
prints the per-page patch log.  Run `nxwright check` after it; see notes_lcars-ultra.md.

New pictures go at the END of the list only (the base code uses raw picture
indexes): a blank flag, the transmission panel, page plates, button faces, then the
medium / large versions of plates and faces, and last the atlas of the animation.

Text size: `siz` (0 small, 1 medium, 2 large) is a global int.  WPSD, the first page
after power-up, reads it from EEPROM; every page's load event applies it (fonts, plate,
button faces); MMDVM's SIZE button steps it, stores it and reloads the page.

Transmission panel (DMR and the voice pages): `txtimer` looks at the host's caller field
every 250 ms.  "R " / "N " in front of the call means a station transmits by RF / network;
anything else ("Listening", empty) is idle.  See tx_code().

Animation (all pages): `fxtimer` moves small lights over the plate with `xpic`, two crops
of at most 1,508 px per step.  See fx_code().

Flags: the base project searches its flag table every 400 ms.  guard_flags() lets it do so
only when the caller field has changed.
"""
import json
import os
import re
import shutil
import tomllib

from PIL import Image

from size_cfg import MODEL, RENDER, ROTATION

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "base-src")
EXTRA_FONTS = os.path.join(HERE, "extra-fonts")
OUTDIR = os.path.expanduser("~/downloads/nextion/render/" + RENDER)
UNUSED_FONTS = "ShareTechMono"      # in the base of the other sizes, not part of this theme
BASE_FLAG = (72, 50)
# pages whose full-page picture already exists (overwrite in place)
FULL_PIC = {"MMDVM": "picture-0000", "WPSD": "picture-0001"}
TEXT_KEYS = ("font", "pco", "bco", "xcen", "ycen", "txt_maxl", "txt", "isbr")

TIERS = 3
# EEPROM, 4 bytes: SIZE_MARK + siz.  The mark tells our value from an empty or foreign one.
# Address and mark differ from those of the Matrix theme (860-1007) and lcars3 (1008-1011),
# so a size stored by them on the same panel is not taken over: the first start is small.
SIZE_ADDR, SIZE_MARK = 1012, 1297400000
# The base flag code shows raw picture 287 for one callsign: the first appended picture.
# It must be flag-sized, or a full page plate would be drawn there.
RAW_FLAG = 287
# Global ints of the transmission panel; 0 idle, 1 RF, 2 network
#   tx1 tx2 / txp1 txp2  state of the callers now / at the last tick
#   txsl  caller shown (1, 2)       txn  its state      txf  picture index of the frame
#   txk / txo  what the panel should show / shows (caller * 10 + state, 0 = idle)
TX_INTS = "int tx1=0,tx2=0,txp1=0,txp2=0,txsl=1,txn=0,txk=0,txo=0,txf=0"
# MMDVM fields written by the host.  Global scope: their values survive the page reload of
# the SIZE button (and a visit to Info); the host would only send most of them again later.
HOST_FIELDS = ("t0", "t1", "t2", "t3", "t20", "t21", "t22", "t23", "t30", "t31", "t32")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def fmt_val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(v)
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        return "[" + ", ".join(fmt_val(x) for x in v) + "]"
    raise TypeError(type(v))


def dump_page(page, comps):
    out = ["[page]"]
    for k, v in page.items():
        out.append(f"{k} = {fmt_val(v)}")
    out.append("")
    for c in comps:
        out.append("[[component]]")
        for k, v in c.items():
            out.append(f"{k} = {fmt_val(v)}")
        out.append("")
    return "\n".join(out)


def set_list(app_txt, key, names):
    """Replace a list of app.toml."""
    lst = f"{key} = [\n" + "".join(f'    "{n}",\n' for n in names) + "]"
    new, n = re.subn(r"^%s = \[.*?\]" % key, lst, app_txt, count=1, flags=re.S | re.M)
    assert n == 1, f"app.toml has no {key} list"
    return new


def set_value(app_txt, key, value):
    """Replace a single value of app.toml."""
    new, n = re.subn(r"^%s = .*$" % key, f"{key} = {fmt_val(value)}", app_txt, count=1, flags=re.M)
    assert n == 1, f"app.toml has no {key}"
    return new


def apply_page(comps, layout_comps, page_name, faces, tx_idle):
    """faces: button name -> [[pic, pic2] per tier], as picture ids; tx_idle: picture id."""
    names = {c["name"] for c in comps}
    for c in comps:
        L = layout_comps.get(c["name"])
        if not L:
            continue
        for k in ("x", "y", "w", "h"):
            if k in L:
                c[k] = L[k]
        if c["type"] == "text":
            for k in TEXT_KEYS:
                if k in L:
                    c[k] = L[k]
        if c["name"] in faces:
            c["pic"], c["pic2"] = faces[c["name"]][0]
    for n, L in layout_comps.items():
        if n in names or not L.get("new"):
            continue
        newc = {"name": n, "type": L["type"], "x": L["x"], "y": L["y"], "w": L["w"], "h": L["h"]}
        if L["type"] == "button":
            pic, pic2 = faces[n][0]
            newc.update(sta=2, pic=pic, pic2=pic2, txt="")
        elif L["type"] == "picture":
            newc["pic"] = L.get("pic", tx_idle)      # txpic has none; the flags are blank
        else:
            newc.update(font=L["font"], bco=L["bco"], pco=L["pco"])
            for k in ("xcen", "ycen", "isbr"):
                if k in L:
                    newc[k] = L[k]
            newc["txt"] = L.get("txt", "")
            newc["txt_maxl"] = L.get("txt_maxl", 20)
        comps.append(newc)
        print(f"  + {page_name}: added {n}")
    if page_name == "MMDVM":
        have = {c["name"]: c for c in comps}
        for n in HOST_FIELDS:
            have[n]["vscope"] = 1


# ------------------------------------------------------------- event code ----
def block(condition, body):
    return [f"if({condition})", "{"] + ["  " + line for line in body] + ["}"]


def size_code(layout_comps, plate_comp, plate_ids, faces, font_id):
    """Page load: show the page in tier `siz`.  Small is set too, because the global fields
    of MMDVM keep the font they were given last."""
    code = []
    for tier in range(TIERS):
        body = [f"{plate_comp}.pic=@pic({plate_ids[tier]})"]
        for name, L in layout_comps.items():
            if "fonts" in L:
                body.append(f"{name}.font={font_id[L['fonts'][tier]]}")
            if name in faces:
                pic, pic2 = faces[name][tier]
                body += [f"{name}.pic=@pic({pic})", f"{name}.pic2=@pic({pic2})"]
        code += block(f"siz=={tier}", body)
    return code


def restore_code():
    """Read the stored tier; small if there is none."""
    return ([f"repo sys2,{SIZE_ADDR}", f"sys2-={SIZE_MARK}"]
            + block("sys2<0", ["sys2=0"]) + block(f"sys2>{TIERS - 1}", ["sys2=0"]) + ["siz=sys2"])


def cycle_code():
    """SIZE button: next tier, store it, reload the page."""
    return (["siz++"] + block(f"siz>{TIERS - 1}", ["siz=0"])
            + ["sys2=siz", f"sys2+={SIZE_MARK}", f"wepo sys2,{SIZE_ADDR}", "page MMDVM"])


def colour565(c):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return (r >> 3) << 11 | (g >> 2) << 5 | b >> 3


def tx_load_code(tx):
    """Page load: the page comes up idle (see the component defaults), so start from there."""
    return ["tx1=0", "tx2=0", "txp1=0", "txp2=0", "txsl=1", "txo=0", f"txtimer.tim={tx['period']}"]


def tx_code(tx, idle, frames):
    """txtimer.  Reads the caller fields every tick but writes to the panel only when the
    state changes, plus one picture per tick while a station transmits.  With two callers
    (DMR slots) the one that came last is shown; when it ends, the other one.
    idle: picture id; frames: picture ids with consecutive numbers."""
    code = []
    for i, (fld, at, _) in enumerate(tx["calls"], 1):
        code += [f"tx{i}=0", 'txkey.txt=""', f"substr {fld}.txt,txkey.txt,{at},2"]
        code += block('txkey.txt=="R "', [f"tx{i}=1"]) + block('txkey.txt=="N "', [f"tx{i}=2"])
        code += block(f"tx{i}!=txp{i}", [f"txp{i}=tx{i}", f"txsl={i}"])
    code.append("txn=tx1")
    if len(tx["calls"]) == 2:
        pick = block("txsl==2", ["txn=tx2"])
        code += pick + block("txn==0", ["txsl=3-txsl", "txn=tx1"] + pick)
    code += ["txk=0"] + block("txn>0", ["txk=txsl*10", "txk+=txn"])

    first, last = (int(p.split("-")[1]) for p in (frames[0], frames[-1]))
    source = [[f'txsrc.txt="{t}"', f"txsrc.pco={colour565(c)}"]
              for t, c in (tx["source"][k] for k in ("idle", "R", "N"))]
    change = ["txo=txk", f"txf={first - 1}"]
    change += block("txk==0", [f"txpic.pic=@pic({idle})", f'txmode.txt="{tx["mode"]}"'] + source[0])
    show = []
    for i, (_, _, name) in enumerate(tx["calls"], 1):
        show += block(f"txsl=={i}", [f'txmode.txt="{name}"'])
    show += block("txn==1", source[1]) + block("txn==2", source[2])
    change += block("txk>0", show)
    code += block("txk!=txo", change)
    code += block("txk>0", ["txf++"] + block(f"txf>{last}", [f"txf={first}"]) + ["txpic.pic=txf"])
    return code


def fx_load_code(tracks, period):
    """Page load: every track begins with its first step."""
    code = [f"fxtimer.tim={period}"]
    for i, track in enumerate(tracks):
        code += [f"fxc{i}=0", f"fxs{i}={len(track['steps']) - 1}"]
    return code


def fx_code(tracks, plate, atlas):
    """fxtimer.  Track i counts its ticks in fxc<i>.  On every n-th tick it steps fxs<i>: the
    last cell goes back to rest (cut out of the page plate, whatever its text size) and the
    next one lights up (cut out of the atlas).  A step without a cell only clears the last.
    plate: the component that shows the page plate; atlas: raw picture index."""
    code = []
    for i, track in enumerate(tracks):
        steps, moves = track["steps"], []
        for n, step in enumerate(steps):
            body = []
            if steps[n - 1]:
                x, y, w, h = steps[n - 1][:4]
                body.append(f"xpic {x},{y},{w},{h},{x},{y},{plate}.pic")
            if step:
                x, y, w, h, sx, sy = step
                body.append(f"xpic {x},{y},{w},{h},{sx},{sy},{atlas}")
            moves += block(f"fxs{i}=={n}", body)
        advance = [f"fxc{i}=0", f"fxs{i}++"] + block(f"fxs{i}>{len(steps) - 1}", [f"fxs{i}=0"]) + moves
        tick = [f"fxc{i}++"] + block(f"fxc{i}>={track['every']}", advance)
        # an idle track lies on txpic, which shows the frames while a station transmits
        code += block("txo==0", tick) if track["idle"] else tick
    return code


def last_seen(field):
    """Variable with the caller text the flag code has worked on last: t0 -> last0."""
    return "last" + field[1:]


def guard_flags(page, timer, field):
    """Wrap the event of a flag timer of the base project.  Unguarded it runs through some
    2,400 lines every 400 ms and repaints the flag each time."""
    path = os.path.join(OUTDIR, "pages", page + ".nx")
    src = read(path)
    m = re.search(r"^on %s\.timer:[ \t]*\n(.*?)(?=^on |\Z)" % re.escape(timer), src, re.M | re.S)
    assert m and f"substr {field}.txt," in m[1], f"{page}.nx: {timer} does not read {field}"
    last = last_seen(field)
    body = "\n".join([f"  if({field}.txt!={last}.txt)", "  {", f"  {last}.txt={field}.txt",
                      m[1].rstrip(), "  }"])
    write(path, src[:m.start(1)] + body + "\n\n" + src[m.end():])


def add_event(page, event, code):
    """Put `code` first in an event of the page's .nx file, or append the event."""
    path = os.path.join(OUTDIR, "pages", page + ".nx")
    src = read(path) if os.path.exists(path) else ""
    body = "".join(f"  {line}\n" for line in code)
    m = re.search(r"^on %s:[ \t]*\n" % re.escape(event), src, re.M)
    if m:
        src = src[:m.end()] + body + src[m.end():]
    else:
        src = (src.rstrip("\n") + "\n\n" if src.strip() else "") + f"on {event}:\n{body}"
    write(path, src)


def main():
    layout = json.loads(read(os.path.join(HERE, "lcars_layout_v2.json")))
    lay, anim = layout["pages"], layout["anim"]

    if os.path.exists(OUTDIR):
        shutil.rmtree(OUTDIR)
    shutil.copytree(SRC, OUTDIR)
    # pages of the layout that the base does not have: an empty page each, at the END of the
    # page list (its order is the page number; WPSD must stay 9)
    added = [pg for pg in lay
             if not os.path.exists(os.path.join(OUTDIR, "pages", pg + ".page.toml"))]
    for pg in added:
        write(os.path.join(OUTDIR, "pages", pg + ".page.toml"),
              dump_page({"name": pg, "type": "page", "x": 0, "y": 0, "w": layout["size"][0],
                         "h": layout["size"][1], "bco": "#000000"}, []) + "\n")
    pics = os.path.join(OUTDIR, "pictures")
    app_path = os.path.join(OUTDIR, "app.toml")
    app_txt = read(app_path)
    app = tomllib.loads(app_txt)
    if added:
        app_txt = set_list(app_txt, "pages", list(app["pages"]) + added)
        print("added page", ", ".join(added))
    have = list(app["pictures"])
    next_id = max(int(x.split("-")[1]) for x in have) + 1

    # 0. the flags of the base project, scaled in place (same indexes)
    flag_size, scaled = tuple(layout["flag"]), 0
    for pid in have:
        path = os.path.join(pics, pid + ".png")
        with Image.open(path) as im:
            if im.size != BASE_FLAG or flag_size == BASE_FLAG:
                continue
            big = im.convert("RGB").resize(flag_size, Image.LANCZOS)
        big.save(path)
        scaled += 1
    print(f"scaled {scaled} flags to {flag_size[0]}x{flag_size[1]}")

    # 1. in-place picture replacements (map id -> png), full-page plates included
    for pg, info in lay.items():
        for pid, rel in info["replace_pictures"].items():
            Image.open(os.path.join(HERE, rel)).convert("RGB").save(
                os.path.join(pics, pid + ".png"))

    # 2. new pictures appended at END of list (flag numbering!)
    def append_picture(rel):
        nonlocal next_id
        pid = f"picture-{next_id:04d}"
        next_id += 1
        Image.open(os.path.join(HERE, rel)).convert("RGB").save(os.path.join(pics, pid + ".png"))
        have.append(pid)
        return pid

    blank = append_picture(lay["DMR"]["replace_pictures"]["picture-0019"])
    assert blank == f"picture-{RAW_FLAG:04d}" and have.index(blank) == RAW_FLAG, \
        f"first appended picture is {blank}, the flag code expects index {RAW_FLAG}"
    tx_pages = [pg for pg, info in lay.items() if "tx" in info]
    tx = lay[tx_pages[0]]["tx"]        # the pictures are the same on all of them
    tx_idle = append_picture(tx["idle_png"])
    tx_frames = [append_picture(rel) for rel in tx["frames"]]
    # the frames are shown by raw index, so name and position in the list must agree
    assert all(have.index(p) == int(p.split("-")[1]) for p in tx_frames), "picture list has gaps"
    plate_ids = {pg: [append_picture(info["plates"][0]) if info["bg"] else FULL_PIC[pg]]
                 for pg, info in lay.items()}
    faces = {pg: {n: [[c["replaces"] if "replaces" in c else append_picture(c["faces"][0][0]),
                       append_picture(c["faces"][0][1])]]
                  for n, c in info["components"].items() if "faces" in c}
             for pg, info in lay.items()}
    for pg, info in lay.items():
        plate_ids[pg] += [append_picture(rel) for rel in info["plates"][1:]]
        for n, by_tier in faces[pg].items():
            by_tier += [[append_picture(rel) for rel in pair]
                        for pair in info["components"][n]["faces"][1:]]
    atlas = have.index(append_picture(anim["atlas"]))        # xpic takes the raw index
    print(f"appended {len(have) - len(app['pictures'])} pictures: {len(app['pictures'])}..{len(have) - 1}")

    # 3. fonts: the base's skin fonts, then the extra ones.  The id of a font is its place in
    # the list.  The base's other fonts are dropped; no code may refer to fonts by number,
    # since that would now mean another font.
    for name in os.listdir(os.path.join(OUTDIR, "pages")):
        if name.endswith(".nx"):
            assert not re.search(r"\.font\s*=\s*\d", read(os.path.join(OUTDIR, "pages", name))), \
                f"{name} sets a font by number"
    base = [f for f in app["fonts"] if not f.startswith(UNUSED_FONTS)]
    assert base == [f"font-{i:02d}" for i in range(8)], f"unexpected base fonts {base}"
    for fn in os.listdir(os.path.join(OUTDIR, "fonts")):
        if fn.startswith(UNUSED_FONTS):
            os.remove(os.path.join(OUTDIR, "fonts", fn))
    extra = sorted(fn for fn in os.listdir(EXTRA_FONTS) if fn.endswith(".zi"))
    for fn in extra:
        shutil.copy(os.path.join(EXTRA_FONTS, fn), os.path.join(OUTDIR, "fonts", fn))
    fonts = base + [fn[:-3] for fn in extra]
    font_id = {name: i for i, name in enumerate(fonts)}
    # the base may be made for another panel of the same canvas (2.4" for 2.8", 5.0" for 7.0")
    app_txt = set_value(set_value(app_txt, "screen", MODEL), "rotation", ROTATION)
    write(app_path, set_list(set_list(app_txt, "pictures", have), "fonts", fonts))
    print(f"screen {MODEL}, rotation {ROTATION}")
    print(f"added {len(extra)} fonts: {extra[0]} .. {extra[-1]}")

    # 4. page tomls
    for pg, info in lay.items():
        path = os.path.join(OUTDIR, "pages", pg + ".page.toml")
        d = tomllib.loads(read(path))
        page, comps = d["page"], d.get("component", [])
        apply_page(comps, info["components"], pg, faces[pg], tx_idle)
        if "tx" in info:
            comps.append({"name": "txtimer", "type": "timer"})
        comps.append({"name": "fxtimer", "type": "timer"})
        for field in info.get("keep", {}).values():
            comps.append({"name": last_seen(field), "type": "variable", "sta": 1, "txt": "",
                          "txt_maxl": info["components"][field]["txt_maxl"]})
        if info["bg"]:
            comps.insert(0, {"name": "bg", "type": "picture", "x": 0, "y": 0,
                             "w": layout["size"][0], "h": layout["size"][1],
                             "pic": plate_ids[pg][0]})
        write(path, dump_page(page, comps) + "\n")
        print("wrote", pg, len(comps), "components; plates:", *plate_ids[pg])

    # 5. DMR.nx: clear the new alias / TG-name fields on page load too
    dmr_nx = os.path.join(OUTDIR, "pages", "DMR.nx")
    txt = read(dmr_nx)
    old = "on DMR.load:" + "".join(f'\n  t{i}.txt=""' for i in range(8))
    new = old + "".join(f'\n  t{i}.txt=""' for i in range(8, 12))
    assert old in txt, "DMR.load no longer clears t0-t7 as expected"
    write(dmr_nx, txt.replace(old, new, 1))
    print("patched DMR.nx load-clear (t8-t11)")
    for pg, info in lay.items():
        for timer, field in info.get("keep", {}).items():
            guard_flags(pg, timer, field)
            print(f"{pg}: {timer} works only when {field} changes")

    # MMDVM b1: COMMS opens the recent callers page instead of rebooting
    mmdvm_nx = os.path.join(OUTDIR, "pages", "MMDVM.nx")
    txt = read(mmdvm_nx)
    old = ('on b1.down:\n  printh 2A\n  printh F1\n  print "sudo reboot"\n'
           '  printh FF\n  printh FF\n  printh FF\n')
    assert old in txt, "MMDVM.nx: the reboot event of b1 is not as expected"
    write(mmdvm_nx, txt.replace(old, "on b1.up:\n  page Comms\n", 1))
    print("patched MMDVM.nx b1 (page Comms)")

    # 6. text size
    program = os.path.join(OUTDIR, "program.nx")
    txt = read(program)
    assert txt.startswith("int sys0=0,sys1=0,sys2=0\n"), "program.nx does not start as expected"
    fx_ints = "int " + ",".join(f"fxc{i}=0,fxs{i}=0"      # counter and step of each track
                                for i in range(max(len(info["anim"]) for info in lay.values())))
    write(program, txt.replace("\n", f"\nint siz=0\n{TX_INTS}\n{fx_ints}\n", 1))
    plate_comp = {pg: "bg" if info["bg"] else "p0" for pg, info in lay.items()}
    for pg, info in lay.items():
        if len(info["plates"]) == TIERS:
            add_event(pg, pg + ".load", size_code(info["components"], plate_comp[pg],
                                                  plate_ids[pg], faces[pg], font_id))
    add_event("WPSD", "WPSD.load", restore_code())
    add_event("MMDVM", "b3.up", cycle_code())
    add_event("Comms", "b0.up", ["page MMDVM"])
    print("added the text size code")

    # 7. transmission panel
    for pg in tx_pages:
        add_event(pg, pg + ".load", tx_load_code(lay[pg]["tx"]))
        add_event(pg, "txtimer.timer", tx_code(lay[pg]["tx"], tx_idle, tx_frames))
    print(f"added the transmission panel to {', '.join(tx_pages)}: idle {tx_idle}, "
          f"frames {tx_frames[0]} .. {tx_frames[-1]}")

    # 8. animation
    for pg, info in lay.items():
        add_event(pg, pg + ".load", fx_load_code(info["anim"], anim["period"]))
        add_event(pg, "fxtimer.timer", fx_code(info["anim"], plate_comp[pg], atlas))
        print(f"{pg}: animation", ", ".join(f"{t['name']} ({len(t['steps'])} steps)"
                                            for t in info["anim"]))


if __name__ == "__main__":
    main()
