"""
Zomato / Swiggy Ratings Analysis & ML Pipeline
===============================================
Full pipeline: Data Loading -> Cleaning -> EDA -> Visualizations -> ML Model -> Output Export
Uses the Zomato Kaggle dataset (zomato.csv)
"""

import os
import json
import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

try:
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

warnings.filterwarnings("ignore")
sns.set_theme(style="darkgrid", palette="muted")

# ─────────────────────────────────────────────
# 1. DATA LOADING
# ─────────────────────────────────────────────

def load_data(path: str = "zomato.csv") -> pd.DataFrame:
    """Load the Zomato Kaggle dataset."""
    if not os.path.exists(path):
        if os.path.exists("zomato.csv"):
            path = "zomato.csv"
        elif os.path.exists(r"C:\Users\User\OneDrive\Desktop\data y700\project\zamoto\zomato.csv"):
            path = r"C:\Users\User\OneDrive\Desktop\data y700\project\zamoto\zomato.csv"
    df = pd.read_csv(path, encoding="latin-1")
    print(f"[+] Loaded {df.shape[0]:,} rows x {df.shape[1]} columns from '{path}'")
    return df


# ─────────────────────────────────────────────
# 2. DATA CLEANING & PREPROCESSING
# ─────────────────────────────────────────────

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Full cleaning pipeline using Pandas and NumPy."""
    df = df.copy()

    # --- Column name standardisation ---
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[\s/]+", "_", regex=True)
    )

    # --- Rate column: "4.1/5" -> 4.1, handle 'NEW' / '-' ---
    if "rate" in df.columns:
        df["rate"] = (
            df["rate"]
            .astype(str)
            .str.extract(r"(\d+\.?\d*)")[0]
            .astype(float)
        )

    # --- approx_cost: remove commas -> numeric ---
    cost_col = [c for c in df.columns if "cost" in c]
    if cost_col:
        df[cost_col[0]] = (
            df[cost_col[0]]
            .astype(str)
            .str.replace(",", "")
            .pipe(pd.to_numeric, errors="coerce")
        )

    # --- votes: numeric ---
    if "votes" in df.columns:
        df["votes"] = pd.to_numeric(df["votes"], errors="coerce")

    # --- online_order / book_table -> binary ---
    for col in ["online_order", "book_table"]:
        if col in df.columns:
            df[col] = df[col].map({"Yes": 1, "No": 0})

    # --- Drop duplicates & rows missing the target ---
    df.drop_duplicates(subset=["name", "location"], keep="first", inplace=True)
    df.dropna(subset=["rate"], inplace=True)
    df.reset_index(drop=True, inplace=True)

    print(f"[+] After cleaning: {df.shape[0]:,} rows")
    return df


# ─────────────────────────────────────────────
# 3. EXPLORATORY DATA ANALYSIS
# ─────────────────────────────────────────────

def run_eda(df: pd.DataFrame, out_dir: str = "outputs") -> dict:
    """
    Generate EDA stats + save Matplotlib/Seaborn charts.
    Returns a dict of summary stats for the dashboard.
    """
    os.makedirs(out_dir, exist_ok=True)
    stats = {}

    cost_col = [c for c in df.columns if "cost" in c][0] if any("cost" in c for c in df.columns) else None

    # ── 3.1 Rating Distribution ──────────────────
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(df["rate"].dropna(), bins=30, kde=True, color="#E23744", ax=ax)
    ax.set_title("Rating Distribution", fontsize=16, fontweight="bold")
    ax.set_xlabel("Rating (out of 5)")
    fig.tight_layout()
    fig.savefig(f"{out_dir}/rating_distribution.png", dpi=150)
    plt.close()
    stats["avg_rating"] = round(df["rate"].mean(), 2)
    stats["median_rating"] = round(df["rate"].median(), 2)

    # ── 3.2 Top 10 Cuisines by Avg Rating ────────
    if "cuisines" in df.columns:
        cuisine_ratings = (
            df.assign(cuisine=df["cuisines"].str.split(", "))
            .explode("cuisine")
            .groupby("cuisine")["rate"]
            .agg(["mean", "count"])
            .query("count >= 50")
            .sort_values("mean", ascending=False)
            .head(10)
            .reset_index()
        )
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.barplot(data=cuisine_ratings, x="mean", y="cuisine",
                    palette="Reds_r", ax=ax)
        ax.set_title("Top 10 Cuisines by Avg Rating (min 50 restaurants)", fontsize=14)
        ax.set_xlabel("Average Rating")
        fig.tight_layout()
        fig.savefig(f"{out_dir}/top_cuisines.png", dpi=150)
        plt.close()
        stats["top_cuisine"] = cuisine_ratings.iloc[0]["cuisine"] if not cuisine_ratings.empty else "N/A"

    # ── 3.3 Cost vs Rating Scatter ────────────────
    if cost_col:
        sample = df[[cost_col, "rate"]].dropna().sample(min(3000, len(df)), random_state=42)
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.scatter(sample[cost_col], sample["rate"], alpha=0.3, color="#E23744", s=15)
        sns.regplot(data=sample, x=cost_col, y="rate", scatter=False,
                    ax=ax, color="#222")
        ax.set_title("Cost for 2 vs Rating", fontsize=14)
        ax.set_xlabel("Approx Cost for 2 (INR)")
        ax.set_ylabel("Rating")
        fig.tight_layout()
        fig.savefig(f"{out_dir}/cost_vs_rating.png", dpi=150)
        plt.close()

    # ── 3.4 Online Order Impact ───────────────────
    if "online_order" in df.columns:
        oo = df.groupby("online_order")["rate"].mean().reset_index()
        oo["label"] = oo["online_order"].map({1: "Online Order", 0: "No Online Order"})
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.barplot(data=oo, x="label", y="rate", palette=["#aaa", "#E23744"], ax=ax)
        ax.set_title("Online Order vs Avg Rating", fontsize=14)
        ax.set_ylim(0, 5)
        fig.tight_layout()
        fig.savefig(f"{out_dir}/online_order_impact.png", dpi=150)
        plt.close()

    # ── 3.5 Top 15 Locations ─────────────────────
    if "location" in df.columns:
        top_locs = (
            df.groupby("location")["rate"]
            .agg(["mean", "count"])
            .query("count >= 20")
            .sort_values("mean", ascending=False)
            .head(15)
            .reset_index()
        )
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.barplot(data=top_locs, x="mean", y="location",
                    palette="YlOrRd_r", ax=ax)
        ax.set_title("Top 15 Locations by Avg Rating", fontsize=14)
        fig.tight_layout()
        fig.savefig(f"{out_dir}/top_locations.png", dpi=150)
        plt.close()
        stats["top_location"] = top_locs.iloc[0]["location"] if not top_locs.empty else "N/A"

    # ── 3.6 Votes vs Rating Heatmap ──────────────
    if "votes" in df.columns:
        df["vote_bin"] = pd.cut(df["votes"], bins=[0, 50, 200, 500, 1000, 10000],
                                labels=["1-50", "51-200", "201-500", "501-1000", "1000+"])
        df["rate_bin"] = pd.cut(df["rate"], bins=[1, 2, 3, 4, 4.5, 5],
                                labels=["1-2", "2-3", "3-4", "4-4.5", "4.5-5"])
        hm = df.groupby(["rate_bin", "vote_bin"], observed=True).size().unstack(fill_value=0)
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.heatmap(hm, annot=True, fmt="d", cmap="Reds", ax=ax)
        ax.set_title("Restaurant Count: Rating Bin x Vote Bin", fontsize=13)
        fig.tight_layout()
        fig.savefig(f"{out_dir}/votes_rating_heatmap.png", dpi=150)
        plt.close()

    # ── Summary stats ─────────────────────────────
    stats["total_restaurants"] = len(df)
    stats["total_locations"] = df["location"].nunique() if "location" in df.columns else "N/A"
    stats["total_cuisines"] = df["cuisines"].nunique() if "cuisines" in df.columns else "N/A"
    stats["pct_online_order"] = round(df["online_order"].mean() * 100, 1) if "online_order" in df.columns else "N/A"

    print("[+] EDA complete. Charts saved to:", out_dir)
    return stats


# ─────────────────────────────────────────────
# 4. MACHINE LEARNING – RATING PREDICTION
# ─────────────────────────────────────────────

def train_ml_model(df: pd.DataFrame) -> dict:
    """
    Train ML models, Linear Regression OLS decomposition, and Segmented Driver Models.
    """
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import LabelEncoder, StandardScaler
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    cost_col = [c for c in df.columns if "cost" in c]
    features = []
    if "online_order" in df.columns: features.append("online_order")
    if "book_table" in df.columns:   features.append("book_table")
    if "votes" in df.columns:        features.append("votes")
    if cost_col:                     features.append(cost_col[0])
    if "rest_type" in df.columns:    features.append("rest_type")
    if "location" in df.columns:     features.append("location")
    if "listed_in(type)" in df.columns: features.append("listed_in(type)")

    ml_df = df[features + ["rate"]].dropna()

    # Encode categoricals
    le_map = {}
    for col in ml_df.select_dtypes(include="object").columns:
        le = LabelEncoder()
        ml_df[col] = le.fit_transform(ml_df[col].astype(str))
        le_map[col] = le

    X = ml_df[features]
    y = ml_df["rate"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # ── 1. Linear Regression (OLS Root Cause Coefficients) ──
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    lr = LinearRegression()
    lr.fit(X_train_scaled, y_train)
    ols_coefs = dict(zip(features, lr.coef_.round(4)))

    # ── 2. Random Forest ─────────────────────────────
    rf = RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    y_pred_rf = rf.predict(X_test)

    # ── 3. Gradient Boosting ─────────────────────────
    gb = GradientBoostingRegressor(n_estimators=150, max_depth=5, learning_rate=0.05, random_state=42)
    gb.fit(X_train, y_train)
    y_pred_gb = gb.predict(X_test)

    def get_metrics(y_true, y_pred, name):
        return {
            "model": name,
            "MAE":  round(mean_absolute_error(y_true, y_pred), 4),
            "RMSE": round(np.sqrt(mean_squared_error(y_true, y_pred)), 4),
            "R2":   round(r2_score(y_true, y_pred), 4),
        }

    # ── 4. Segmented Driver Models (Budget vs Premium) ──
    budget_df = ml_df[ml_df[cost_col[0]] <= 400] if cost_col else ml_df
    premium_df = ml_df[ml_df[cost_col[0]] > 600] if cost_col else ml_df

    rf_budget = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
    rf_budget.fit(budget_df[features], budget_df["rate"])
    budget_drivers = dict(zip(features, rf_budget.feature_importances_.round(4)))

    rf_premium = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
    rf_premium.fit(premium_df[features], premium_df["rate"])
    premium_drivers = dict(zip(features, rf_premium.feature_importances_.round(4)))

    results = {
        "rf":  get_metrics(y_test, y_pred_rf, "Random Forest"),
        "gb":  get_metrics(y_test, y_pred_gb, "Gradient Boosting"),
        "ols_coefficients": ols_coefs,
        "feature_importances": dict(
            zip(features, rf.feature_importances_.round(4))
        ),
        "segmented_drivers": {
            "budget_tier_drivers": budget_drivers,
            "premium_tier_drivers": premium_drivers,
        },
        "best_model": "Random Forest" if mean_absolute_error(y_test, y_pred_rf) <= mean_absolute_error(y_test, y_pred_gb) else "Gradient Boosting",
    }

    print("\n[+] ML & Root-Cause Modeling Results:")
    for k in ["rf", "gb"]:
        r = results[k]
        print(f"  {r['model']:20s}  MAE={r['MAE']}  RMSE={r['RMSE']}  R2={r['R2']}")
    print("  Standardized OLS Coefficients (Marginal Impact):", ols_coefs)
    print("  Segmented Drivers (Budget vs Premium):")
    print("    Budget Tier Top Driver:", max(budget_drivers, key=budget_drivers.get))
    print("    Premium Tier Top Driver:", max(premium_drivers, key=premium_drivers.get))
    return results


# ─────────────────────────────────────────────
# 5. INTERACTIVE PLOTLY CHARTS (HTML export)
# ─────────────────────────────────────────────

def build_interactive_charts(df: pd.DataFrame, out_dir: str = "outputs"):
    """Save interactive Plotly charts as standalone HTML files."""
    os.makedirs(out_dir, exist_ok=True)
    cost_col = [c for c in df.columns if "cost" in c]

    if HAS_PLOTLY:
        # ── Rating distribution ───────────────────────
        fig = px.histogram(df, x="rate", nbins=30, title="Rating Distribution",
                           color_discrete_sequence=["#E23744"],
                           labels={"rate": "Rating"})
        fig.update_layout(bargap=0.05, template="plotly_white")
        fig.write_html(f"{out_dir}/interactive_rating_dist.html")

        # ── Cost vs Rating bubble ─────────────────────
        if cost_col and "votes" in df.columns:
            sample = df[[cost_col[0], "rate", "votes", "name"]].dropna().sample(
                min(2000, len(df)), random_state=42)
            fig2 = px.scatter(sample, x=cost_col[0], y="rate",
                              size="votes", hover_name="name",
                              title="Cost for 2 vs Rating (bubble = votes)",
                              color="rate", color_continuous_scale="RdYlGn",
                              labels={cost_col[0]: "Approx Cost (INR)", "rate": "Rating"})
            fig2.update_layout(template="plotly_white")
            fig2.write_html(f"{out_dir}/interactive_cost_vs_rating.html")

        # ── Location box plot ─────────────────────────
        if "location" in df.columns:
            top_locs = df["location"].value_counts().head(12).index
            loc_df = df[df["location"].isin(top_locs)]
            fig3 = px.box(loc_df, x="location", y="rate",
                          title="Rating Distribution by Location (Top 12)",
                          color="location",
                          labels={"rate": "Rating", "location": "Location"})
            fig3.update_layout(template="plotly_white", showlegend=False,
                               xaxis_tickangle=-30)
            fig3.write_html(f"{out_dir}/interactive_location_boxplot.html")

        print("[+] Interactive Plotly charts saved.")


# ─────────────────────────────────────────────
# 6. MAIN PIPELINE
# ─────────────────────────────────────────────

if __name__ == "__main__":
    # Step 1: Load
    df_raw = load_data("zomato.csv")

    # Step 2: Clean
    df = clean_data(df_raw)

    # Save cleaned dataset for SQL / Power BI / Tableau import
    cleaned_path = os.path.join("outputs", "cleaned_zomato.csv")
    df.to_csv(cleaned_path, index=False)
    print(f"[+] Saved cleaned dataset to '{cleaned_path}'")

    # Step 3: EDA + static charts
    stats = run_eda(df, out_dir="outputs")

    # Step 4: ML
    ml_results = train_ml_model(df)

    # Step 5: Interactive charts
    build_interactive_charts(df, out_dir="outputs")

    # Step 6: Save summary for dashboard
    summary = {**stats, "ml": ml_results}
    with open("outputs/summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print("\n[+] Pipeline complete! All outputs saved to outputs/ directory.")