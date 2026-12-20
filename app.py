import os
import sys
import threading
import webbrowser
import pandas as pd
import plotly.express as px
from dash import Dash,html,dcc, Input, Output

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))          #directory

df= pd.read_csv(os.path.join(BASE_DIR, "air_pollution_merged.csv"))

REGION_COLORS = {
    "Asia": "#D55E00",            # vermillion
    "Africa": "#0072B2",          # blue
    "Europe": "#009E73",          # bluish green
    "North America": "#CC79A7",   # reddish purple
    "South America": "#E69F00",   # orange
    "Oceania": "#56B4E9",         # sky blue
    "Other": "#999999",           # grey
}
#World_map
year=2023
df_year = df[df["year"] == year].copy()

#GDP groups
Groups = ["Low", "Lower-middle", "Upper-middle", "High"]
df_year["gdp_group"] = pd.qcut(df_year["gdp_per_capita"], 4, labels=Groups)

gdp_symbol = {"Low": "$", "Lower-middle": "$$", "Upper-middle": "$$$", "High": "$$$$"}
df_year["country_gdp"] = (df_year["country"] + " " + df_year["gdp_group"].astype(object).map(gdp_symbol).fillna(""))

#map_slider
def map_slider(year):
    df_map = df[df["year"] == year]
    fig = px.choropleth(
        df_map,
        locations="code",
        color="pm25_total",
        hover_name="country",
        color_continuous_scale="YlOrRd",
        range_color=(0,70),
        labels={"pm25_total": "PM 2.5 (ug/m^3)"},
    
)

    fig.update_layout(
        title = dict(
            text=f"<b>PM 2.5 exposure by country, {year}</b>",
            x=0.5,
            y=0.95,
            xanchor="center",
        ),
        coloraxis_colorbar = dict(title=dict(text="<i>PM 2.5 (ug/m^3)</i>", side="right")),
        margin = dict(l=0,r=0,t=30, b=0),
)

    fig.update_traces(hovertemplate="<b>%{hovertext}</b><br>PM2.5: %{z:.1f} ug/m^3<extra></extra>")

    fig.update_geos(showframe = False, showcoastlines=False, projection_type="natural earth")
    return fig

    

#line_chart
df_region = df.groupby(["year", "region"])["pm25_total"].median().reset_index()
df_region = df_region[df_region["region"] != "Other"]

fig_line = px.line(
    df_region,
    x="year",
    y="pm25_total",
    color="region",
    labels={"pm25_total": "<i>PM 2.5 (ug/m^3)</i>", "year": "Year", "region": "Region"},
    color_discrete_map= REGION_COLORS,
)

fig_line.update_traces(hovertemplate="<b>%{fullData.name}</b><br>%{x}: %{y:.1f} ug/m^3<extra></extra>")

fig_line.add_hline(y=5, line_dash="dash", line_color="grey", annotation_text = "WHO guideline(5 ug/m^3)")
fig_line.update_layout(title = dict(
    text=f"<b>PM 2.5 trends by region 1998-2023</b>",
    font= dict(size=16, color = "#0a1e35", family="Arial"),
    x=0.5, xanchor="center", y=0.95),)

#ScatterPlot

fig_scatter = px.scatter(
    df_year,
    x="pm25_total",
    y="death_rates",
    color="region",
    hover_name="country",
    opacity=0.7,
    labels={"pm25_total": "PM 2.5 (ug/m^3)",
            "death_rates": "Deaths per 100,000 (age-standardised)",
            "region": "Region"},
    color_discrete_map= REGION_COLORS,
)

fig_scatter.update_traces(
    hovertemplate="<b>%{hovertext}</b><br>"
                  "PM2.5: %{x:.1f} ug/m^3<br>"
                  "Deaths: %{y:.0f} per 100,000"
                  "<extra>%{fullData.name}</extra>"
)

fig_scatter.add_vline(x=5, line_dash= "dash", line_color = "grey", annotation_text= "WHO guideline")

fig_scatter.update_layout(title= dict(
    text= f"<b>More polluted air goes with more deaths, {year}</b>",
    font= dict(size=16, color = "#0a1e35", family="Arial"),
    x=0.5, xanchor="center", y=0.95),)

#StackedBarChart
HUMAN = "Human-caused"
NATURAL = "Natural (e.g. desert dust)"
GDP_NOTE = "<br><sup>$ to $$$$ = GDP per capita, poorest to richest countries</sup>"

df_top = df_year.nlargest(15, "pm25_total").sort_values("pm25_total")
df_top = df_top.rename(columns= {"pm25_human": HUMAN, "pm25_natural": NATURAL})

fig_bar = px.bar(
    df_top,
    y="country_gdp",
    x=[HUMAN, NATURAL],
    orientation="h",
    hover_data={"gdp_per_capita": ":$,.0f"},
    color_discrete_map={HUMAN: "#750808",
                        NATURAL: "#c8c3b4"},
    labels={"value": "PM 2.5 (ug/m^3)", "country_gdp" : "", "variable" : "Source", "gdp_per_capita": "GDP per capita"},
)

fig_bar.update_traces(
    hovertemplate="<b>%{y}</b><br>"
                  "%{fullData.name}: %{x:.1f} ug/m^3<br>"
                  "GDP per capita: %{customdata[0]:$,.0f}"
                  "<extra></extra>"
)


