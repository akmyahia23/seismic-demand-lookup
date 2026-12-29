# seismic-demand-lookup

Retrieves ASCE 7-22 seismic design parameters for any U.S. location from the U.S. Geological Survey Seismic Design Web
Service, and tabulates them for a list of sites.

Part of a research programme on qualifying recycled-aggregate concrete for structural use in U.S. seismic regions. Related repositories: `rac-test-database`, `rac-strength-reliability`, `cyclic-hysteresis-metrics`, `seismic-demand-lookup`, `us-seismic-exposure`.

## Why

Whether a structural material is acceptable depends on the seismic demand at the site. A screening tool for
recycled-aggregate concrete therefore needs the Seismic Design Category and design spectral accelerations for the site
in question, from the authoritative source.

## Run

```
pip install -r requirements.txt
python -m seismicdemand point --lat 34.05 --lon -118.24
python -m seismicdemand batch data/us_cities.csv --out results
python -m pytest
```

Responses are cached in `data/cache/`, so repeated runs do not query the service again.

## Result from the live service

24 U.S. cities, risk category II, default site class, queried 28 December 2026. All 24 requests returned values.

| City | Ss | S1 | SDS | SD1 | SDC |
|---|---|---|---|---|---|
| Los Angeles, CA | 2.24 | 0.72 | 1.58 | 1.10 | D |
| Reno, NV | 1.79 | 0.59 | 1.31 | 0.93 | D |
| San Francisco, CA | 1.60 | 0.60 | 1.22 | 1.19 | D |
| Seattle, WA | 1.56 | 0.65 | 1.18 | 0.92 | D |
| Salt Lake City, UT | 1.67 | 0.58 | 1.17 | 0.83 | D |
| San Diego, CA | 1.64 | 0.50 | 1.14 | 0.79 | D |
| Anchorage, AK | 1.50 | 0.65 | 1.10 | 1.23 | D |
| Charleston, SC | 1.53 | 0.35 | 0.93 | 0.47 | D |
| Memphis, TN | 1.32 | 0.35 | 0.84 | 0.48 | D |
| Portland, OR | 0.94 | 0.36 | 0.77 | 0.52 | D |
| Las Vegas, NV | 0.64 | 0.19 | 0.52 | 0.32 | D |
| Honolulu, HI | 0.53 | 0.15 | 0.50 | 0.28 | D |
| St. Louis, MO | 0.62 | 0.18 | 0.45 | 0.25 | D |
| Oklahoma City, OK | 0.36 | 0.083 | 0.26 | 0.12 | B |
| Atlanta, GA | 0.24 | 0.093 | 0.21 | 0.13 | B |
| New York, NY | 0.27 | 0.050 | 0.20 | 0.071 | B |
| Boston, MA | 0.26 | 0.055 | 0.20 | 0.077 | B |
| Denver, CO | 0.19 | 0.044 | 0.16 | 0.066 | A |
| Washington, DC | 0.15 | 0.042 | 0.13 | 0.059 | A |
| Chicago, IL | 0.15 | 0.070 | 0.13 | 0.099 | B |
| Dallas, TX | 0.12 | 0.059 | 0.11 | 0.084 | B |
| Beaumont, TX | 0.095 | 0.051 | 0.083 | 0.074 | B |
| Houston, TX | 0.081 | 0.044 | 0.072 | 0.065 | A |
| Miami, FL | 0.048 | 0.021 | 0.043 | 0.029 | A |

Thirteen of the 24 cities fall in Seismic Design Category D, including Charleston, Memphis and St. Louis in the central
and eastern United States.

## Limits

- City coordinates are approximate city-centre points chosen by the author; values vary within a city.
- "Default" site class is the service's option when soil conditions are unknown. A real project uses the measured site class.
- The USGS describes the service as provisional and subject to revision.

## Data

U.S. Geological Survey, Seismic Design Web Services, ASCE 7-22 endpoint,
<https://earthquake.usgs.gov/ws/designmaps/asce7-22.html>. USGS-authored data are in the U.S. public domain.

## Scope and limits

This is research software. It is not a design tool, and nothing it reports is a substitute for the judgment of the licensed engineer responsible for a structure.

