import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

require_login()
st.title("Dashboard")

conn = connect_database()
try:
    df = get_all_records(conn)
finally:
    conn.close()

df = df.drop(columns=["row_id"], errors="ignore")

if df.empty:
    st.info("No repository records are available. Load DATA/raw.csv using load_data.py.")
else:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Repositories", len(df))
    col2.metric("Total Stars", int(df["stargazers_count"].sum()))
    col3.metric("Total Forks", int(df["forks_count"].sum()))

    st.subheader("Repositories by Programming Language")
    st.bar_chart(df["language"].fillna("Unknown").value_counts())

    st.subheader("Top 10 Repositories by Stars")
    top_repos = df.nlargest(10, "stargazers_count")
    st.bar_chart(top_repos, x="name", y="stargazers_count")
