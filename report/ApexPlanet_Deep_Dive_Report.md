# ApexPlanet Sales Deep-Dive Report

## Executive Summary

This analysis covers **992 orders**, **947 unique customers**, and **₹139,399,440 in revenue** from **2025-01-01 through 2026-01-01**.

The central business issue is customer repeat behavior. Only **5.5%** of customers placed at least two orders, indicating a strong opportunity to improve retention and second-purchase conversion.

The deep-dive uses **RFM segmentation**, based on Recency, Frequency, and Monetary value, to identify customer groups and prioritize commercial actions.

The analysis identifies **High-Value One-Time** customers as the largest revenue-contributing segment. This segment represents a major opportunity for targeted second-purchase campaigns.

## Core KPIs

| KPI | Formula | Result | Business Rationale |
|---|---|---:|---|
| Total Revenue | Sum of `Total_Sales` | ₹139,399,440 | Measures overall commercial output |
| Total Orders | Count of distinct `Order_ID` | 992 | Tracks transaction volume |
| Unique Customers | Count of distinct `Customer_ID` | 947 | Measures customer reach |
| Average Order Value | Total Revenue / Total Orders | ₹140,524 | Indicates basket size and upsell potential |
| Repeat Customer Rate | Customers with 2+ orders / Unique Customers | 5.5% | Direct indicator of retention and loyalty |

## Deep-Dive — RFM Customer Segmentation

RFM analysis was selected as the primary deep-dive method because customer retention and repeat purchasing are the main business focus.

RFM inputs are defined as follows:

- **Recency** — days since each customer's most recent order
- **Frequency** — number of distinct orders per customer
- **Monetary** — cumulative revenue per customer

The reference date for Recency calculation is **2026-01-02**.

## RFM Segmentation Rules

The implemented business rules are:

| Segment | Rule | Recommended Action |
|---|---|---|
| High-Value One-Time | Frequency = 1 and Monetary >= ₹214,000 | Trigger a personalized second-purchase journey |
| Loyal High-Value | Frequency >= 2 and Monetary >= ₹214,000 | VIP benefits, early access and referrals |
| Repeat Customers | Frequency >= 2 and Monetary < ₹214,000 | Cross-sell and bundle offers |
| Recent Customers | Frequency = 1 and Recency <= 82 days | Onboarding and next-order incentive |
| At-Risk / One-Time | Remaining one-time customers | Win-back campaigns and preference-based offers |

These rules are applied in the Python RFM analysis and the interactive dashboard.

## Segment Results

| Segment | Customers | Revenue | Customer-Order Associations | Revenue Per Customer-Order Association |
|---|---:|---:|---:|---:|
| High-Value One-Time | 205 | ₹63,524,549 | 205 | ₹309,876 |
| At-Risk / One-Time | 538 | ₹46,590,403 | 538 | ₹86,599 |
| Loyal High-Value | 32 | ₹13,524,376 | 65 | ₹208,067 |
| Recent Customers | 152 | ₹13,110,686 | 152 | ₹86,255 |
| Repeat Customers | 20 | ₹2,649,426 | 40 | ₹66,236 |

The largest revenue segment is **High-Value One-Time**, contributing approximately **₹63.52 million**.

The most actionable finding is that high-value one-time buyers contribute substantial revenue without yet demonstrating repeat purchasing behavior.

## Customer Segment Interpretation

### High-Value One-Time

These customers have made one observed purchase and have high monetary value.

Recommended action:

- Launch personalized second-purchase campaigns
- Provide relevant product recommendations
- Offer targeted incentives
- Encourage customers to make a second purchase within 30 days

### At-Risk / One-Time

These customers have one observed purchase and do not fall into the recent or high-value groups.

Recommended action:

- Run win-back campaigns
- Use preference-based offers
- Recommend products based on previous purchases
- Test reactivation incentives

### Loyal High-Value

These customers have made multiple purchases and have high monetary value.

Recommended action:

- Create VIP retention initiatives
- Provide early access to products
- Introduce referral benefits
- Maintain personalized communication

### Recent Customers

These customers have made one recent purchase.

Recommended action:

- Provide onboarding communication
- Request product reviews
- Recommend complementary products
- Encourage the next order

### Repeat Customers

These customers have made two or more purchases but have lower monetary value than the high-value repeat segment.

Recommended action:

- Cross-sell related products
- Test product bundles
- Encourage larger baskets
- Provide relevant repeat-purchase offers

## Additional Commercial Findings

- **Top category by revenue** — Electronics with ₹50,778,582
- **Top city by revenue** — Patna with ₹19,285,967
- **Average order value** — ₹140,524
- **Repeat customer rate** — 5.5%
- The dataset has a single-year observation window, so long-term churn and customer lifetime value should be treated as directional rather than fully mature estimates.

## Dashboard Functionality

The accompanying interactive dashboard includes:

- Revenue KPI
- Orders KPI
- Customers KPI
- Average Order Value KPI
- Repeat Customer Rate KPI
- Category filter
- City filter
- Gender filter
- Product filter
- Reset Filters control
- Monthly revenue trend
- Revenue by category
- Revenue by city
- Revenue by RFM segment
- Customers by RFM segment
- Dynamic KPI updates
- Dynamic RFM recalculation after filters

The dashboard reads the Excel dataset and recalculates the analysis based on the selected filter values.

## Key Business Insight

The most important business opportunity is improving second-purchase conversion.

High-Value One-Time customers contribute approximately **₹63.52 million** in revenue. Converting a portion of these customers into repeat buyers represents a significant retention opportunity.

The current repeat customer rate of **5.5%** also indicates that customer retention should receive greater attention in future marketing and sales strategies.

## Recommended Next Actions

1. Build a second-purchase campaign for **High-Value One-Time** customers within 30 days of purchase.
2. Create a VIP retention program for **Loyal High-Value** customers.
3. Test category-specific bundles to increase Average Order Value.
4. Add marketing attribution, discounts, returns, and customer acquisition cost to the next version of the data model.
5. Extend the time window beyond one year so churn, retention curves, and customer lifetime value can be estimated more reliably.

## Reproducibility

The analysis was completed in Python using **pandas** and **Plotly**.

The RFM analysis is implemented in:

`scripts/rfm_analysis.py`

The source dataset is:

`data/ApexPlanet_DataAnalytics_Dataset.xlsx`

The generated RFM summary is:

`data/ApexPlanet_RFM_Segment_Summary.csv`

The interactive dashboard is:

`index.html`

The dashboard uses the Excel dataset as its data source and provides client-side filtering and interactive visualizations.

## Project Outputs

The completed project contains:

- Core KPI analysis
- RFM customer segmentation
- RFM segment summary
- Deep-dive analytical report
- Interactive HTML dashboard
- Dashboard screenshot
- Business findings
- Business recommendations

## Conclusion

The analysis shows strong revenue generation but low repeat customer activity.

The RFM segmentation identifies High-Value One-Time customers as the most important segment for second-purchase conversion. Loyal High-Value customers also represent an important retention group.

The interactive dashboard provides a practical way to monitor revenue, customers, orders, customer segments, categories and cities while applying filters to support business decision-making.
