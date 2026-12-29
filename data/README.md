# Data

## Raw files in this repository (`data/raw`)

| File | Content | Source |
|---|---|---|
| `ris_township_births_deaths.xls` | Births, deaths, marriages and divorces by township and year, 2007–2024, one sheet per year | Ministry of the Interior, Department of Household Registration, https://www.ris.gov.tw |
| `ris_township_pop_by_age.xls` | Population by single year of age and township | same |
| `deaths_township_month.csv` | Deaths by township and month of registration, 2018–2024 | Ministry of the Interior open data API, ODRP010 and ODRP060 |
| `deaths_township_age_cause.csv` | Deaths by township: all causes, aged 70+, heart and lung disease, 2008–2024. Summed from the original file | Ministry of Health and Welfare, https://data.gov.tw/dataset/46077 |
| `heat_illness_visits.csv` | Daily emergency visits for heat illness by county and age group, 2011–2024. Summed over sex | Health Promotion Administration, https://data.gov.tw/dataset/157637 |
| `income_village_2024.csv` | Income tax statistics by village, income year 2024 | Fiscal Information Agency, https://www.fia.gov.tw |
| `income_township_2012_2023.csv` | The same series for 2012–2023, already averaged over villages | same |
| `rain_power.csv` | Monthly rainfall, MERRA-2 grid | NASA POWER, https://power.larc.nasa.gov |
| `township_station_distance.csv` | Distance from each township to the nearest weather station, made for my proposal from the station list of the Central Weather Administration | https://codis.cwa.gov.tw |

## Files you have to get yourself

- TCCIP gridded observed daily maximum temperature, version 2, daily, one CSV per year (觀測_日資料_臺灣_最高溫). Free after registration at https://tccip.ncdr.nat.gov.tw. I do not share the grid here. `data/derived` only contains averages per township and county that I calculated from it. If you need the original values, please request them from TCCIP.
- Village boundaries (村里界圖) of the Ministry of the Interior, version December 2025, with population per village.

## Problems I found, and what the code does

- In 2010 and 2014 five counties became special municipalities. The code links townships over time by name (`common.py`). 三民鄉 (now 那瑪夏區) and 三民區 in Kaohsiung are different places.
- In the monthly deaths, 三民區 and 鳳山區 in Kaohsiung are split into two registration offices at the beginning of the series. The code adds them up. March 2022 is missing in the API.
- The monthly deaths count the month of registration, not the day of death.
- The level of the income series changes in 2019 in all townships. The code uses the geometric mean of all years, so that only the relative position of a township matters.
- The heat illness system does not cover all hospitals. Compare counties with care.
- Kinmen and Lienchiang are outside the temperature grid and are left out.
- The sum of all townships equals the national number of deaths in every year. `02_panel.py` stops if it does not.
- The temperature in `heat_county_day.csv` is an average over the residents of a county (`tmax`). It is about 1 °C lower than in the hottest village (`tmax_top`) and must not be compared directly with a heat warning.
