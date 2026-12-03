"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# number filter: EXERCISE 
low, high = float(df["population"].min()), float(df["population"].max()) #created 2 variables; df["population"] means in df the min population is represented by low
chosen = st.slider("population range", low, high, (low, high)) #created another variable, we have a slider which we named Population range. (low, high) is where the handles start. Because you give two values, the slider has two handles, one for "from" and one for "to".
df = df[df["population"].between(*chosen)]  #chosen is what the user picked. this checks each row; is it in between what was chosen? 

# sort
sort_column = st.selectbox("Sort by", df.columns) #selectbox is like a drop down box 
largest_first = st.checkbox("Largest first", value=True) #checkbox: You can tick whether or not you want it 
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()