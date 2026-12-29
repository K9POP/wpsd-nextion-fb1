#!/bin/bash
# Rebuild FB2 for every screen size (2.4 / 2.8 / 3.2 / 4.3 / 5.0 / 7.0): generator -> check -> hmi -> tft
cd /home/zacquel/builds/github/wpsd-nextion-fb1 || exit 1
NX=~/builds/nxvenv/bin/nxwright
for D in fb2-2.4 fb2-2.8 fb2-3.2 fb2-4.3 fb2-5.0 fb2-7.0; do
  R=~/downloads/nextion/render/$D
  echo "=== $D build.py"
  python3 $D/tools/build.py > /tmp/build_$D.log 2>&1
  rc=$?
  echo "  build.py exit=$rc  $(grep -c WARN /tmp/build_$D.log) WARN  $(grep 'checks:' /tmp/build_$D.log | tail -1)"
  if [ $rc -ne 0 ]; then echo "$D BUILD_FAIL"; tail -3 /tmp/build_$D.log; continue; fi
  $NX check $R 2>&1 | tail -1
  mkdir -p $D/source $D/hmi $D/tft
  rsync -a --delete $R/ $D/source/
  $NX build $D/source $D/hmi/$D.hmi --overwrite --no-lock --no-backup 2>&1 | tail -1
  $NX compile $D/source $D/tft/$D.tft --overwrite 2>&1 | tail -1
done
echo ALL_SIZES_DONE
