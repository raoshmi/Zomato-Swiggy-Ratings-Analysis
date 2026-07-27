"""
Zomato Rating Prediction - Model Trainer & Persister
=====================================================
Trains and persists RandomForestRegressor and LabelEncoders to joblib
for instant zero-latency predictions in Streamlit & Web API.
"""

import os
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

def train_and_save_model(csv_path: str = "outputs/cleaned_zomato.csv", out_dir: str = "outputs"):
    os.makedirs(out_dir, exist_ok=True)
    
    if not os.path.exists(csv_path):
        if os.path.exists("../outputs/cleaned_zomato.csv"):
            csv_path = "../outputs/cleaned_zomato.csv"
        else:
            raise FileNotFoundError(f"Cleaned CSV dataset not found at {csv_path}")

    df = pd.read_csv(csv_path)
    
    cost_col = [c for c in df.columns if "cost" in c][0]
    
    features = ["online_order", "book_table", "votes", cost_col, "location", "rest_type"]
    target = "rate"
    
    ml_df = df[features + [target]].dropna().copy()
    
    encoders = {}
    cat_cols = ["location", "rest_type"]
    for col in cat_cols:
        le = LabelEncoder()
        ml_df[col] = le.fit_transform(ml_df[col].astype(str))
        encoders[col] = le
        
    X = ml_df[features]
    y = ml_df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    
    score = model.score(X_test, y_test)
    print(f"[+] Model trained successfully. Test R^2 Score: {score:.4f}")
    
    model_file = os.path.join(out_dir, "zomato_model.joblib")
    encoder_file = os.path.join(out_dir, "encoders.joblib")
    
    joblib.dump(model, model_file)
    joblib.dump(encoders, encoder_file)
    
    print(f"[+] Model saved to '{model_file}'")
    print(f"[+] Encoders saved to '{encoder_file}'")

if __name__ == "__main__":
    train_and_save_model()
