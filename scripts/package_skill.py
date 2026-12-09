#!/usr/bin/env python3
"""Build the installable packages from this folder.

  python3 package_skill.py [--out DIR]

Writes aws-architecture.skill (everything, icons included: for your own use) and aws-architecture-lite.skill (no icon files:
safe to hand on; the recipient runs fetch_icons.py download --yes once). Both are zip files with a top-level aws-architecture/
folder, the same layout as the other skills here. .git, caches, .DS_Store and existing .skill files are left out."""
import argparse, os, zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--out", default=ROOT)
a = ap.parse_args()
SKIP_DIRS = {".git", "__pycache__"}
LITE_SKIP = ("assets/icons/aws/", "assets/icons/index.json", "assets/icons/manifest.json")


def build(name, lite):
    path = os.path.join(a.out, name)
    n = 0
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, dn, fs in os.walk(ROOT):
            dn[:] = sorted(d for d in dn if d not in SKIP_DIRS)
            for f in sorted(fs):
                full = os.path.join(dp, f)
                rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
                if f in (".DS_Store", ".gitignore") or f.endswith((".skill", ".pyc")):
                    continue
                if lite and rel.startswith(LITE_SKIP):
                    continue
                z.write(full, "aws-architecture/" + rel)
                n += 1
    print(f"{path}: {n} files, {os.path.getsize(path)/1e6:.1f} MB")


build("aws-architecture.skill", False)
build("aws-architecture-lite.skill", True)
