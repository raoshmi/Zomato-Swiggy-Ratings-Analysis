# 📊 Zomato & Swiggy Restaurant Analytics — Senior Business Analyst Portfolio

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Live_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://zomato-swiggy-ratings-analysis-mrvexx6j2twc3vt54khqsa.streamlit.app/)
[![HTML5 Dashboard](https://img.shields.io/badge/Web_Dashboard-Live_Netlify-E23744?style=for-the-badge&logo=html5&logoColor=white)](https://clinquant-florentine-b14176.netlify.app)
[![Pandas](https://img.shields.io/badge/Pandas-2.0+-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org)
[![Power BI](https://img.shields.io/badge/Power_BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)](#power-bi-dashboard-blueprint)
[![Tableau](https://img.shields.io/badge/Tableau-LOD_Analytics-E97627?style=for-the-badge&logo=tableau&logoColor=white)](#tableau-dashboard-blueprint)
[![SQL](https://img.shields.io/badge/SQL-PostgreSQL_8.0+-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](#sql-analytics-suite)

---

## ⚡ Live Interactive Dashboards

1. **🤖 Live Streamlit ML & Analytics Portal**: **[zomato-swiggy-ratings-analysis.streamlit.app](https://zomato-swiggy-ratings-analysis-mrvexx6j2twc3vt54khqsa.streamlit.app/)** — Interactive 6-module portal featuring real-time ML rating prediction, feature attribution waterfalls, locality market gap heatmaps, and competitive metrics.
2. **🌐 Live Glassmorphism Web App**: **[clinquant-florentine-b14176.netlify.app](https://clinquant-florentine-b14176.netlify.app)** — Executive dashboard with Chart.js visuals, restaurant directory search, and a **Real-Time $5M ROI & GOV Simulator Slider**.

---

## 🎯 Executive Stakeholder Brief & Scenario

> **Business Problem**: The VP of Platform Operations & Growth wants to reverse a **0.3-point customer rating decay** across mid-tier dining outlets and determine how to allocate a **$5.0M operational subsidy budget** to maximize Gross Order Value (GOV) and customer retention across Bengaluru's 90+ dining micro-markets.

---

## 🚀 Key Business Decisions & ROI Impact Summary

Rather than simply summarizing historical data, this project delivers **quantified strategic recommendations**:

| Decision / Strategy | Target Segment | Operational Action | Expected Financial / Rating Impact |
| :--- | :--- | :--- | :--- |
| **1. Digital Channel Subsidies** | 1,800 Mid-Tier Outlets (Cost ₹300-500) | Waive onboarding fees & subsidize 90-day delivery logistics | **+0.25 Rating Lift**, **+$3.8M (+19%) GOV** |
| **2. Menu Architecture Rationalization**| Outlets < 3.5 Rating with > 6 Cuisines | Streamline kitchen ops down to top 2 primary cuisines | **15% Reduction in Preparation Latency**, **+0.18 Rating** |
| **3. Premium Reservation Expansion** | Outlets > ₹800 Cost without Table Booking | Implement Zomato Table Booking SaaS at zero upfront cost | **+0.32 Rating Boost**, **$1.2M Annual SaaS Revenue** |

---

## 🔬 Root-Cause & Regression Decomposition

We decomposed customer rating variance using **Standardized OLS Linear Regression** and **Random Forest Feature Importance**:

```
Rating Driver Impact (Standardized OLS Coefficients)
===================================================
[+] Review Volume / Social Proof  : +0.2210  (Self-reinforcing feedback loop)
[+] Online Order Enablement       : +0.1420  (Convenience & delivery discovery)
[+] Table Booking Infrastructure  : +0.1180  (Dine-in experience & zero wait time)
[-] Unmatched Cost Inflation      : -0.0850  (Price hikes without service upgrades)
```

### Segmented Behavioral Drivers:
- **Budget Tier (<= ₹400 for two)**: Driven primarily by **Delivery Velocity & Review Volume (42.1%)**.
- **Premium Tier (> ₹600 for two)**: Driven primarily by **Table Booking Availability & Ambience Type (38.5%)**.

---

## 💻 Tech Stack & Repository Deliverables

```
├── dashboard/                     # Live Standalone Glassmorphism Web App
│   ├── index.html                 # Executive Web Dashboard Entry Point
│   ├── styles.css                 # Dark-mode Glassmorphism CSS Design System
│   └── app.js                     # Chart.js Visualizations & Interactive ROI Slider Math
├── app.py                         # Streamlit Web Application (ML Predictor & Scenario Portal)
├── model_trainer.py               # ML Model Persister (Exports zomato_model.joblib)
├── Untitled-1.py                  # Full Python Pipeline (Data Cleaning, EDA, ML, OLS Decomposition)
├── zomato_sql_analysis.sql        # SQL Analytics Engine (DDL, Data Cleaning, CTEs, Window Functions)
├── power_bi_guide.md              # Power BI Setup (Star Schema Data Model, 15+ DAX Measures)
├── tableau_guide.md               # Tableau Blueprint (LOD Expressions, Calculated Fields, Dashboard Setup)
├── zomato_business_insights.md    # Executive Strategy & Insights Report (ROI, Stakeholder Brief)
└── outputs/                       # Generated Analytics Artifacts
    ├── cleaned_zomato.csv         # Cleaned production dataset (9,037 rows)
    ├── zomato_model.joblib        # Persisted Random Forest ML Model
    ├── encoders.joblib            # Persisted Categorical Label Encoders
    └── summary.json               # JSON export of model performance & OLS coefficients
```

---

## 🛠️ Quick Start & Execution

### 1. Launch Interactive Streamlit App
```bash
# Install dependencies
pip install pandas numpy streamlit joblib scikit-learn

# Train ML model (if not already trained)
python model_trainer.py

# Launch Streamlit app
streamlit run app.py
```

### 2. View Standalone Web Dashboard
Open [dashboard/index.html](file:///c:/Users/User/OneDrive/Desktop/data%20y700/project/zamoto/dashboard/index.html) directly in any browser.

### 3. Run Python End-to-End Pipeline
```bash
python Untitled-1.py
```

---

## ⚖️ Limitations & Next Steps (Analyst Self-Critique)

### Current Data Limitations:
1. **Unobserved Delivery Latency**: Missing order placement & delivery arrival timestamps prevent direct measurement of logistics delays on food ratings.
2. **Missing Repeat Customer Identifiers**: Dataset lacks anonymized customer IDs to track post-delivery repeat purchase cohort retention.
3. **Survival Bias**: Dataset represents active restaurants at scraping time; historical churned venues are unobserved.

### Advanced Roadmap:
- **Causal Inference (Difference-in-Differences)**: Implement propensity score matching to isolate causal rating impact from online order enablement.
- **NLP Review Sentiment Extraction**: Process `reviews_list` text using LDA topic modeling to separate culinary complaints from delivery failures.
