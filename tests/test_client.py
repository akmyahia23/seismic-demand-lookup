import glob
import json
import os

import pytest

from seismicdemand.client import demand_band, design_values, fetch

CACHE = os.path.join(os.path.dirname(__file__), "..", "data", "cache")


class FakeSession:
    def __init__(self, payload): self.payload, self.calls = payload, 0
    def get(self, url, params=None, timeout=None):
        self.calls += 1
        payload = self.payload
        class R:
            def raise_for_status(self): pass
            def json(self): return payload
        return R()


OK = {"request": {"status": "success"}, "response": {"data": {"pgam": 0.5, "ss": 1.5, "s1": 0.6, "sms": 1.8, "sm1": 0.9,
                                                              "sds": 1.2, "sd1": 0.6, "sdc": "D", "tl": 8, "ts": 0.5, "t0": 0.1}}}


def test_design_values_extracted():
    v = design_values(OK)
    assert v["sds"] == 1.2 and v["sdc"] == "D"


def test_failure_status_raises():
    with pytest.raises(ValueError):
        design_values({"request": {"status": "error"}, "response": {}})


def test_invalid_inputs_rejected():
    with pytest.raises(ValueError):
        fetch(34, -118, risk_category="V")
    with pytest.raises(ValueError):
        fetch(134, -118)


def test_cache_prevents_second_request(tmp_path):
    s = FakeSession(OK)
    fetch(34, -118, cache_dir=str(tmp_path), session=s)
    fetch(34, -118, cache_dir=str(tmp_path), session=s)
    assert s.calls == 1


def test_demand_bands():
    assert [demand_band(x) for x in ("A", "C", "D", None)] == ["low", "moderate", "high", "undetermined"]


@pytest.mark.skipif(not glob.glob(os.path.join(CACHE, "*.json")), reason="no cached USGS responses present")
def test_cached_real_responses_parse():
    for f in glob.glob(os.path.join(CACHE, "*.json")):
        with open(f, encoding="utf8") as fh:
            v = design_values(json.load(fh))
        assert v["sds"] is not None and v["sdc"] in ("A", "B", "C", "D", "E", "F")
