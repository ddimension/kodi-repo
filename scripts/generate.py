#!/usr/bin/env python3
"""Builds the Pages tree (site/) of the Kodi repository from downloaded addon release zips.

usage: generate.py <zips-dir> <site-dir>
  <zips-dir>  *.zip files of the addons (each <id>/addon.xml inside)
  <site-dir>  output: piers/addons.xml, piers/addons.xml.md5, piers/<id>/<id>-<version>.zip (+ icon/fanart),
              repository.ddimension.zip (stable name) and an index.html
"""
import hashlib, os, re, shutil, sys, zipfile
import xml.etree.ElementTree as ET

REPO_ID = "repository.ddimension"
zips_dir, site = sys.argv[1], sys.argv[2]
piers = os.path.join(site, "piers")
os.makedirs(piers, exist_ok=True)


def read_addon(zpath):
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if re.fullmatch(r"[^/]+/addon\.xml", n)]
        if len(names) != 1:
            sys.exit(f"{zpath}: expected exactly one <id>/addon.xml, found {names}")
        xml = z.read(names[0]).decode("utf-8")
    root = ET.fromstring(xml)
    aid, ver = root.get("id"), root.get("version")
    if names[0] != aid + "/addon.xml":
        sys.exit(f"{zpath}: directory {names[0]} does not match addon id {aid}")
    return aid, ver, xml


def place(zpath, aid, ver):
    d = os.path.join(piers, aid)
    os.makedirs(d, exist_ok=True)
    shutil.copy(zpath, os.path.join(d, f"{aid}-{ver}.zip"))
    with zipfile.ZipFile(zpath) as z:  # Kodi fetches icon/fanart from <datadir>/<id>/
        for asset in ("icon.png", "fanart.jpg"):
            if f"{aid}/{asset}" in z.namelist():
                with open(os.path.join(d, asset), "wb") as f:
                    f.write(z.read(f"{aid}/{asset}"))


# the repository addon itself (source in repository.ddimension/)
repo_zip = os.path.join(zips_dir, "_" + REPO_ID + ".zip")
with zipfile.ZipFile(repo_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for dp, _, fs in os.walk(REPO_ID):
        for fn in sorted(fs):
            p = os.path.join(dp, fn)
            z.write(p, p)
shutil.copy(repo_zip, os.path.join(site, REPO_ID + ".zip"))

entries = {}
for fn in sorted(os.listdir(zips_dir)):
    if fn.endswith(".zip"):
        aid, ver, xml = read_addon(os.path.join(zips_dir, fn))
        if aid in entries:
            sys.exit(f"duplicate addon {aid}")
        entries[aid] = (ver, xml, os.path.join(zips_dir, fn))

parts = []
for aid in sorted(entries):
    ver, xml, zp = entries[aid]
    place(zp, aid, ver)
    parts.append(re.sub(r"^<\?xml[^>]*\?>\s*", "", xml).strip())
    print(f"{aid} {ver}")

addons = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n' + "\n".join(parts) + "\n</addons>\n"
with open(os.path.join(piers, "addons.xml"), "w", encoding="utf-8") as f:
    f.write(addons)
with open(os.path.join(piers, "addons.xml.md5"), "w") as f:
    f.write(hashlib.md5(addons.encode("utf-8")).hexdigest())

rows = "".join(f"<li>{a} {entries[a][0]}</li>" for a in sorted(entries))
with open(os.path.join(site, "index.html"), "w") as f:
    f.write(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>ddimension Kodi Repository</title></head><body>
<h1>ddimension Kodi Repository</h1>
<p>For Kodi 22 (Piers), Android armeabi-v7a. Install <a href="{REPO_ID}.zip">{REPO_ID}.zip</a> via
Add-ons &rarr; Install from zip file.</p><ul>{rows}</ul></body></html>
""")
