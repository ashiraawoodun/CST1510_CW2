"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st
import plotly.express as px

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", page_icon="🦠", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

all_df = df.copy()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in this column", get_columns(conn))
search_text = right.text_input("Containing", placeholder="Type a word, e.g Africa")
if search_text:
    df = search_records(conn, search_column, search_text)

#continent filter
continents = sorted(df["continent"].dropna().unique()) #lists each continent ONCE in order
chosen_continents = st.multiselect("Show only these continents", continents, default=continents) #makes a box to tick continent
df= df[df["continent"].isin(chosen_continents)] #keep only rows from the chosen_continents

if df.empty: #stops the page from crashing if nothing is ticked
    st.warning("No rows matched these filters.")
    st.stop()


# number filter: EXERCISE #step 1.0; slider moves in whole numbers, %d removes decimals 
low, high = float(df["population"].min()), float(df["population"].max()) #created 2 variables; df["population"] means in df the min population is represented by low
chosen = st.slider("Population range", low, high, (low, high), step=1.0, format="%d") #created another variable, we have a slider which we named Population range. (low, high) is where the handles start. Because you give two values, the slider has two handles, one for "from" and one for "to".
df = df[df["population"].between(*chosen)]  #chosen is what the user picked. this checks each row; is it in between what was chosen? 

# sort
position = list(df.columns).index("cases") if "cases" in df.columns else 0 #finds cases in the columns list and shows it first
sort_column = st.selectbox("Sort the table by", df.columns, index= position) #selectbox is like a drop down box 
largest_first = st.checkbox("Largest numbers first", value=True) #checkbox: You can tick whether or not you want it 
df = df.sort_values(sort_column, ascending=not largest_first)

#adding two tabs
table_tab, country_tab = st.tabs(["Table", "Country details"])

# ---- table tab: show the data with commas in the numbers ----------------
with table_tab: #open table tab
    st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
    st.dataframe(
        df,
        hide_index=True,
        column_config={ #column_config is a list of settings for individual columns
            "cases": st.column_config.NumberColumn(format="localized"), #display its numbers using browser's regional style, which adds thousands separators. 
            "deaths": st.column_config.NumberColumn(format="localized"),
            "recovered": st.column_config.NumberColumn(format="localized"),
            "active": st.column_config.NumberColumn(format="localized"),
            "critical": st.column_config.NumberColumn(format="localized"),
            "population": st.column_config.NumberColumn(format="localized"),
        },
    )
# ---- country tab: pick one country ---------------------------------------
with country_tab:
    country = st.selectbox("Pick a country", sorted(all_df["country"].dropna().unique())) #selectbox lists all the countries in order, we use all_df, filter is not hiding any country
    row = all_df[all_df["country"] == country ].iloc[0] #keeps only that country's row and iloc[] takes it

# ---- country tab: map of the chosen country (zoomed in) ------------------
    map_col , info_col = st.columns([2,1]) #makes two sides, the map gets twice the width of the numbers

    fig = px.choropleth( #draws just that one country in BLUE
        all_df[all_df["country"] == country],
        locations = "country",
        locationmode= "country names",
        color_discrete_sequence=["blue"],
  
    )
    fig.update_geos(fitbounds="locations", visible= True) #fitbounds = "locations"; zooms the map in on it
    map_col.plotly_chart(fig, width = "stretch")

# ---- country tab: numbers shown next to the map --------------------------
    info_col.metric("Cases", f"{row['cases']:,.0f}") 
    info_col.metric("Deaths", f"{row['deaths']:,.0f}")
    info_col.metric("Recovered", f"{row['recovered']:,.0f}")
    info_col.metric("Active", f"{row['active']:,.0f}")
    info_col.metric("Population", f"{row['population']:,.0f}")


conn.close()