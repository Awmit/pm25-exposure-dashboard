# Air pollution and its impact on health, 1998–2023

An interactive dashboard about fine-particle air pollution (PM2.5) in about 190 countries from 1998 to 2023. It shows where the air is worst, how it has changed, how much of it is caused by people, and how it relates to deaths.

Built by Group 17 for the Visual Data Science course (Winter 2026) at TU Wien.

## What the dashboard shows

**Dashboard tab**

- **World map** of PM2.5 exposure by country, with a year slider (1998–2023).
- **Scatter plot** of PM2.5 exposure against age-standardised death rates from ambient particulate matter (2023), coloured by region.
- **Line chart** of median PM2.5 by world region over time, with the WHO guideline (5 µg/m³) marked.
- **Stacked bar chart** of the 15 most polluted countries in 2023, split into human-caused and natural (e.g. desert dust) pollution, with GDP groups shown as `$` to `$$$$`.
- **Change chart** of the countries that improved or worsened most since 1998, with GDP per capita growth in the hover text.

**Data description tab**: the data sources with links.

## Tools used

- Python
- [pandas](https://pandas.pydata.org/) for cleaning and merging the data
- [Plotly](https://plotly.com/python/) for the charts
- [Dash](https://dash.plotly.com/) for the web dashboard
- [PyInstaller](https://pyinstaller.org/) to package it as a Windows `.exe` (optional)

## How to run

1. Install Python 3.9 or newer.
2. Install the packages:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the dashboard:

   ```bash
   python app.py
   ```

4. It opens in your browser after a few seconds. If it doesn't, go to <http://127.0.0.1:8050>.

### Rebuilding the data (optional)

`air_pollution_merged.csv` is already included. To rebuild it from the files in `raw/`, change the `RAW_DATA` path at the top of `data_preparation.py` to your own `raw` folder and run:

```bash
python data_preparation.py
```

### Building the Windows app (optional)

```bash
pip install pyinstaller
pyinstaller PM_Exposure_Dashboard.spec
```

The `.exe` appears in `dist/`.

## Project structure

```
app.py                     Dash app with all charts
data_preparation.py        Cleans and merges the raw data
air_pollution_merged.csv   Merged dataset used by the dashboard
raw/                       Source datasets
assets/style.css           Dashboard styling
assets/world_110m.json     World map shapes (so the map works offline)
PM_Exposure_Dashboard.spec PyInstaller build file
requirements.txt           Python packages
```
<img width="2559" height="1001" alt="image" src="https://github.com/user-attachments/assets/73e6b97c-0c83-43d4-a0d6-770554cd37a6" />

## Data sources

- **PM2.5 exposure**: SatPM, Atmospheric Composition Analysis Group (Washington University in St. Louis), via [Our World in Data](https://ourworldindata.org/grapher/outdoor-air-pollution-exposure)
- **Human-caused PM2.5**: Air Quality Life Index (University of Chicago), via [Our World in Data](https://ourworldindata.org/grapher/human-caused-air-pollution-exposure)
- **GDP per capita and world regions**: World Bank, via [Our World in Data](https://ourworldindata.org/grapher/pm25-exposure-gdp)
- **Death rates from ambient particulate matter**: Global Burden of Disease Collaborative Network. *Global Burden of Disease Study 2023 (GBD 2023) Results.* Seattle, United States: Institute for Health Metrics and Evaluation (IHME), 2024. Available from <https://vizhub.healthdata.org/gbd-results/>

WHO guideline for annual mean PM2.5: 5 µg/m³.
