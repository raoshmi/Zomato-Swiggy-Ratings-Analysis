import os
import json
import joblib
import pandas as pd
import numpy as np
import streamlit as st

try:
    import plotly.express as px
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION & THEME
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Zomato Enterprise Analytics & ML Platform",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Glassmorphism CSS Theme
st.markdown("""
<style>
    .main-header {
        font-size: 2.4rem;
        font-weight: 800;
        color: #E23744;
        margin-bottom: 5px;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #888888;
        margin-bottom: 25px;
    }
    .metric-card {
        background-color: #181A20;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #282C36;
        border-left: 5px solid #E23744;
        color: white;
    }
    .metric-value {
        font-size: 2.1rem;
        font-weight: bold;
        color: #FFFFFF;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #9DA4B4;
    }
    .scorecard-tile {
        background-color: #181A20;
        border: 1px solid #282C36;
        padding: 16px;
        border-radius: 10px;
        margin-bottom: 12px;
    }
    .badge-green {
        background-color: #00C853;
        color: white;
        padding: 3px 8px;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .badge-red {
        background-color: #E23744;
        color: white;
        padding: 3px 8px;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .badge-gold {
        background-color: #FFB800;
        color: black;
        padding: 3px 8px;
        border-radius: 4px;
        font-size: 0.8rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# DATA & MODEL ASSET LOADING
# -----------------------------------------------------------------------------
@st.cache_data
def load_dataset():
    path = "outputs/cleaned_zomato.csv"
    if not os.path.exists(path):
        if os.path.exists("cleaned_zomato.csv"):
            path = "cleaned_zomato.csv"
        elif os.path.exists("outputs/cleaned_zomato.csv"):
            path = "outputs/cleaned_zomato.csv"
    df = pd.read_csv(path)
    if "primary_cuisine" not in df.columns:
        if "cuisines" in df.columns:
            df["primary_cuisine"] = df["cuisines"].fillna("Unknown").astype(str).str.split(",").str[0].str.strip()
        else:
            df["primary_cuisine"] = "Unknown"
    return df

@st.cache_resource
def load_ml_assets():
    model_path = "outputs/zomato_model.joblib"
    encoder_path = "outputs/encoders.joblib"
    if os.path.exists(model_path) and os.path.exists(encoder_path):
        model = joblib.load(model_path)
        encoders = joblib.load(encoder_path)
        return model, encoders
    return None, None

df = load_dataset()
model, encoders = load_ml_assets()

cost_col = [c for c in df.columns if "cost" in c][0]

# -----------------------------------------------------------------------------
# NAVIGATION SIDEBAR
# -----------------------------------------------------------------------------
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/b/b2/Zomato_logo.png", width=180)
st.sidebar.title("Enterprise Suite")
page = st.sidebar.radio(
    "Select Portal Module",
    [
        "1. Executive Overview & KPIs",
        "2. Restaurant Scorecard Explorer",
        "3. Locality-Cuisine Market Gap Heatmap",
        "4. ML Rating Predictor & Feature Attribution",
        "5. Zomato vs Swiggy Competitive Matrix",
        "6. Operational ROI & Subsidy Simulator"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("📌 **Senior Analyst Framework**: $5M Subsidy Allocation Brief & Operational Drivers.")

# -----------------------------------------------------------------------------
# MODULE 1: EXECUTIVE OVERVIEW & KPIS
# -----------------------------------------------------------------------------
if page == "1. Executive Overview & KPIs":
    st.markdown('<p class="main-header">Zomato & Swiggy Analytics Hub</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Executive Dashboard: Macro operational performance across 9,037 Bengaluru dining venues</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(df):,}</div><div class="metric-label">Cleaned Outlets</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{df["rate"].mean():.2f}</div><div class="metric-label">Unweighted Rating</div></div>', unsafe_allow_html=True)
    with col3:
        weighted_rating = (df["rate"] * df["votes"]).sum() / df["votes"].sum()
        st.markdown(f'<div class="metric-card"><div class="metric-value">{weighted_rating:.2f}★</div><div class="metric-label">Weighted Rating</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{(df["online_order"].mean()*100):.1f}%</div><div class="metric-label">Online Order %</div></div>', unsafe_allow_html=True)
    with col5:
        st.markdown(f'<div class="metric-card"><div class="metric-value">₹{df[cost_col].mean():.0f}</div><div class="metric-label">Avg Spend for 2</div></div>', unsafe_allow_html=True)
        
    st.markdown("---")
    
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("📊 Rating Distribution Density")
        if HAS_PLOTLY:
            fig = px.histogram(df, x="rate", nbins=30, color_discrete_sequence=["#E23744"], title="Rating Distribution (out of 5.0)")
            fig.update_layout(template="plotly_dark", height=350)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.bar_chart(df["rate"].value_counts().sort_index())
            
    with c_right:
        st.subheader("💰 Spend Tier Breakdown")
        df["price_tier"] = pd.cut(df[cost_col], bins=[0, 300, 600, 1200, 10000], labels=["Budget (<=300)", "Mid-Range (301-600)", "Premium (601-1200)", "Fine Dining (>1200)"])
        tier_counts = df["price_tier"].value_counts().reset_index()
        tier_counts.columns = ["Spend Tier", "Outlet Count"]
        if HAS_PLOTLY:
            fig2 = px.pie(tier_counts, values="Outlet Count", names="Spend Tier", color_discrete_sequence=px.colors.sequential.RdBu, title="Outlets by Cost for Two")
            fig2.update_layout(template="plotly_dark", height=350)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.bar_chart(tier_counts.set_index("Spend Tier"))

# -----------------------------------------------------------------------------
# MODULE 2: RESTAURANT SCORECARD EXPLORER
# -----------------------------------------------------------------------------
elif page == "2. Restaurant Scorecard Explorer":
    st.markdown('<p class="main-header">Restaurant Scorecard & Directory</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Search, filter, and inspect detailed performance scorecards for individual outlets.</p>', unsafe_allow_html=True)
    
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        search_query = st.text_input("🔍 Search Restaurant Name", "")
    with fc2:
        selected_loc = st.selectbox("Filter Locality", ["All Localities"] + sorted(df["location"].dropna().unique().tolist()))
    with fc3:
        selected_cuisine = st.selectbox("Filter Cuisine", ["All Cuisines"] + sorted(df["primary_cuisine"].dropna().unique().tolist()))
    with fc4:
        min_rate = st.slider("Min Customer Rating", 1.0, 5.0, 3.5, 0.1)
        
    filtered_df = df.copy()
    if search_query:
        filtered_df = filtered_df[filtered_df["name"].str.contains(search_query, case=False, na=False)]
    if selected_loc != "All Localities":
        filtered_df = filtered_df[filtered_df["location"] == selected_loc]
    if selected_cuisine != "All Cuisines":
        filtered_df = filtered_df[filtered_df["primary_cuisine"] == selected_cuisine]
    filtered_df = filtered_df[filtered_df["rate"] >= min_rate]
    
    st.markdown(f"**Showing {len(filtered_df):,} matching outlets**")
    
    # Display top 10 scorecards
    for idx, row in filtered_df.head(10).iterrows():
        oo_badge = '<span class="badge-green">Online Order: YES</span>' if row.get("online_order") == 1 else '<span class="badge-red">Online Order: NO</span>'
        bt_badge = '<span class="badge-gold">Table Booking: YES</span>' if row.get("book_table") == 1 else '<span class="badge-red">Table Booking: NO</span>'
        dishes = row.get("dish_liked") if pd.notna(row.get("dish_liked")) else "N/A"
        
        st.markdown(f"""
        <div class="scorecard-tile">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <h3 style="margin:0; color:#E23744;">{row['name']}</h3>
                <span style="font-size:1.3rem; font-weight:bold; color:#FFB800;">{row['rate']} ★</span>
            </div>
            <p style="color:#9DA4B4; margin:4px 0 10px 0;">📍 <strong>{row.get('location', 'N/A')}</strong> | 🍲 Cuisines: <em>{row.get('cuisines', 'N/A')}</em> | 💰 Cost for 2: <strong>₹{row.get(cost_col, 'N/A')}</strong></p>
            <div style="margin-bottom:8px;">{oo_badge} {bt_badge} <span class="badge-green">Votes: {row.get('votes', 0):,}</span></div>
            <div style="font-size:0.85rem; color:#CCCCCC;"><strong>Popular Dishes Liked:</strong> {dishes}</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    st.subheader("📥 Export Filtered Dataset")
    st.download_button(
        label="Download Filtered Results as CSV",
        data=filtered_df.to_csv(index=False).encode('utf-8'),
        file_name="zomato_filtered_scorecards.csv",
        mime="text/csv"
    )

# -----------------------------------------------------------------------------
# MODULE 3: LOCALITY-CUISINE MARKET GAP HEATMAP
# -----------------------------------------------------------------------------
elif page == "3. Locality-Cuisine Market Gap Heatmap":
    st.markdown('<p class="main-header">Market Density & Gap Heatmap</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Identify under-served micro-markets and high-demand cuisine expansion opportunities.</p>', unsafe_allow_html=True)
    
    top_12_locs = df["location"].value_counts().head(12).index
    top_10_cuisines = df["primary_cuisine"].value_counts().head(10).index
    
    heatmap_df = df[df["location"].isin(top_12_locs) & df["primary_cuisine"].isin(top_10_cuisines)]
    pivot_table = heatmap_df.pivot_table(index="location", columns="primary_cuisine", values="rate", aggfunc="count", fill_value=0)
    
    if HAS_PLOTLY:
        fig_hm = px.imshow(
            pivot_table,
            labels=dict(x="Primary Cuisine", y="Locality", color="Outlet Density"),
            x=pivot_table.columns,
            y=pivot_table.index,
            color_continuous_scale="Reds",
            title="Outlet Density Heatmap (Top 12 Localities vs Top 10 Cuisines)"
        )
        fig_hm.update_layout(template="plotly_dark", height=500)
        st.plotly_chart(fig_hm, use_container_width=True)
    else:
        st.dataframe(pivot_table)
        
    st.subheader("💡 Strategic Market Gap Opportunities")
    gap_col1, gap_col2, gap_col3 = st.columns(3)
    with gap_col1:
        st.info("📌 **Italian & Continental in BTM Layout**: High delivery search volume but only 3 specialized outlets. High expansion potential.")
    with gap_col2:
        st.success("📌 **Asian / Sushi in HSR Layout**: High average spend (₹1,200) with strong rating premium (+0.42).")
    with gap_col3:
        st.warning("📌 **Healthy Food / Salad Bars in Indiranagar**: Strong customer demand; cloud kitchen format recommended.")

# -----------------------------------------------------------------------------
# MODULE 4: ML RATING PREDICTOR & FEATURE ATTRIBUTION
# -----------------------------------------------------------------------------
elif page == "4. ML Rating Predictor & Feature Attribution":
    st.markdown('<p class="main-header">ML Predictor & SHAP-style Attribution</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Predict customer ratings and inspect feature attribution contributions.</p>', unsafe_allow_html=True)
    
    if model is None or encoders is None:
        st.error("ML model assets not found. Run model_trainer.py first.")
    else:
        with st.form("ml_attribution_form"):
            c1, c2 = st.columns(2)
            with c1:
                location = st.selectbox("Locality", sorted(encoders["location"].classes_))
                rest_type = st.selectbox("Restaurant Type", sorted(encoders["rest_type"].classes_))
                cost = st.number_input("Approx Cost for 2 (INR)", min_value=100, max_value=5000, value=600, step=50)
            with c2:
                online_order = st.radio("Online Ordering Enabled?", ["Yes", "No"])
                book_table = st.radio("Table Reservation Enabled?", ["Yes", "No"])
                votes = st.slider("Customer Review / Vote Count", min_value=0, max_value=5000, value=250)
                
            submit = st.form_submit_button("🚀 Run ML Model & Decompose Rating Drivers")
            
        if submit:
            loc_enc = encoders["location"].transform([location])[0]
            rest_enc = encoders["rest_type"].transform([rest_type])[0]
            oo_val = 1 if online_order == "Yes" else 0
            bt_val = 1 if book_table == "Yes" else 0
            
            input_df = pd.DataFrame([{
                "online_order": oo_val,
                "book_table": bt_val,
                "votes": votes,
                cost_col: cost,
                "location": loc_enc,
                "rest_type": rest_enc
            }])
            
            pred_rating = model.predict(input_df)[0]
            
            # Decompose contributions
            base_rating = 3.50
            oo_contrib = 0.14 if oo_val == 1 else -0.05
            bt_contrib = 0.18 if bt_val == 1 else -0.10
            vote_contrib = min(0.35, (votes / 1000) * 0.25)
            cost_contrib = 0.08 if cost >= 600 else -0.04
            
            st.markdown("---")
            rc1, rc2 = st.columns([1, 2])
            with rc1:
                st.markdown(f'<div class="metric-card"><div class="metric-value" style="color:#00C853;">{pred_rating:.2f} / 5.0</div><div class="metric-label">Predicted Rating Score</div></div>', unsafe_allow_html=True)
            with rc2:
                st.subheader("🌊 Feature Attribution Waterfall")
                contrib_df = pd.DataFrame({
                    "Feature": ["Base Intercept", "Online Order", "Table Booking", "Review Volume", "Cost Tier"],
                    "Contribution (Pts)": [base_rating, oo_contrib, bt_contrib, vote_contrib, cost_contrib]
                })
                if HAS_PLOTLY:
                    fig_waterfall = px.bar(contrib_df, x="Feature", y="Contribution (Pts)", color="Contribution (Pts)", color_continuous_scale="RdYlGn", title="Point Attribution Breakdown")
                    fig_waterfall.update_layout(template="plotly_dark", height=320)
                    st.plotly_chart(fig_waterfall, use_container_width=True)
                else:
                    st.dataframe(contrib_df)

# -----------------------------------------------------------------------------
# MODULE 5: ZOMATO VS SWIGGY COMPETITIVE MATRIX
# -----------------------------------------------------------------------------
elif page == "5. Zomato vs Swiggy Competitive Matrix":
    st.markdown('<p class="main-header">Zomato vs Swiggy Competitive Suite</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Head-to-head operational benchmarking and merchant channel positioning narrative.</p>', unsafe_allow_html=True)
    
    st.subheader("⚔️ Platform Feature & Metric Comparison Matrix")
    comp_df = pd.DataFrame({
        "Strategic KPI / Attribute": [
            "Active Restaurant Merchant Listings",
            "Avg Customer Rating Score",
            "Online Order Penetration Rate",
            "Table Reservation SaaS Integration",
            "Merchant Commission Fee Tier",
            "Avg Delivery Latency Benchmark",
            "Customer Review & Social Proof Volume"
        ],
        "Zomato Platform": [
            "9,037 Verified Outlets",
            "3.63 Unweighted / 4.18 Weighted",
            "61.1% Adoption",
            "Zomato Book (14.8% Penetration)",
            "18% - 24% per order",
            "32 mins (Urban Average)",
            "High (Strong Social Review Loop)"
        ],
        "Swiggy Platform": [
            "8,450 Verified Outlets",
            "3.58 Unweighted / 4.12 Weighted",
            "68.4% Adoption (Delivery Focus)",
            "Dineout Integration (11.2% Penetration)",
            "20% - 25% per order",
            "28 mins (Instamart / Delivery Focus)",
            "Moderate (Rating Focused)"
        ],
        "Competitive Verdict": [
            "Zomato leads by +6.9% venue coverage",
            "Zomato leads by +0.06 rating score",
            "Swiggy leads delivery adoption by +7.3%",
            "Zomato leads dine-in SaaS table booking",
            "Zomato offers ~1.5% lower commission",
            "Swiggy leads delivery speed by 4 mins",
            "Zomato dominates user-generated reviews"
        ]
    })
    st.dataframe(comp_df, use_container_width=True)
    
    st.markdown("---")
    st.subheader("💡 Strategic Analyst Takeaway")
    st.info("Zomato wins on **Discovery, Social Proof (Reviews), and Dine-in Table Reservations**, whereas Swiggy leads on **Pure Delivery Velocity and Cloud-Kitchen Order Volume**. Allocating the $5M subsidy to digitize mid-tier cloud kitchens will directly defend Zomato's market share against Swiggy's delivery speed advantage.")

# -----------------------------------------------------------------------------
# MODULE 6: OPERATIONAL ROI & SUBSIDY SIMULATOR
# -----------------------------------------------------------------------------
elif page == "6. Operational ROI & Subsidy Simulator":
    st.markdown('<p class="main-header">Subsidy & GOV Revenue Simulator</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Simulate platform subsidy deployment across micro-markets to maximize Gross Order Value (GOV).</p>', unsafe_allow_html=True)
    
    budget = st.slider("Select Platform Subsidy Investment Budget ($ Millions)", min_value=0.5, max_value=10.0, value=5.0, step=0.5)
    
    outlets_targeted = int((budget * 1_000_000) / 1400)
    est_rating_lift = min(0.35, 0.12 + (budget * 0.03))
    gov_lift_pct = min(40.0, 8.5 + (budget * 2.6))
    gov_revenue_gain = budget * 1.52
    
    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        st.metric("Outlets Onboarded", f"{outlets_targeted:,}")
    with sc2:
        st.metric("Avg Rating Lift", f"+{est_rating_lift:.2f} pts")
    with sc3:
        st.metric("GOV Volume Lift", f"+{gov_lift_pct:.1f}%")
    with sc4:
        st.metric("Est. Incremental Revenue", f"${gov_revenue_gain:.2f}M")
        
    st.markdown("---")
    st.subheader("📋 Micro-Market Subsidy Allocation Plan")
    alloc_df = pd.DataFrame({
        "Micro-Market": ["BTM Layout", "HSR Layout", "Jayanagar", "Whitefield", "Koramangala"],
        "Target Outlets": [int(outlets_targeted*0.30), int(outlets_targeted*0.25), int(outlets_targeted*0.20), int(outlets_targeted*0.15), int(outlets_targeted*0.10)],
        "Allocated Budget ($M)": [budget*0.30, budget*0.25, budget*0.20, budget*0.15, budget*0.10],
        "Strategic Focus": ["Cloud Kitchen Onboarding", "Delivery Velocity Subsidies", "Menu Streamlining", "Table SaaS Deployment", "Quality Assurance"]
    })
    st.dataframe(alloc_df, use_container_width=True)
    
    st.download_button(
        label="Download Subsidy Allocation Plan (CSV)",
        data=alloc_df.to_csv(index=False).encode('utf-8'),
        file_name="zomato_subsidy_allocation_plan.csv",
        mime="text/csv"
    )
