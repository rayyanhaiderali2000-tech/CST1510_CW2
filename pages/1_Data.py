import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

require_login()
st.title("Data Explorer")

conn = connect_database()
try:
    df = get_all_records(conn)
finally:
    conn.close()

df = df.drop(columns=["row_id"], errors="ignore")
st.metric("Total Repositories", len(df))

if df.empty:
    st.info("No repository records are available.")
else:
    languages = ["All"] + sorted(df["language"].dropna().unique().tolist())
    selected_language = st.selectbox("Filter by language", languages)
    filtered_df = df if selected_language == "All" else df[df["language"] == selected_language]
    st.write("Repositories found:", len(filtered_df))
    st.dataframe(filtered_df, width="stretch")
