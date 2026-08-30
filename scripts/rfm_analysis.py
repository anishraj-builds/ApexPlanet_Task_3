"""
ApexPlanet Internship Task 3
Deep-Dive Sales Analysis and RFM Customer Segmentation

Purpose
-------
This script validates the sales dataset, calculates the core KPIs,
performs customer-level RFM segmentation, generates the segment summary
CSV, and prints business recommendations.

Important data-quality treatment
--------------------------------
The source dataset contains one Order_ID linked to multiple customers.
The overall Orders KPI therefore uses distinct Order_ID values.

At RFM segment level, the script reports Customer_Order_Associations
instead of presenting those values as globally distinct orders.

Run from the project root
-------------------------
python scripts/rfm_analysis.py

Generated output
----------------
data/ApexPlanet_RFM_Segment_Summary.csv
"""

from pathlib import Path

import pandas as pd


# ---------------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "ApexPlanet_DataAnalytics_Dataset.xlsx"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "ApexPlanet_RFM_Segment_Summary.csv"
)


# ---------------------------------------------------------------------------
# RFM business rules
# ---------------------------------------------------------------------------

HIGH_VALUE_THRESHOLD = 214000
RECENT_DAYS_THRESHOLD = 82

SEGMENT_ORDER = [
    "High-Value One-Time",
    "At-Risk / One-Time",
    "Loyal High-Value",
    "Recent Customers",
    "Repeat Customers",
]

REQUIRED_COLUMNS = {
    "Order_ID",
    "Order_Date",
    "Customer_ID",
    "Gender",
    "City",
    "Product",
    "Category",
    "Total_Sales",
}


# ---------------------------------------------------------------------------
# Data loading and validation
# ---------------------------------------------------------------------------

def load_data():
    """Load and validate the source Excel sales dataset."""

    print("Loading dataset...")

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found:\n{DATA_FILE}"
        )

    data = pd.read_excel(DATA_FILE)

    missing_columns = REQUIRED_COLUMNS.difference(data.columns)

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    original_rows = len(data)

    data["Order_Date"] = pd.to_datetime(
        data["Order_Date"],
        errors="coerce",
    )

    data["Total_Sales"] = pd.to_numeric(
        data["Total_Sales"],
        errors="coerce",
    )

    data = data.dropna(
        subset=[
            "Order_ID",
            "Order_Date",
            "Customer_ID",
            "Total_Sales",
        ]
    ).copy()

    data["Order_ID"] = (
        data["Order_ID"]
        .astype(str)
        .str.strip()
    )

    data["Customer_ID"] = (
        data["Customer_ID"]
        .astype(str)
        .str.strip()
    )

    data["Revenue"] = data["Total_Sales"]

    data = data[
        (data["Order_ID"] != "")
        & (data["Customer_ID"] != "")
    ].copy()

    valid_rows = len(data)
    excluded_rows = original_rows - valid_rows

    print(f"Loaded {original_rows:,} rows.")
    print(f"Valid sales records: {valid_rows:,}.")
    print(f"Excluded invalid rows: {excluded_rows:,}.")

    # Check whether any Order_ID is associated with more than one customer.
    order_customer_counts = (
        data.groupby("Order_ID")["Customer_ID"]
        .nunique()
    )

    multi_customer_orders = int(
        (order_customer_counts > 1).sum()
    )

    if multi_customer_orders:
        print(
            "Data quality note: "
            f"{multi_customer_orders} Order_ID value(s) are linked "
            "to multiple customers. Distinct Order_ID count is kept "
            "for the overall Orders KPI, while segment-level "
            "Customer_Order_Associations are reported separately."
        )
    else:
        print(
            "Data quality check: "
            "each Order_ID is linked to one customer."
        )

    return data


# ---------------------------------------------------------------------------
# RFM segmentation
# ---------------------------------------------------------------------------

def get_segment(row):
    """
    Assign one customer to one of the five RFM business segments.

    Segment priority:
    1. Loyal High-Value
    2. Repeat Customers
    3. High-Value One-Time
    4. Recent Customers
    5. At-Risk / One-Time
    """

    if (
        row["Frequency"] >= 2
        and row["Monetary"] >= HIGH_VALUE_THRESHOLD
    ):
        return "Loyal High-Value"

    if row["Frequency"] >= 2:
        return "Repeat Customers"

    if (
        row["Frequency"] == 1
        and row["Monetary"] >= HIGH_VALUE_THRESHOLD
    ):
        return "High-Value One-Time"

    if (
        row["Frequency"] == 1
        and row["Recency"] <= RECENT_DAYS_THRESHOLD
    ):
        return "Recent Customers"

    return "At-Risk / One-Time"


def calculate_rfm(data):
    """
    Calculate customer-level Recency, Frequency and Monetary metrics.
    """

    reference_date = (
        data["Order_Date"].max()
        + pd.Timedelta(days=1)
    )

    customer_groups = data.groupby(
        "Customer_ID",
        sort=False,
    )

    rfm = customer_groups.agg(
        Last_Order_Date=("Order_Date", "max"),
        Monetary=("Revenue", "sum"),
    ).reset_index()

    rfm["Frequency"] = (
        customer_groups["Order_ID"]
        .nunique()
        .values
    )

    rfm["Recency"] = (
        reference_date
        - rfm["Last_Order_Date"]
    ).dt.days

    rfm["Segment"] = rfm.apply(
        get_segment,
        axis=1,
    )

    return rfm


# ---------------------------------------------------------------------------
# Segment summary
# ---------------------------------------------------------------------------

