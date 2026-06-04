import sys
import os
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ingestion import parse_upload, validate_dataframe

st.set_page_config(page_title="Upload — Arrest Analyzer", page_icon="📂", layout="wide")
st.title("📂 Upload Dataset")

tab_upload, tab_sample = st.tabs(["Upload CSV", "Use Sample Data"])

with tab_upload:
    uploaded = st.file_uploader("Upload arrest records CSV", type=["csv"])
    if uploaded:
        try:
            df = parse_upload(uploaded.read())
            warnings = validate_dataframe(df)
            for w in warnings:
                st.warning(w)
            st.session_state["df"] = df
            st.success(f"Loaded **{len(df):,}** records. Navigate to **2 Overview** to explore.")
            st.dataframe(df.head(10), use_container_width=True, hide_index=True)
        except ValueError as e:
            st.error(str(e))

with tab_sample:
    st.markdown("Load the built-in sample dataset (60 arrests, 2022–2024, multiple charge categories).")
    if st.button("Load Sample Data", type="primary"):
        sample_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                   "data", "sample_arrests.csv")
        with open(sample_path, "rb") as f:
            df = parse_upload(f.read())
        st.session_state["df"] = df
        st.success(f"Sample dataset loaded: **{len(df)}** records.")
        st.dataframe(df.head(10), use_container_width=True, hide_index=True)
