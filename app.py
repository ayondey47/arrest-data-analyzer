import streamlit as st

st.set_page_config(
    page_title="Arrest Data Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🔍 Arrest Data Analyzer")
st.markdown(
    "Upload public arrest record datasets to explore demographic breakdowns, "
    "charge categories, temporal trends, and geographic patterns."
)

st.markdown("---")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.info("**1 Upload**\nLoad your CSV dataset")
with col2:
    st.info("**2 Overview**\nSummary stats & category breakdown")
with col3:
    st.info("**3 Charts**\nDemographic & trend charts")
with col4:
    st.info("**4 Export**\nDownload Excel analysis report")

st.markdown("---")
st.caption(
    "Supports any CSV with at least `arrest_date` and `charge` columns. "
    "Load `data/sample_arrests.csv` to try a pre-built 60-record dataset (2022–2024)."
)
