import pandas as pd
import numpy as np
import os

def generate_data(num_samples=1000, output_path="dummy_crop_yield.csv"):
    np.random.seed(42)
    
    # 1. Base Variables
    temperature = np.random.normal(25, 5, num_samples) # 15 to 35 C
    humidity = np.random.normal(60, 15, num_samples) # 30% to 90%
    soil_moisture = np.random.normal(400, 150, num_samples) # Analog values: 100 to 800
    solar_radiation = np.random.normal(500, 200, num_samples) # LDR roughly

    # 2. Add Feature Engineering columns right away (simulating what the user wants)
    # The spec emphasizes: temp_avg, humidity_trend, soil_decay_rate, light_duration
    temp_avg = temperature + np.random.normal(0, 1, num_samples) # Smoothed
    humidity_trend = np.random.choice([-1, 0, 1], num_samples)
    soil_decay_rate = np.random.uniform(0.1, 1.5, num_samples)
    light_duration = np.random.uniform(4, 14, num_samples) # Hours of light

    # 3. Simulate Target Variables (Yield & Risk)
    # Yield is higher when temp is 20-30, moisture is around 300-500 (lower is wetter on some sensors)
    yield_base = 5.0 # tons per hectare
    
    # Adjust yield based on conditions
    yield_adjustment = (
        -0.1 * abs(temperature - 25) + 
        0.05 * (humidity - 50) - 
        0.01 * abs(soil_moisture - 400) +
        0.5 * light_duration
    )
    
    crop_yield = yield_base + yield_adjustment + np.random.normal(0, 0.5, num_samples)
    crop_yield = np.clip(crop_yield, 1.0, 15.0)

    # Disease Risk Class (0 = Low, 1 = High)
    # High risk when it's hot and highly humid
    disease_risk = ((temperature > 28) & (humidity > 75)).astype(int)

    df = pd.DataFrame({
        'temperature': temperature,
        'humidity': humidity,
        'soil_moisture': soil_moisture,
        'solar_radiation': solar_radiation,
        'temp_avg': temp_avg,
        'humidity_trend': humidity_trend,
        'soil_decay_rate': soil_decay_rate,
        'light_duration': light_duration,
        'crop_yield': crop_yield,
        'disease_risk': disease_risk
    })
    
    df.to_csv(output_path, index=False)
    print(f"Dataset generated at {output_path} with {num_samples} samples.")

if __name__ == "__main__":
    generate_data()
