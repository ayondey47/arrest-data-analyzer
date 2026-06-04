import sys
import os
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analytics import summary_stats, by_category, top_charges, disposition_breakdown

st.set_page_config(page_title="Overview — Arrest Analyzer", page_icon="📊", layout="wide")
st.title("📊 Overview")

if "df" not in st.session_state:
    st.warning("No data loaded. Go to **1 Upload** first.")
    st.stop()

df = st.session_state["df"]
stats = summary_stats(df)

# KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Arrests", f"{stats['total_arrests']:,}")
col2.metric("Date Range", stats["date_range"])
col3.metric("Unique Charges", stats["unique_charges"])
col4.metric("Avg Age", stats["avg_age"] if stats["avg_age"] else "N/A")

st.markdown("---")

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Arrests by Charge Category")
    cat_df = by_category(df)
    st.bar_chart(cat_df.set_index("charge_category")["count"])
    st.dataframe(cat_df, use_container_width=True, hide_index=True)

with col_b:
    st.subheader("Top 10 Charges")
    top_df = top_charges(df, 10)
    st.dataframe(top_df, use_container_width=True, hide_index=True)

st.markdown("---")

disp_df = disposition_breakdown(df)
if not disp_df.empty:
    st.subheader("Case Dispositions")
    st.bar_chart(disp_df.set_index("disposition")["count"])
