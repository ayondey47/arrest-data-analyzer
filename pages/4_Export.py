import sys
import os
from datetime import datetime

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analytics import summary_stats, by_category, top_charges
from src.exporter import export_excel

st.set_page_config(page_title="Export — Arrest Analyzer", page_icon="📥", layout="wide")
st.title("📥 Export Analysis")

if "df" not in st.session_state:
    st.warning("No data loaded. Go to **1 Upload** first.")
    st.stop()

df = st.session_state["df"]
stats = summary_stats(df)

col_dl, col_preview = st.columns([3, 7])

with col_dl:
    excel_bytes = export_excel(df, stats)
    if excel_bytes:
        st.download_button(
            "📥 Download Excel Report",
            data=excel_bytes,
            file_name=f"arrest_analysis_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    else:
        st.warning("openpyxl not installed. Run `pip install openpyxl`.")

    st.download_button(
        "📄 Download Filtered CSV",
        data=df.to_csv(index=False).encode(),
        file_name=f"arrests_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        use_container_width=True,
    )

with col_preview:
    st.subheader("Report Contents")
    st.markdown(f"**Total Records:** {stats['total_arrests']:,}  |  **Date Range:** {stats['date_range']}")
    st.markdown("---")
    cat_df = by_category(df)
    top_df = top_charges(df, 5)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**By Category**")
        for _, row in cat_df.iterrows():
            st.markdown(f"- {row['charge_category']}: **{row['count']}**")
    with c2:
        st.markdown("**Top 5 Charges**")
        for _, row in top_df.iterrows():
            st.markdown(f"- {row['charge']}: **{row['count']}**")
