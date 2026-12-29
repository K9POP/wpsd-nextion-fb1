#!/usr/bin/env python3
"""Build fb2 for the screen of this folder: plates, previews and layout, then the project in
~/downloads/nextion/render/<folder>.

This file is the same in all fb2 folders.  size_cfg.py next to it describes the screen, the code
is in fb2-3.5/tools and fb1/tools.  Exit code 1 if the generator printed a WARN."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for theme in ("fb2-3.5", "fb1"):                                        # after HERE: size_cfg.py is ours
    sys.path.append(os.path.join(HERE, "..", "..", theme, "tools"))

import apply_fb2        # noqa: E402
import fb2_plate        # noqa: E402

problems = fb2_plate.main()
apply_fb2.apply(fb2_plate.LAYOUT)
sys.exit(1 if problems else 0)
