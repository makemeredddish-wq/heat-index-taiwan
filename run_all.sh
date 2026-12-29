#!/bin/sh
# Usage: sh run_all.sh <folder with the TCCIP Tmax files> <village boundaries .shp>
# Without these two inputs, start with 04_models.py: everything the later steps need is in data/derived.
set -e
cd "$(dirname "$0")/code"
python3 00_prepare.py "$2"
python3 01_hot_days.py "$1" "$2"
python3 02_panel.py
python3 03_monthly_panel.py
python3 04_models.py
python3 05_county_day.py "$1" "$2"
python3 06_monthly.py
python3 07_older_people.py
python3 08_heat_illness.py
python3 09_index.py
python3 10_county_check.py
python3 11_figures.py
