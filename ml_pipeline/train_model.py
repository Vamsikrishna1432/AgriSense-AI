import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os

DATA_FILE = "dummy_crop_yield.csv"
MODEL_OUTPUT = "xgboost_agri_model.pkl"
RF_OUTPUT = "rf_baseline_model.pkl"

def main():
    if not os.path.exists(DATA_FILE):
        print(f"Dataset {DATA_FILE} not found. Please run generate_dummy_data.py first.")
        return
        
    print("Loading data...")
    df = pd.read_csv(DATA_FILE)
    
    # Feature columns based on project specs
    features = [
        'temperature', 'humidity', 'soil_moisture', 'solar_radiation',
        'temp_avg', 'humidity_trend', 'soil_decay_rate', 'light_duration'
    ]
    target = 'crop_yield'
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("--------------------------------------------------")
    print("Training Random Forest (Baseline Model)...")
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)
    rf_preds = rf_model.predict(X_test)
    rf_r2 = r2_score(y_test, rf_preds)
    print(f"Random Forest R^2 Score: {rf_r2:.4f}")
    
    print("--------------------------------------------------")
    print("Training XGBoost (Primary Model 🔥)...")
    xgb_model = xgb.XGBRegressor(
        objective='reg:squarederror',
        n_estimators=150,
        learning_rate=0.1,
        max_depth=5,
        random_state=42
    )
    xgb_model.fit(X_train, y_train)
    xgb_preds = xgb_model.predict(X_test)
    xgb_r2 = r2_score(y_test, xgb_preds)
    print(f"XGBoost R^2 Score: {xgb_r2:.4f}")
    
    print("--------------------------------------------------")
    if xgb_r2 > rf_r2:
        print("Insight: XGBoost outperformed Random Forest! Standard for this dataset.")
    else:
        print("Insight: Random Forest outperformed XGBoost. This can happen with random dummy data.")
        
    # Save the models
    joblib.dump(xgb_model, MODEL_OUTPUT)
    joblib.dump(rf_model, RF_OUTPUT)
    print(f"Saved primary model to {MODEL_OUTPUT}")

if __name__ == "__main__":
    main()
