import os
import pandas as pd

RAW_DATA = r"C:\Users\awmit\Downloads\TU Wien\Winter 2026\Visual Data\Projj\Dashboard\raw"
#print(RAW_DATA)

pm25_total = pd.read_csv(os.path.join(RAW_DATA, "pm25_total.csv"))
pm25_total.columns = ["country", "code", "year", "pm25_total"]

pm25_human = pd.read_csv(os.path.join(RAW_DATA, "pm25_human.csv"))
pm25_human.columns = ["country", "code", "year", "pm25_human"]

gdp = pd.read_csv(os.path.join(RAW_DATA, "gdp_region.csv"))
gdp.columns = ["country", "code", "year", "pm25_wb", "gdp_per_capita", "region"]

#print(pm25_total.head())

#Filtering real countries

def only_real_countries(df):
    return df[df["code"].notna() & ~df["code"].str.startswith("OWID")]

pm25_total = only_real_countries(pm25_total)
pm25_human = only_real_countries(pm25_human)
gdp = only_real_countries(gdp)

print(pm25_human.info())

#Prepare IHME file
ihme = pd.read_csv(os.path.join(RAW_DATA, "ihme_deaths.csv"))
ihme = ihme[["location_name", "year", "val"]] 

ihme = ihme.rename(columns={"location_name": "country", "val":"death_rates"})

#Joining based on country code + year
df = pm25_total.merge(pm25_human[["code", "year", "pm25_human"]], on=["code", "year"], how="left")
df= df.merge(gdp[["code", "year", "gdp_per_capita"]], on=["code", "year"], how="left")
df= df.merge(ihme, on=["country", "year"], how="left")

#region
region_of = gdp.dropna(subset=["region"]).groupby("code")["region"].first()
df["region"] = df["code"].map(region_of).fillna("Other")

#derived values
df["human_share"] = (df["pm25_human"] / df["pm25_total"]).clip(upper=1)
df["pm25_natural"] = (df["pm25_total"] - df["pm25_human"]).clip(lower=0)

df = df[(df["year"] >= 1998) & (df["year"] <= 2023)]
pm_1998 = df[df["year"] == 1998]. set_index("code")["pm25_total"]
df["change_since_1998"] = df["pm25_total"] - df["code"].map(pm_1998)

#SaveOUTPUT

OUTPUT = os.path.join(os.path.dirname(RAW_DATA), "air_pollution_merged.csv")
df = df.sort_values(["country", "year"]).round(3)
df.to_csv(OUTPUT, index=False)