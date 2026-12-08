"""Simulate a user/application adding a file slowly (to test the detector's completion check).

    python scripts/slow_write.py SRC DEST_DIR [--seconds 20] [--tmp-rename]

default: append the file to DEST_DIR/<name> in 8 chunks over --seconds (size/mtime keep changing,
so the detector must wait); --tmp-rename: write DEST_DIR/<name>.tmp slowly, then rename atomically.
"""
import argparse
import os
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dest_dir")
ap.add_argument("--seconds", type=float, default=20)
ap.add_argument("--tmp-rename", action="store_true")
a = ap.parse_args()
data = Path(a.src).read_bytes()
final = Path(a.dest_dir) / Path(a.src).name
target = final.with_name(final.name + ".tmp") if a.tmp_rename else final
n = 8
with open(target, "wb") as fh:
    for i in range(n):
        fh.write(data[i * len(data) // n:(i + 1) * len(data) // n])
        fh.flush()
        print(f"{time.strftime('%H:%M:%S')} wrote chunk {i + 1}/{n} of {target.name} ({fh.tell()} bytes)", flush=True)
        time.sleep(a.seconds / n)
if a.tmp_rename:
    os.replace(target, final)
    print(f"{time.strftime('%H:%M:%S')} renamed {target.name} -> {final.name}", flush=True)