fig_bar.update_layout(title= dict(
    text= f"<b>Human-caused vs. natural pollution, {year}</b>" + GDP_NOTE,
    font= dict(size=16, color = "#0a1e35", family="Arial"),
    xanchor="left", y=0.95),)

#Improvement
df_change = pd.concat([
    df_year.nsmallest(7, "change_since_1998"),
    df_year.nlargest(7, "change_since_1998"),
]).sort_values("change_since_1998", ascending= False)

df_change["direction"] = df_change["change_since_1998"].apply(
    lambda v: "Improved" if v<0 else "Worsened")

gdp98 = df[df["year"] == 1998][["code", "gdp_per_capita"]].rename(columns={"gdp_per_capita": "gdp98"})
df_change = df_change.merge(gdp98, on="code", how="left")
df_change["gdp_growth"] = df_change["gdp_per_capita"] / df_change["gdp98"] - 1

fig_change = px.bar(
    df_change,
    x="change_since_1998",
    y="country",
    orientation="h",
    color="direction",
    color_discrete_map={"Improved": "#2166ac", "Worsened": "#b2182b"},
    hover_data={"gdp98" : ":$,.0f", "gdp_per_capita": ":$,.0f", "gdp_growth" : ":+.0%"},
    labels = {"change_since_1998": "Change in PM 2.5 since 1998(ug/m^3)", "country": "", "direction": ""},    
)

fig_change.update_traces(         
    hovertemplate="<b>%{y}</b><br>"
                  "Change since 1998: %{x:+.1f} ug/m^3<br>"
                  "GDP per capita: %{customdata[0]:$,.0f} (1998) → %{customdata[1]:$,.0f} (2023)<br>"
                  "GDP growth: %{customdata[2]:+.0%}"
                  "<extra></extra>"
)

fig_change.add_vline(x=0, line_color="grey", line_width=1)
fig_change.update_layout(title=dict(
        text= f"<b>Biggest improvements and declines, 1998 - {year}</b>" + GDP_NOTE,
        font= dict(size=16, color = "#0a1e35", family="Arial"),
        xanchor="left", y=0.95),)




app = Dash(__name__, assets_folder=os.path.join(BASE_DIR, "assets"))

app.layout = html.Div([

    #Header
    html.Div([
    html.H1("Air pollution and its impact on health, 1998-2023"),
    html.P("Sources: Atmospheric Composition Analysis Group (WashU) and AQLI (Univ. of Chicago) via Our World in Data; World Bank; IHME Global Burden of Disease 2023"),
    ], className="header"),
    html.P("Use the slider to change the year of the map.", style={"fontSize": "12px", "color": "grey", "margin": "4px 12px"}),

dcc.Tabs([

    dcc.Tab(label="Dashboard", children=[

        #Row1
        html.Div([
            html.Div([
                dcc.Graph(id="map", config={"topojsonURL": "/assets/"},
                               style={"height": "380px"}),
                dcc.Slider(
                    id="year-slider",
                    min=1998, max=2023, step=1, value=2023,
                    marks={y: str(y) for y in range(1998,2024,5)},
                    tooltip={"placement": "bottom", "always_visible": True},
                ),
            ], className="card",style={"flex": "2"}),
            html.Div(dcc.Graph(figure=fig_scatter, style={"height": "420px"}),
                    className="card",style={"flex": "1"}),    
        ], className="row"),


        #Row2
        html.Div([
                    html.Div(dcc.Graph(figure=fig_line, style={"height": "380px"}),
                                       className="card",style={"flex": "1"}),
                    html.Div(dcc.Graph(figure=fig_bar, style={"height": "380px"}),
                                                   className="card",style={"flex": "1"}),
                    html.Div(dcc.Graph(figure=fig_change, style={"height": "380px"}),
                                                    className="card",style={"flex": "1"}),    
                ], className="row"),
    ]),

    #About_data
    dcc.Tab(label= "Data description", children=[
        html.Div([
            html.H3("Data sources"),
            html.Ul([
                html.Li([
                    "PM2.5 exposure: SatPM, Atmospheric Composition Analysis Group (Washington University in St. Louis), via ",
                    html.A("Our World in Data",
                        href="https://ourworldindata.org/grapher/outdoor-air-pollution-exposure",
                        target="_blank"),
                ]),
                html.Li([
                    "Human-caused PM2.5: Air Quality Life Index (University of Chicago), via ",
                    html.A("Our World in Data",
                        href="https://ourworldindata.org/grapher/human-caused-air-pollution-exposure",
                        target="_blank"),
                ]),
                html.Li([
                    "GDP per capita and regions: World Bank, via ",
                    html.A("Our World in Data",
                        href="https://ourworldindata.org/grapher/pm25-exposure-gdp",
                        target="_blank"),
                ]),
                html.Li([
                    "Death rates from ambient particulate matter: ",
                    html.A("IHME Global Burden of Disease 2023",
                        href="https://vizhub.healthdata.org/gbd-results/",
                        target="_blank"),
                ]),
]),
html.P("WHO guideline for annual PM2.5: 5 ug/m^3."),
    ], style={"padding" : "24px"}),
]),
]),
])

@app.callback(Output("map", "figure"), Input("year-slider", "value"))
def update_map(selected_year):
    return map_slider(selected_year)


if __name__ == "__main__":
    threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:8050")).start()
    app.run(debug=False)