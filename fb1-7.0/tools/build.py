#!/usr/bin/env python3
"""Build fb1 for the screen of this folder: plates, previews and layout, then the project in
~/downloads/nextion/render/<folder>.

This file is the same in all fb1 folders.  size_cfg.py next to it describes the screen, the code
is in fb1/tools.  Exit code 1 if the generator printed a WARN."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "..", "fb1", "tools"))     # after HERE: size_cfg.py is ours

import apply_fb2        # noqa: E402
import fb_plate_all     # noqa: E402

problems = fb_plate_all.main()
apply_fb2.apply(fb_plate_all.LAYOUT)
sys.exit(1 if problems else 0)
