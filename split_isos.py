#!/usr/bin/env python3
"""Split isochrones.geojson into iso/<fid>.geojson, one file per parish
containing its 4 rings. Handles both FeatureCollection and bare-array
GeoJSON exports from psql."""

import json, os, sys

src = sys.argv[1] if len(sys.argv) > 1 else "isochrones.geojson"
outdir = "iso"
os.makedirs(outdir, exist_ok=True)

with open(src) as f:
    loaded = json.load(f)

# psql's json_agg yields a bare array of features; accept both shapes
if isinstance(loaded, dict) and "features" in loaded:
    fc = loaded
else:
    fc = {"type": "FeatureCollection", "features": loaded}

by_fid = {}
for ft in fc["features"]:
    fid = int(ft["properties"]["parish_fid"])
    by_fid.setdefault(fid, []).append(ft)

n = 0
for fid, feats in by_fid.items():
    with open(os.path.join(outdir, f"{fid}.geojson"), "w") as f:
        json.dump({"type": "FeatureCollection", "features": feats}, f, separators=(",", ":"))
    n += 1

print(f"wrote {n} parish files to {outdir}/")
