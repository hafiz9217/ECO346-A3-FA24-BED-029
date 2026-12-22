# ECO346 Assignment 3 — World Solar Power

**Student:** Hafiz Zohaib Arshad  
**Registration:** FA24-BED-029  
**Section:** A  
**Language:** Python

AI-assisted working analysis for review. This is a study draft, not a declaration of independent authorship. The datasets are read directly from the course repository at runtime. The numerical output is reproducible in `code/analysis.py`.

## Run the analysis

```sh
pip install -r requirements.txt
python code/analysis.py
```

## Focus country

`N = 29; k = ((29 - 1) mod 217) + 1 = 29.`  
Row 29 of countries.csv: **Brunei Darussalam (BRN)**.

## Question 1 — Joining the data

2023 countries after filtering: **210**.

| Join key | Map units with values (out of 177) |
| --- | ---: |
| ISO_A3 | 167 |
| ISO_A3_EH | 169 |
| ADM0_A3 | 167 |

Best key: **ISO_A3_EH**.

Map units with no value, excluding Antarctica:

- Western Sahara
- French Southern and Antarctic Lands
- Lesotho
- Ukraine
- Northern Cyprus
- Somaliland
- Kosovo

Data rows with no corresponding map unit: **41**.

Focus country: Brunei Darussalam, 2023 solar share **0.0%**; it **has a map unit**.

**Explanation (draft):** Norway and France have -99 instead of their usual country codes in ISO_A3. The ISO_A3_EH column gives them NOR and FRA, so both match the solar data. Most unmatched data rows are small islands and countries. The world map is drawn at a small scale, so these places are often too small to appear as separate map units.

![Solar share of electricity in 2023](figures/q1_solar_2023_equal_earth.svg)

## Question 2 — Projection comparison

Area shares excluding Antarctica, in percent, rounded to one decimal place.

| Continent | Web Mercator | Equal Earth |
| --- | ---: | ---: |
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |

**Explanation (draft):** Equal Earth is better for this choropleth because it keeps land areas in the right proportions. Africa covers 10.2% of the map area in Web Mercator but 22.2% in Equal Earth. Europe covers 31.1% in Web Mercator and 17.1% in Equal Earth. Web Mercator makes areas farther from the equator look larger, which can give a misleading impression of the solar data.

![Web Mercator and Equal Earth comparison](figures/q2_projection_comparison.svg)

## Question 3 — Mapping change

| Statistic | Result |
| --- | ---: |
| Map units having data in both years | 169 |
| Map units showing a fall | 1 |
| Map units showing an increase | 148 |
| Map units with zero change | 20 |
| Largest increase among map units | Palestine, 40.0 percentage points |
| Focus-country change (Brunei) | 0.0 percentage points |

Across the full country data, including countries without a map unit, Cook Islands increased by 50.0 percentage points. The largest increase among units that can actually be mapped is Palestine.

Palette: **diverging**, centered at zero.

**Explanation (draft):** I would use a diverging color palette because the change can be positive, negative or zero. There are 148 increases, one decrease and 20 countries with no change. The middle color represents zero, and the colors on either side distinguish increases from decreases. A sequential palette would mainly show differences from low to high rather than clearly separating the direction of change.

![Change in solar share from 2013 to 2023](figures/q3_solar_change_2013_2023.svg)

## Bonus — Population cartogram

The cartogram starts at geographic representative points, resizes circles with area proportional to 2023 WDI population, and moves circles apart to reduce overlaps. Only units with population and map geometry can be located (169 map units); 7 map units have no population value. Circle color represents solar share, and circles with no solar value are gray.

**Explanation (draft):** The cartogram gives more space to countries with larger populations, such as India and China. Countries such as Canada and Australia have large areas of land but fewer people, so their circles are smaller. This helps compare the solar share of electricity with the size of each country’s population, rather than with its land area.

![Population Dorling cartogram](figures/bonus_population_dorling.svg)
