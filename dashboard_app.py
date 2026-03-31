
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Reconciliation Dashboard", layout="wide")

st.title("💳 Reconciliation Monitoring Dashboard")

report = pd.read_csv("reconciliation_report.csv")

st.subheader("Issue Distribution")

issue_counts = report["issue_type"].value_counts()

st.bar_chart(issue_counts)

st.subheader("Severity Distribution")

severity_counts = report["severity"].value_counts()

st.bar_chart(severity_counts)

st.subheader("Full Reconciliation Report")

st.dataframe(report, use_container_width=True)

st.success("Dashboard Loaded Successfully")
