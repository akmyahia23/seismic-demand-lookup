"""Command line.

    python -m seismicdemand point --lat 34.05 --lon -118.24
    python -m seismicdemand batch data/us_cities.csv --out results
"""
import argparse
import os
import time

import pandas as pd

from .client import demand_band, design_values, fetch


def cmd_point(a):
    v = design_values(fetch(a.lat, a.lon, a.risk, a.site, cache_dir=a.cache))
    print(f"ASCE 7-22, risk category {a.risk}, site class {a.site}, ({a.lat}, {a.lon})")
    for k, val in v.items():
        print(f"  {k:5s} {val}")
    print(f"  demand band: {demand_band(v['sdc'])}")


def cmd_batch(a):
    cities = pd.read_csv(a.cities)
    rows = []
    for _, c in cities.iterrows():
        try:
            v = design_values(fetch(float(c.latitude), float(c.longitude), a.risk, a.site, cache_dir=a.cache))
            rows.append({"city": c.city, "state": c.state, "latitude": c.latitude, "longitude": c.longitude, **v,
                         "demand_band": demand_band(v["sdc"])})
        except Exception as e:
            rows.append({"city": c.city, "state": c.state, "latitude": c.latitude, "longitude": c.longitude, "error": str(e)})
        time.sleep(a.pause)
    df = pd.DataFrame(rows)
    os.makedirs(a.out, exist_ok=True)
    df.to_csv(os.path.join(a.out, "design_values_by_city.csv"), index=False)
    ok = df[df.get("sdc").notna()] if "sdc" in df else df.iloc[0:0]
    print(f"locations requested: {len(df)}   returned values: {len(ok)}")
    print(ok.sort_values("sds", ascending=False)[["city", "state", "ss", "s1", "sds", "sd1", "sdc", "demand_band"]].to_string(index=False))
    print("\nlocations by Seismic Design Category:")
    print(ok["sdc"].value_counts().sort_index().to_string())


def main(argv=None):
    ap = argparse.ArgumentParser(prog="seismicdemand")
    ap.add_argument("--risk", default="II"); ap.add_argument("--site", default="Default")
    ap.add_argument("--cache", default="data/cache", help="folder for cached service responses")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("point"); p.add_argument("--lat", type=float, required=True); p.add_argument("--lon", type=float, required=True)
    p.set_defaults(func=cmd_point)
    p = sub.add_parser("batch"); p.add_argument("cities"); p.add_argument("--out", default="results")
    p.add_argument("--pause", type=float, default=0.3, help="seconds between requests")
    p.set_defaults(func=cmd_batch)
    a = ap.parse_args(argv); a.func(a)


if __name__ == "__main__":
    main()
