#!/usr/bin/env python3
"""Patch step of the 3.5" fb2 build on its own, from the fb2_layout.json that is there already.
build.py does this too, after the generator.  The patcher itself is fb1/tools/apply_fb2.py."""
import fb2_plate        # first: it puts fb1/tools on the module path
import apply_fb2

apply_fb2.apply(fb2_plate.LAYOUT)
