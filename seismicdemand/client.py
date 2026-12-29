"""Client for the U.S. Geological Survey Seismic Design Web Service (ASCE 7-22).

Service documentation: https://earthquake.usgs.gov/ws/designmaps/asce7-22.html
The USGS labels the service provisional and subject to revision. Values returned here are for
research and comparison, and are not a substitute for the engineer of record's determination.
"""
from __future__ import annotations

import hashlib
import json
import os

import requests

URL = "https://earthquake.usgs.gov/ws/designmaps/asce7-22.json"
RISK_CATEGORIES = ("I", "II", "III", "IV")
SITE_CLASSES = ("A", "B", "BC", "C", "CD", "D", "DE", "E", "Default")
KEYS = ("pgam", "ss", "s1", "sms", "sm1", "sds", "sd1", "sdc", "tl", "ts", "t0")


def fetch(latitude: float, longitude: float, risk_category: str = "II", site_class: str = "Default",
          cache_dir: str | None = None, session=None, timeout: int = 60) -> dict:
    """Return the full JSON response, reading from / writing to cache_dir when given."""
    if risk_category not in RISK_CATEGORIES:
        raise ValueError(f"risk_category must be one of {RISK_CATEGORIES}")
    if site_class not in SITE_CLASSES:
        raise ValueError(f"site_class must be one of {SITE_CLASSES}")
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError("latitude/longitude out of range")
    params = dict(latitude=round(latitude, 4), longitude=round(longitude, 4), riskCategory=risk_category,
                  siteClass=site_class, title="seismic-demand-lookup")
    path = None
    if cache_dir:
        key = hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest()[:16]
        path = os.path.join(cache_dir, f"asce7-22_{key}.json")
        if os.path.exists(path):
            with open(path, encoding="utf8") as fh:
                return json.load(fh)
    r = (session or requests).get(URL, params=params, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    if path:
        os.makedirs(cache_dir, exist_ok=True)
        with open(path, "w", encoding="utf8") as fh:
            json.dump(data, fh)
    return data


def design_values(response: dict) -> dict:
    """Pull the design parameters out of a service response."""
    status = response.get("request", {}).get("status")
    if status != "success":
        raise ValueError(f"service did not report success: {status}")
    d = response["response"]["data"]
    return {k: d.get(k) for k in KEYS}


def demand_band(sdc: str | None) -> str:
    """Plain-language band for a Seismic Design Category."""
    if sdc in ("A", "B"):
        return "low"
    if sdc == "C":
        return "moderate"
    if sdc in ("D", "E", "F"):
        return "high"
    return "undetermined"
