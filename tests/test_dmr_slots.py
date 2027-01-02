"""The talker aliases of the DMR page stand in the row of their time slot, in every theme of this repo.

    ~/builds/nxvenv/bin/nxwright test tests                       all themes
    THEME=fb2-4.3 ~/builds/nxvenv/bin/nxwright test tests         one of them

MMDVMHost and Display-Driver write the alias of slot 1 to t8 and that of slot 2 to t9 (Nextion.cpp, writeDMRTAInt).  The names
are the protocol, so a theme may only choose the place.  sendTGName() of Display-Driver writes names of talkgroups into the same
two fields, crossed; that is another feature and says nothing about the aliases.

A field is where its component is.  The Matrix-Colors themes keep the texts in variables and paint them with xstr: there it is
where the code paints it, at every place that does."""
import glob
import os
import re
import tomllib
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XSTR = re.compile(r"^\s*xstr \d+,(\d+),(?:[^,\n]+,){8,9}(t\d+)\.txt\s*$", re.M)


def themes():
    """Folder of each theme that has a DMR page."""
    found = glob.glob(os.path.join(REPO, os.environ.get("THEME") or "*", "source", "pages", "DMR.page.toml"))
    return sorted(os.path.dirname(os.path.dirname(os.path.dirname(path))) for path in found)


def tops(theme):
    """Field -> the y of every place that shows it."""
    pages = os.path.join(theme, "source", "pages")
    with open(os.path.join(pages, "DMR.page.toml"), "rb") as fh:
        shown = {c["name"]: {c["y"]} for c in tomllib.load(fh)["component"] if c["type"] == "text"}
    with open(os.path.join(pages, "DMR.nx"), encoding="utf-8") as fh:
        for y, field in XSTR.findall(fh.read()):
            shown.setdefault(field, set()).add(int(y))
    return shown


class DmrSlots(unittest.TestCase):
    def test_there_are_themes(self):
        self.assertTrue(themes(), "no source/pages/DMR.page.toml found")

    def test_alias_is_in_the_row_of_its_slot(self):
        for theme in themes():
            with self.subTest(theme=os.path.basename(theme)):
                at = tops(theme)
                self.assertLessEqual({"t0", "t2", "t8", "t9"}, set(at), "a field is not shown")
                first, second = at["t0"], at["t2"]              # the callers of slot 1 and 2
                self.assertLess(max(first), min(second), "slot 1 is not above slot 2")
                for y in at["t8"]:
                    self.assertTrue(max(first) <= y < min(second), f"t8 at y {y} is not in the row of slot 1")
                for y in at["t9"]:
                    self.assertGreaterEqual(y, max(second), f"t9 at y {y} is not in the row of slot 2")

    def test_running_texts_are_where_their_fields_are(self):
        """fb2: mq8 and mq9 show a long alias while it runs, in the place of t8 and t9."""
        for theme in themes():
            at = tops(theme)
            for field in ("t8", "t9"):
                runner = "mq" + field[1:]
                if runner in at:
                    with self.subTest(theme=os.path.basename(theme), field=field):
                        self.assertEqual(at[runner], at[field])


if __name__ == "__main__":
    unittest.main()
