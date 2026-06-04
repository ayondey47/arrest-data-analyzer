import sys
import os
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analytics import by_year, by_month, by_gender, by_race, age_distribution, category_by_year

st.set_page_config(page_title="Charts — Arrest Analyzer", page_icon="📈", layout="wide")
st.title("📈 Charts & Trends")

if "df" not in st.session_state:
    st.warning("No data loaded. Go to **1 Upload** first.")
    st.stop()

df = st.session_state["df"]

tab_trend, tab_demo, tab_age = st.tabs(["Temporal Trends", "Demographics", "Age Distribution"])

# ── TEMPORAL ──────────────────────────────────────────────────────────────────
with tab_trend:
    st.subheader("Arrests by Year")
    year_df = by_year(df)
    if not year_df.empty:
        st.bar_chart(year_df.set_index("year")["count"])

    st.markdown("---")
    st.subheader("Monthly Trend")
    years = sorted([y for y in df["year"].unique() if y > 0])
    if years:
        sel_year = st.selectbox("Select year (or 'All')", ["All"] + [str(y) for y in years])
        month_df = by_month(df, int(sel_year) if sel_year != "All" else None)
        if not month_df.empty:
            month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                           7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
            month_df["month_name"] = month_df["month"].map(month_names)
            st.bar_chart(month_df.set_index("month_name")["count"])

    st.markdown("---")
    st.subheader("Category Trend by Year")
    cat_year_df = category_by_year(df)
    if not cat_year_df.empty:
        pivot = cat_year_df.pivot(index="year", columns="charge_category", values="count").fillna(0)
        st.line_chart(pivot)

# ── DEMOGRAPHICS ──────────────────────────────────────────────────────────────
with tab_demo:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("By Gender")
        gender_df = by_gender(df)
        st.bar_chart(gender_df.set_index("gender")["count"])
        st.dataframe(gender_df, use_container_width=True, hide_index=True)

    with col2:
        st.subheader("By Race/Ethnicity")
        race_df = by_race(df)
        if not race_df.empty and not (race_df["race"] == "Unknown").all():
            known = race_df[race_df["race"] != "Unknown"]
            st.bar_chart(known.set_index("race")["count"])
            st.dataframe(race_df, use_container_width=True, hide_index=True)
        else:
            st.info("No race/ethnicity data in this dataset.")

# ── AGE ───────────────────────────────────────────────────────────────────────
with tab_age:
    st.subheader("Age Distribution at Time of Arrest")
    age_df = age_distribution(df, bins=8)
    if not age_df.empty:
        st.bar_chart(age_df.set_index("age_group")["count"])
        valid_ages = df[df["age"] > 0]["age"]
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Mean Age", f"{valid_ages.mean():.1f}")
        col_b.metric("Median Age", f"{valid_ages.median():.1f}")
        col_c.metric("Age Range", f"{int(valid_ages.min())}–{int(valid_ages.max())}")
    else:
        st.info("No valid age data available.")
