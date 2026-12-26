"""Data preparation for 'Two Engines of Displacement' (CS7DS4 Assignment 3).

Inputs  (data/raw/):
  IDMC_Internal_Displacement_Conflict-Violence_Disasters.xlsx   IDMC GIDD country x year
  IDMC_GIDD_Disasters_Internal_Displacement_Data.xlsx           IDMC GIDD disaster events (optional)
  population.csv                                                World Bank population (datasets/population)
  ../vendor/i18n-iso-countries/codes.json                       ISO alpha3 -> numeric (for the map)
Output  data/data.json   compact per-country arrays consumed by index.html
"""
import json, os
import pandas as pd

RAW = os.path.join(os.path.dirname(__file__), "data", "raw")
OUT = os.path.join(os.path.dirname(__file__), "data", "data.json")
YEARS = list(range(2009, 2025))  # conflict figures start in 2009

# ---- 1. country x year conflict / disaster figures -------------------------------
cy = pd.read_excel(os.path.join(RAW, "IDMC_Internal_Displacement_Conflict-Violence_Disasters.xlsx"),
                   sheet_name="1_Displacement_data")
cy = cy.rename(columns={
    "Conflict Internal Displacements (Raw)": "c_new",
    "Disaster Internal Displacements (Raw)": "d_new",
    "Conflict Stock Displacement (Raw)": "c_stock",
    "Disaster Stock Displacement (Raw)": "d_stock"})
cy = cy[["ISO3", "Name", "Year", "c_new", "d_new", "c_stock", "d_stock"]]

# ---- 2. population ---------------------------------------------------------------
pop = pd.read_csv(os.path.join(RAW, "population.csv"))
pop = pop[pop.Year.between(YEARS[0], YEARS[-1])]
pop_map = {(r["Country Code"], int(r.Year)): float(r.Value) for _, r in pop.iterrows()}
# Taiwan is not in World Bank data; use UN WPP estimate (constant approx.) so it is not dropped
for y in YEARS:
    pop_map.setdefault(("TWN", y), 23.4e6)

# ---- 3. ISO numeric codes for world-atlas ---------------------------------------
codes = json.load(open(os.path.join(os.path.dirname(__file__), "vendor", "i18n-iso-countries", "codes.json")))
a3_to_num = {c[1]: c[2] for c in codes}
a3_to_num["XKX"] = "XKX"  # Kosovo has no ISO numeric; world-atlas 110m has no id for it either

# ---- 4. hazard breakdown from event file (optional) ------------------------------
HAZ = {"Flood": "F", "Storm": "S", "Drought": "D", "Wildfire": "W", "Extreme Temperature": "T",
       "Mass Movement": "M", "Earthquake": "E", "Volcanic activity": "V"}
haz = {}
ev_path = os.path.join(RAW, "IDMC_GIDD_Disasters_Internal_Displacement_Data.xlsx")
n_events = 0
if os.path.exists(ev_path):
    ev = pd.read_excel(ev_path, sheet_name=0)
    n_events = len(ev)
    ev["h"] = ev["Hazard Type"].map(HAZ).fillna("O")  # O = erosion, wave action, sea level rise, mixed
    g = ev.groupby(["ISO3", "Year", "h"])["Disaster Internal Displacements (Raw)"].sum()
    for (iso, y, h), v in g.items():
        if y in YEARS:
            haz.setdefault(iso, {}).setdefault(h, [0] * len(YEARS))[YEARS.index(y)] = int(v)

# ---- 5. assemble ----------------------------------------------------------------
def arr(sub, col):
    s = sub.set_index("Year")[col]
    return [int(s[y]) if y in s.index and pd.notna(s[y]) else 0 for y in YEARS]

countries = {}
for iso, sub in cy.groupby("ISO3"):
    p = [pop_map.get((iso, y)) for y in YEARS]
    countries[iso] = {
        "name": sub.Name.iloc[0],
        "num": a3_to_num.get(iso),
        "pop": [int(v) if v else None for v in p],
        "c": arr(sub, "c_new"), "d": arr(sub, "d_new"),
        "cs": arr(sub, "c_stock"), "ds": arr(sub, "d_stock"),
        "haz": haz.get(iso, {}),
    }

out = {"years": YEARS, "hazards": list(HAZ.values()) + ["O"], "countries": countries,
       "meta": {"source": "IDMC Global Internal Displacement Database (GIDD), via HDX; population: World Bank WDI",
                "events": n_events}}
json.dump(out, open(OUT, "w"), separators=(",", ":"))

no_pop = [i for i, c in countries.items() if all(v is None for v in c["pop"])]
print(f"{len(countries)} countries/territories, {n_events} events, json {os.path.getsize(OUT)/1024:.0f} KB")
print("no population (excluded from per-capita views):", no_pop)
print("no map id:", [i for i, c in countries.items() if not c["num"]])
tot = cy.groupby("Year")[["c_new", "d_new"]].sum() / 1e6
print(tot.round(1).T.to_string())
