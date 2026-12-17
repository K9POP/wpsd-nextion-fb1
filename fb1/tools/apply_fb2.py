#!/usr/bin/env python3
"""Build the full fb1 theme (all 10 pages) from src35 + fb_all_layout.json.

Writes ~/downloads/nextion/render/fb1 (fresh copy of src35) and prints the
per-page patch log.  Run `nxwright check` after it.
"""
import json
import os
import re
import shutil
import tomllib

from PIL import Image

SRC = os.path.expanduser("~/downloads/nextion/m17-official/src35")
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.expanduser("~/downloads/nextion/render/fb1")
# pages whose full-page picture already exists (overwrite in place)
FULL_PIC = {"MMDVM": "picture-0000", "WPSD": "picture-0001"}
SKIP_BG = set(FULL_PIC) | {"WPSD", "MMDVM"}
TEXT_KEYS = ("font", "pco", "bco", "xcen", "ycen", "txt_maxl", "txt", "isbr")
META_KEYS = {"type", "new", "note", "pic_png", "replaces"}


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


def apply_page(comps, layout_comps, page_name):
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
    for n, L in layout_comps.items():
        if n in names or not L.get("new"):
            continue
        if L.get("type", "text") != "text":
            print(f"  ! {page_name}: new non-text {n} ignored")
            continue
        newc = {"name": n, "type": "text", "x": L["x"], "y": L["y"], "w": L["w"], "h": L["h"],
                "font": L.get("font", "font-00"), "bco": L["bco"], "pco": L["pco"]}
        if "xcen" in L:
            newc["xcen"] = L["xcen"]
        newc["txt"] = L.get("txt", "")
        newc["txt_maxl"] = L.get("txt_maxl", 20)
        if L.get("isbr"):
            newc["isbr"] = L["isbr"]
        comps.append(newc)
        print(f"  + {page_name}: added {n}")


def main():
    lay = json.load(open(os.path.join(HERE, "fb_all_layout.json")))["pages"]

    if os.path.exists(OUTDIR):
        shutil.rmtree(OUTDIR)
    shutil.copytree(SRC, OUTDIR)
    pics = os.path.join(OUTDIR, "pictures")
    app_path = os.path.join(OUTDIR, "app.toml")
    app_txt = open(app_path).read()
    app = tomllib.loads(app_txt)
    have = list(app["pictures"])
    next_id = max(int(x.split("-")[1]) for x in have) + 1

    # 1. in-place picture replacements (map id -> png) + full-page plates
    for pg, info in lay.items():
        for pid, rel in (info.get("replace_pictures") or {}).items():
            p = os.path.join(HERE, rel)
            if not os.path.exists(p):
                print(f"  ! missing {rel}")
                continue
            Image.open(p).convert("RGB").save(os.path.join(pics, pid + ".png"))
        if pg in FULL_PIC:
            plate = os.path.join(HERE, info.get("plate", f"out/plate-{pg}.png"))
            im = Image.open(plate).convert("RGB")
            assert im.size == (480, 320), (pg, im.size)
            im.save(os.path.join(pics, FULL_PIC[pg] + ".png"))

    # 2. new background pictures appended at END of list (flag numbering!)
    page_files = {}
    for fn in os.listdir(os.path.join(OUTDIR, "pages")):
        if fn.endswith(".page.toml"):
            page_files[fn[:-10]] = os.path.join(OUTDIR, "pages", fn)
    bg_pic = {}
    for pg, info in lay.items():
        if pg in SKIP_BG or not info.get("bg"):
            continue
        pid = f"picture-{next_id:04d}"
        next_id += 1
        plate = os.path.join(HERE, info.get("plate", f"out/plate-{pg}.png"))
        Image.open(plate).convert("RGB").save(os.path.join(pics, pid + ".png"))
        have.append(pid)
        bg_pic[pg] = pid
    if bg_pic:
        lst = "pictures = [\n" + "".join(f'    "{p}",\n' for p in have) + "]"
        app_txt2 = re.sub(r"pictures = \[.*?\]", lst, app_txt, count=1, flags=re.S)
        assert app_txt2 != app_txt
        open(app_path, "w").write(app_txt2)

    # 3. page tomls
    for pg, path in page_files.items():
        d = tomllib.load(open(path, "rb"))
        page, comps = d["page"], d.get("component", [])
        touched = False
        if pg in lay and lay[pg].get("components"):
            rem = set(lay[pg].get("remove") or [])
            if rem:
                keep = [c for c in comps if c["name"] not in rem]
                print(f"  - {pg}: removed {sorted(rem)} ({len(comps)}->{len(keep)})")
                comps = keep
            apply_page(comps, lay[pg]["components"], pg)
            touched = True
        if pg in bg_pic and all(c["name"] != "bg" for c in comps):
            comps.insert(0, {"name": "bg", "type": "picture", "x": 0, "y": 0,
                             "w": 480, "h": 320, "pic": bg_pic[pg]})
            touched = True
        if touched:
            open(path, "w").write(dump_page(page, comps) + "\n")
            print("wrote", pg, len(comps), "components; bg:", bg_pic.get(pg, "-"))

    # 4. DMR.nx: clear the new alias / TG-name fields on page load too
    dmr_nx = os.path.join(OUTDIR, "pages", "DMR.nx")
    if os.path.exists(dmr_nx) and "DMR" in lay:
        txt = open(dmr_nx).read()
        old = 'on DMR.load:\n  t0.txt=""\n  t1.txt=""\n  t2.txt=""\n  t3.txt=""\n  t4.txt=""\n  t5.txt=""\n  t6.txt=""\n  t7.txt=""'
        new = old + '\n  t8.txt=""\n  t9.txt=""\n  t10.txt=""\n  t11.txt=""'
        if old in txt:
            txt = txt.replace(old, new, 1)
            open(dmr_nx, "w").write(txt)
            print("patched DMR.nx load-clear (t8-t11)")


if __name__ == "__main__":
    main()
