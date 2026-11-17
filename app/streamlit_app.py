"""Streamlit app entry point.

Run from the project root:
    streamlit run app/streamlit_app.py
"""

import plotly.express as px
import streamlit as st

from src.queries import denial_rate_by

st.set_page_config(page_title="HMDA Mortgage Denials", layout="wide")
st.title("Mortgage Denial Analysis in the 2020s")
st.caption(
    "HMDA data shows patterns and relationships. It does not prove why an "
    "individual application was denied."
)

group_labels = {
    "Income bracket": "income_bracket",
    "DTI band": "dti_band",
    "State": "state_code",
    "Loan type": "loan_type",
    "Loan purpose": "loan_purpose",
    "Year": "activity_year",
}
choice = st.sidebar.selectbox("Group denial rate by", list(group_labels))

try:
    data = denial_rate_by(group_labels[choice])
except Exception as error:  # no database yet, or the table is empty
    st.info(f"No data available yet ({type(error).__name__}). Set up the database first.")
else:
    fig = px.bar(data, x="grp", y="denial_rate", hover_data=["applications", "denials"])
    fig.update_layout(xaxis_title=choice, yaxis_title="Denial rate", yaxis_tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)
