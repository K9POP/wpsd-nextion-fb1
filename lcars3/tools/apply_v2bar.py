#!/usr/bin/env python3
"""Build the lcars3 project (all 10 pages) from src35 + lcars_layout_v2.json + extra-fonts/.

Run lcars_plate_v2_bar.py first.  Deletes and rewrites
~/downloads/nextion/render/lcars1v2 (fresh copy of src35, which is only read) and
prints the per-page patch log.  Run `nxwright check` after it; see notes_v3.md.

New pictures go at the END of the list only (the base code uses raw picture
indexes): page plates, then button faces, then the medium / large versions of both.

Text size: `siz` (0 small, 1 medium, 2 large) is a global int.  WPSD, the first page
after power-up, reads it from EEPROM; every page's load event applies it (fonts, plate,
button faces); MMDVM's SIZE button steps it, stores it and reloads the page.
"""
import json
import os
import re
import shutil
import tomllib

from PIL import Image

SRC = os.path.expanduser("~/downloads/nextion/m17-official/src35")
HERE = os.path.dirname(os.path.abspath(__file__))
EXTRA_FONTS = os.path.join(HERE, "extra-fonts")
OUTDIR = os.path.expanduser("~/downloads/nextion/render/lcars1v2")
# pages whose full-page picture already exists (overwrite in place)
FULL_PIC = {"MMDVM": "picture-0000", "WPSD": "picture-0001"}
TEXT_KEYS = ("font", "pco", "bco", "xcen", "ycen", "txt_maxl", "txt", "isbr")

TIERS = 3
# EEPROM, 4 bytes: SIZE_MARK + siz.  The mark tells our value from an empty or foreign one.
# Address and mark differ from the Matrix theme's (860-1007), so a size stored by that theme
# on the same panel is not taken over: the first start is small.
SIZE_ADDR, SIZE_MARK = 1008, 1297300000
# MMDVM fields written by the host.  Global scope: their values survive the page reload of
# the SIZE button (and a visit to Info); the host would only send most of them again later.
HOST_FIELDS = ("t0", "t1", "t2", "t3", "t4", "t5", "t20", "t21", "t22", "t23", "t30", "t31", "t32")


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


def apply_page(comps, layout_comps, page_name, faces):
    """faces: button name -> [[pic, pic2] per tier], as picture ids."""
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
            if "txts" in L:
                body.append(f'{name}.txt="{L["txts"][tier]}"')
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
    lay = json.loads(read(os.path.join(HERE, "lcars_layout_v2.json")))["pages"]

    if os.path.exists(OUTDIR):
        shutil.rmtree(OUTDIR)
    shutil.copytree(SRC, OUTDIR)
    pics = os.path.join(OUTDIR, "pictures")
    app_path = os.path.join(OUTDIR, "app.toml")
    app_txt = read(app_path)
    app = tomllib.loads(app_txt)
    have = list(app["pictures"])
    next_id = max(int(x.split("-")[1]) for x in have) + 1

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
    print(f"appended {len(have) - len(app['pictures'])} pictures: {len(app['pictures'])}..{len(have) - 1}")

    # 3. extra fonts, after the base ones: font-NN must get id NN
    extra = sorted(fn for fn in os.listdir(EXTRA_FONTS) if fn.endswith(".zi"))
    for fn in extra:
        shutil.copy(os.path.join(EXTRA_FONTS, fn), os.path.join(OUTDIR, "fonts", fn))
    fonts = list(app["fonts"]) + [fn[:-3] for fn in extra]
    assert fonts == [f"font-{i:02d}" for i in range(24)], f"unexpected font list {fonts}"
    font_id = {name: i for i, name in enumerate(fonts)}
    write(app_path, set_list(set_list(app_txt, "pictures", have), "fonts", fonts))
    print(f"added {len(extra)} fonts: {extra[0]} .. {extra[-1]}")

    # 4. page tomls
    for pg, info in lay.items():
        path = os.path.join(OUTDIR, "pages", pg + ".page.toml")
        d = tomllib.loads(read(path))
        page, comps = d["page"], d["component"]
        apply_page(comps, info["components"], pg, faces[pg])
        if info["bg"]:
            comps.insert(0, {"name": "bg", "type": "picture", "x": 0, "y": 0,
                             "w": 480, "h": 320, "pic": plate_ids[pg][0]})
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

    # 6. text size
    program = os.path.join(OUTDIR, "program.nx")
    txt = read(program)
    assert txt.startswith("int sys0=0,sys1=0,sys2=0\n"), "program.nx does not start as expected"
    write(program, txt.replace("\n", "\nint siz=0\n", 1))
    for pg, info in lay.items():
        if len(info["plates"]) == TIERS:
            add_event(pg, pg + ".load", size_code(info["components"], "bg" if info["bg"] else "p0",
                                                  plate_ids[pg], faces[pg], font_id))
    add_event("WPSD", "WPSD.load", restore_code())
    add_event("MMDVM", "b3.up", cycle_code())
    print("added the text size code")


if __name__ == "__main__":
    main()
