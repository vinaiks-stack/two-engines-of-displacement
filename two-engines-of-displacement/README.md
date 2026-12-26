# Two Engines of Displacement

CS7DS4 / CSU44065 Data Visualization, Assignment 3. Shreshtha Vinaik (25371819).

An interactive D3.js visualisation of internal displacement caused by conflict and by disasters, per country, 2009 to 2024, using IDMC's Global Internal Displacement Database.

**Open the visualisation:** `index.html` (a single self contained file; it works offline in any modern browser).

## Views
* **Scatter plot**: conflict against disaster displacement per 1,000 people per year (log scales). The background 3 by 3 grid is the legend of the map.
* **Bivariate map**: the same nine classes on a world map.
* **Mirrored timeline**: conflict above the line, disasters below, split by hazard. Drag to filter years.
* **Detail panel**: totals, rates, class and hazard breakdown for the selected country.

Hover to highlight, click to select, drag on the timeline to filter years, use the search box, toggle per capita or absolute, press Reset or Escape to clear.

## Rebuild from the raw data
```
pip install pandas openpyxl
python prep.py     # data/raw/*.xlsx + population.csv  ->  data/data.json
python build.py    # src/index.html + vendor libraries + data  ->  index.html (dist/index.html)
```
`vendor/` holds the npm packages used: d3@7, topojson-client@3, world-atlas@2, i18n-iso-countries@7.

## Data sources
* Internal Displacement Monitoring Centre (IDMC), Global Internal Displacement Database: `IDMC_Internal_Displacement_Conflict-Violence_Disasters.xlsx` and `IDMC_GIDD_Disasters_Internal_Displacement_Data.xlsx`, downloaded from the Humanitarian Data Exchange (data.humdata.org).
* World Bank population (SP.POP.TOTL), from github.com/datasets/population.
* Country boundaries: Natural Earth 1:110m via world-atlas.
