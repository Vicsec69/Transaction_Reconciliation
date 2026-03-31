
"""
Reconciliation Engine with Streamlit Dashboard
---------------------------------------------

Features:
- Runs reconciliation
- Saves report
- Generates plots
- Launches Streamlit dashboard automatically
"""

import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import subprocess
import sys
import os

TIMING_WINDOW_DAYS = 2

TRANSACTIONS_FILE = "transactions.csv"
SETTLEMENTS_FILE = "settlements.csv"
OUTPUT_FILE = "reconciliation_report.csv"


def load_data():
    transactions = pd.read_csv(TRANSACTIONS_FILE)
    settlements = pd.read_csv(SETTLEMENTS_FILE)

    transactions["transaction_date"] = pd.to_datetime(
        transactions["transaction_date"]
    )

    settlements["settlement_date"] = pd.to_datetime(
        settlements["settlement_date"]
    )

    return transactions, settlements


def reconcile(transactions, settlements):

    report_rows = []

    duplicate_ids = transactions[
        transactions.duplicated("transaction_id", keep=False)
    ]["transaction_id"].unique()

    for txn_id in duplicate_ids:

        report_rows.append({
            "transaction_id": txn_id,
            "issue_type": "DUPLICATE_TRANSACTION",
            "severity": "HIGH",
            "confidence_score": 1.0
        })

    merged = pd.merge(
        transactions.drop_duplicates("transaction_id"),
        settlements,
        on="transaction_id",
        how="outer",
        suffixes=("_txn", "_sett")
    )

    today = pd.Timestamp(datetime.today())

    matched_revenue = 0.0

    for _, row in merged.iterrows():

        txn_id = row["transaction_id"]

        if pd.isna(row["transaction_date"]):

            report_rows.append({
                "transaction_id": txn_id,
                "issue_type": "SETTLEMENT_WITHOUT_TRANSACTION",
                "severity": "HIGH",
                "confidence_score": 1.0
            })

            continue

        if pd.isna(row["settlement_date"]):

            days_open = (
                today - row["transaction_date"]
            ).days

            if days_open > TIMING_WINDOW_DAYS:

                report_rows.append({
                    "transaction_id": txn_id,
                    "issue_type": "MISSING_SETTLEMENT",
                    "severity": "HIGH",
                    "confidence_score": 0.95
                })

            continue

        if row["amount_txn"] != row["amount_sett"]:

            report_rows.append({
                "transaction_id": txn_id,
                "issue_type": "AMOUNT_MISMATCH",
                "severity": "MEDIUM",
                "confidence_score": 0.99
            })

            continue

        days_to_settle = (
            row["settlement_date"] -
            row["transaction_date"]
        ).days

        if days_to_settle > TIMING_WINDOW_DAYS:

            report_rows.append({
                "transaction_id": txn_id,
                "issue_type": "SETTLEMENT_TIMING_DIFFERENCE",
                "severity": "LOW",
                "confidence_score": 0.90
            })

        else:
            matched_revenue += row["amount_txn"]

    report = pd.DataFrame(report_rows)

    return report, matched_revenue


def save_report(report):

    report.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("Reconciliation report saved to:", OUTPUT_FILE)


def create_streamlit_dashboard():

    dashboard_code = """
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
"""

    with open("dashboard_app.py", "w", encoding="utf-8") as f:
        f.write(dashboard_code)


def launch_streamlit():

    print("Launching Streamlit dashboard...")

    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "dashboard_app.py"],
            check=False
        )
    except Exception as e:
        print("Could not launch Streamlit:", e)
        print("Run manually using:")
        print("streamlit run dashboard_app.py")


def main():

    print("Loading data...")

    transactions, settlements = load_data()

    print("Running reconciliation...")

    report, revenue = reconcile(
        transactions,
        settlements
    )

    save_report(report)

    print("Total Revenue:", revenue)

    create_streamlit_dashboard()

    launch_streamlit()


if __name__ == "__main__":
    main()
