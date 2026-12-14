"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
import plotly.express as px

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()


# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

position = text_columns.index("continent") if "continent" in text_columns else 0 #finds continent in the list
category = st.sidebar.selectbox("Group by (text column)", text_columns, index= position) #tells the selectbox to show that "position" first
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", f"{len(df):,}") #:, adds comma after 3 digits
c2.metric(f"Average {value}", f"{df[value].mean():,.2f}")
c3.metric(f"Highest {value}", f"{df[value].max():,}")


# charts
#if they choose category= country, show one bar per country
if category =="country":
    st.subheader(f"{value} for each {category}")
    st.bar_chart(df.groupby(category)[value].mean(), x_label=category, y_label=value)
    #means from df group the rows by category, hence country
    #then average the {value} in each group

#if they choose any other category: split into left and right charts
else:
    left, right= st.columns(2)
    left.subheader(f"Number of countries in each {category}")
    left.bar_chart(df[category].value_counts(), x_label=category, y_label="Number of Countries", color= "#FF1493")
    right.subheader(f"Average {value} for each {category}")
    right.bar_chart(df.groupby(category)[value].mean(), x_label=category, y_label=f"Average {value}", color="#FFFF00")

#worldmap 
st.subheader (f"World map: {value} per country")
fig = px.choropleth(
    df,
    locations= "country",
    locationmode="country names",
    color=value,
    color_continuous_scale="Reds",
)
st.plotly_chart(fig, use_container_width=True)

#replaces the line graph by a barchart showing top 10 countries with the most "value selected" 
st.subheader(f"Top 10 countries by {value}") 
top10= df.nlargest(10, value).set_index("country")[value]
st.bar_chart(top10, x_label="Country", y_label=value, color="#8A2BE2")

#adding a pie chart: In the world, which continent has the most share of {value}:
totals = df.groupby("continent")[value].sum().reset_index() #...up to value.sum: adds up the value for each continent
st.subheader(f"Share of total {value} by continent") #reset_index turns the result back into a table plotly can read
fig_pie = px.pie(totals, names="continent", values=value) #px.pie draws one slice per continent
st.plotly_chart(fig_pie, use_container_width=True)

# Question: which continents have the most recovered cases?
st.subheader("Total recovered per continent")
st.bar_chart(df.groupby("continent")["recovered"].sum().sort_values(ascending=False), x_label="Continents", y_label="recovered")