def build_summary(data, rfm):
    """
    Build the RFM segment summary.

    Customer_Order_Associations represents the sum of each customer's
    distinct order count inside a segment.

    This field is intentionally not named Orders because the source
    contains one Order_ID associated with multiple customers.
    """

    customer_orders = (
        data.groupby("Customer_ID")["Order_ID"]
        .nunique()
    )

    summary = (
        rfm.groupby("Segment")
        .agg(
            Customers=("Customer_ID", "count"),
            Revenue=("Monetary", "sum"),
        )
        .reindex(
            SEGMENT_ORDER,
            fill_value=0,
        )
        .reset_index()
    )

    customer_order_associations = (
        rfm.assign(
            Customer_Order_Associations=rfm[
                "Customer_ID"
            ].map(customer_orders)
        )
        .groupby("Segment")[
            "Customer_Order_Associations"
        ]
        .sum()
        .reindex(
            SEGMENT_ORDER,
            fill_value=0,
        )
    )

    summary["Customer_Order_Associations"] = (
        customer_order_associations
        .astype(int)
        .values
    )

    # This is deliberately named differently from the overall AOV KPI.
    summary[
        "Revenue_Per_Customer_Order_Association"
    ] = (
        summary["Revenue"]
        / summary[
            "Customer_Order_Associations"
        ].replace(0, pd.NA)
    ).fillna(0)

    total_customers = len(rfm)

    summary["Customer_Share_Percent"] = (
        summary["Customers"]
        / total_customers
        * 100
        if total_customers
        else 0
    )

    total_revenue = summary["Revenue"].sum()

    summary["Revenue_Share_Percent"] = (
        summary["Revenue"]
        / total_revenue
        * 100
        if total_revenue
        else 0
    )

    return summary


# ---------------------------------------------------------------------------
# Results and business recommendations
# ---------------------------------------------------------------------------

def print_results(data, rfm, summary):
    """Print KPIs, RFM results and business recommendations."""

    total_revenue = data["Revenue"].sum()

    total_orders = data["Order_ID"].nunique()

    unique_customers = data["Customer_ID"].nunique()

    average_order_value = (
        total_revenue / total_orders
        if total_orders
        else 0
    )

    repeat_customers = int(
        (rfm["Frequency"] >= 2).sum()
    )

    repeat_customer_rate = (
        repeat_customers
        / unique_customers
        * 100
        if unique_customers
        else 0
    )

    print()
    print("ApexPlanet Task 3")
    print("Deep-Dive RFM Analysis")
    print("-" * 60)

    print(
        f"Total Revenue       : "
        f"₹{total_revenue:,.2f}"
    )

    print(
        f"Total Orders        : "
        f"{total_orders:,}"
    )

    print(
        f"Unique Customers    : "
        f"{unique_customers:,}"
    )

    print(
        f"Average Order Value : "
        f"₹{average_order_value:,.2f}"
    )

    print(
        f"Repeat Customer Rate: "
        f"{repeat_customer_rate:.1f}%"
    )

    print(
        f"Data Period         : "
        f"{data['Order_Date'].min():%Y-%m-%d} "
        f"to "
        f"{data['Order_Date'].max():%Y-%m-%d}"
    )

    print()
    print("RFM Rules")
    print("-" * 60)

    print(
        f"High-value threshold: "
        f"₹{HIGH_VALUE_THRESHOLD:,.0f}"
    )

    print(
        f"Recent customer threshold: "
        f"{RECENT_DAYS_THRESHOLD} days"
    )

    print()
    print("Customer Segments")
    print("-" * 60)

    segment_counts = (
        rfm["Segment"]
        .value_counts()
        .reindex(
            SEGMENT_ORDER,
            fill_value=0,
        )
    )

    for segment in SEGMENT_ORDER:
        customer_share = (
            segment_counts[segment]
            / unique_customers
            * 100
            if unique_customers
            else 0
        )

        print(
            f"{segment:<23}"
            f"{segment_counts[segment]:>5,}"
            f" ({customer_share:>5.1f}%)"
        )

    print()
    print("Segment Summary")
    print("-" * 60)

    print(
        summary.to_string(
            index=False
        )
    )

    high_value = summary.loc[
        summary["Segment"]
        == "High-Value One-Time"
    ].iloc[0]

    at_risk = summary.loc[
        summary["Segment"]
        == "At-Risk / One-Time"
    ].iloc[0]

    loyal = summary.loc[
        summary["Segment"]
        == "Loyal High-Value"
    ].iloc[0]

    high_value_revenue_share = (
        high_value["Revenue"]
        / total_revenue
        * 100
        if total_revenue
        else 0
    )

    print()
    print("Business Recommendations")
    print("-" * 60)

    print(
        f"1. High-Value One-Time: "
        f"{int(high_value['Customers']):,} customers "
        f"contribute "
        f"₹{high_value['Revenue']:,.2f}, "
        f"{high_value_revenue_share:.1f}% of revenue. "
        "Prioritize targeted second-purchase campaigns."
    )

    print(
        f"2. At-Risk / One-Time: "
        f"{int(at_risk['Customers']):,} customers. "
        "Run reactivation campaigns and identify "
        "barriers to repeat purchase."
    )

    print(
        f"3. Loyal High-Value: "
        f"{int(loyal['Customers']):,} customers "
        f"generate "
        f"₹{loyal['Revenue']:,.2f}. "
        "Use VIP retention and personalized "
        "recommendations."
    )

    print(
        f"4. Repeat customer rate: "
        f"{repeat_customer_rate:.1f}%. "
        "Prioritize second-purchase conversion "
        "and measure campaign impact."
    )


# ---------------------------------------------------------------------------
# Main execution
# ---------------------------------------------------------------------------

def main():
    """Run the complete RFM analysis pipeline."""

    data = load_data()

    rfm = calculate_rfm(data)

    summary = build_summary(
        data,
        rfm,
    )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    summary.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print_results(
        data,
        rfm,
        summary,
    )

    print()
    print("CSV saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()