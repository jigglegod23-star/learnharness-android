#!/usr/bin/env python3
import json, urllib.request
from pathlib import Path

BASE = "https://packages.termux.dev/apt/termux-main/"
INDEXES = ["aarch64", "all"]
lock_path = Path("android/runtime/termux-lock.json")
lock = json.loads(lock_path.read_text())

def stanzas(arch):
    url = f"{BASE}dists/stable/main/binary-{arch}/Packages"
    try:
        text = urllib.request.urlopen(url).read().decode()
    except Exception as e:
        print("skip", url, e); return {}
    out = {}
    for block in text.split("\n\n"):
        f = dict(l.split(": ", 1) for l in block.splitlines() if ": " in l and not l.startswith(" "))
        if "Package" in f:
            out[f["Package"]] = f
    return out

index = {}
for arch in INDEXES:
    index.update(stanzas(arch))

for name, pkg in lock.items():
    new = index.get(name)
    if not new:
        print("MISSING in index:", name); continue
    changed = new["Filename"] != pkg["Filename"]
    for key in pkg:
        if key in new:
            pkg[key] = new[key]
    print(("UPDATED " if changed else "ok      ") + name, new["Filename"])

lock_path.write_text(json.dumps(lock, indent=2) + "\n")
