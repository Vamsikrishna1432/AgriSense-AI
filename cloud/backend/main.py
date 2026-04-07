from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import sqlite3
import joblib
import pandas as pd
import os
import random

app = FastAPI(title="AgriSense AI API")

# Allow CORS for the dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = "agrisense.db"
MODEL_PATH = os.path.join(os.path.dirname(__file__), '../../ml_pipeline/xgboost_agri_model.pkl')

# Initialize DB
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS sensor_data
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  device_id TEXT,
                  temperature REAL,
                  humidity REAL,
                  soil REAL,
                  light REAL,
                  pump_status TEXT,
                  predicted_yield REAL,
                  disease_risk TEXT,
                  irrigation_action TEXT,
                  timestamp TEXT)''')
    conn.commit()
    conn.close()

init_db()

# Load Model
ml_model = None
try:
    if os.path.exists(MODEL_PATH):
        ml_model = joblib.load(MODEL_PATH)
        print("✅ XGBoost Model loaded successfully!")
    else:
        print("⚠️ Model not found! Run ml_pipeline/train_model.py first. Running in mock-ML mode.")
except Exception as e:
    print(f"Failed to load model: {e}")

class SensorPayload(BaseModel):
    device_id: str
    temperature: float
    humidity: float
    soil: float
    light: float
    pump_status: str
    timestamp: Optional[str] = None

class SystemStatus(BaseModel):
    status: str
    latest_data: dict
    history: List[dict]

@app.post("/api/sensor_data")
def receive_data(payload: SensorPayload):
    # 1. Feature Engineering (mocking historical trends)
    # In a real system, we'd query past 24h data from DB.
    temp_avg = payload.temperature + random.uniform(-1, 1)
    humidity_trend = 0  # mock
    soil_decay_rate = 0.5  # mock
    light_duration = 8.0  # mock

    # 2. ML Prediction (Yield & Risk)
    predicted_yield = 0.0
    disease_risk = "Low"

    if ml_model:
        df = pd.DataFrame([{
            'temperature': payload.temperature,
            'humidity': payload.humidity,
            'soil_moisture': payload.soil,
            'solar_radiation': payload.light,
            'temp_avg': temp_avg,
            'humidity_trend': humidity_trend,
            'soil_decay_rate': soil_decay_rate,
            'light_duration': light_duration
        }])
        pred = ml_model.predict(df)[0]
        predicted_yield = round(float(pred), 2)
    else:
        # Mock prediction if no model
        predicted_yield = round(5.0 + (payload.temperature - 25) * 0.1, 2)

    if payload.temperature > 28 and payload.humidity > 75:
        disease_risk = "High"

    # 3. Hybrid Decision Engine (Rules + ML)
    # Example: If ML says high yield but soil is dry, irrigate.
    # We output an 'irrigation_action' that the frontend can see (and gateway could theoretically fetch)
    irrigation_action = "NONE"
    
    # Assuming soil > 600 is dry
    if payload.soil > 600:
        if predicted_yield > 4.5:
            irrigation_action = "CRITICAL_IRRIGATE" # High yield plant at risk of drying
        else:
            irrigation_action = "STANDARD_IRRIGATE"
    elif disease_risk == "High" and payload.humidity > 85:
        irrigation_action = "STOP_IRRIGATE_DISEASE_RISK"

    # 4. Save to Database
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    params = (
        payload.device_id, payload.temperature, payload.humidity,
        payload.soil, payload.light, payload.pump_status,
        predicted_yield, disease_risk, irrigation_action, payload.timestamp
    )
    c.execute('''INSERT INTO sensor_data 
                 (device_id, temperature, humidity, soil, light, pump_status, 
                  predicted_yield, disease_risk, irrigation_action, timestamp)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', params)
    conn.commit()
    conn.close()

    return {"status": "ok", "action": irrigation_action}

@app.get("/api/dashboard")
def get_dashboard_data():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM sensor_data ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()
    
    if not rows:
        return {"status": "empty", "latest_data": {}, "history": []}
        
    cols = ['id', 'device_id', 'temperature', 'humidity', 'soil', 'light', 
            'pump_status', 'predicted_yield', 'disease_risk', 'irrigation_action', 'timestamp']
    
    history = [dict(zip(cols, row)) for row in rows]
    latest = history[0]
    
    return {"status": "ok", "latest_data": latest, "history": history[::-1]}

if __name__ == "__main__":
    import uvicorn
    # Make sure this runs on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
