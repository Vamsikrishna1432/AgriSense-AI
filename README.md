# 🌾 AgriSense AI

AgriSense AI is a production-level, modular IoT + AI smart farming assistant ecosystem. It is designed to modernize agricultural operations by deeply integrating edge hardware, secure cloud connectivity, and machine learning (XGBoost) for real-time yield prediction and automated fail-safe irrigation.

## 🚀 Architecture Overview

The system is built on 5 robust layers:

1. **Hardware / Edge Device (`C++`)**: An Arduino Uno utilizing a DHT22, LM393 LDR, Capacitive Soil Sensor, and a 16x2 I2C LCD. Evaluates offline fail-safe logic (auto-actuating water pumps during sensor dropout/drought).
2. **Connectivity Gateway (`Python`)**: A lightweight USB-to-HTTP smart bridge (`pyserial`) operating locally to capture serial JSON streams and push telemetry directly to the cloud backend.
3. **ML Pipeline (`Python/XGBoost`)**: Feature engineering pipelines evaluating Kaggle crop yield logic (`temp_avg`, `humidity_trend`, `soil_decay_rate`) processing massive historical datasets to forecast per-hectare crop yields using Gradient Boosting.
4. **Cloud Backend (`FastAPI / SQLite`)**: A rapidly scalable, async-capable HTTP endpoint server powering the "Hybrid Decision Engine" which merges algorithmic predictions and real-time disease risk to trigger immediate operational rules.
5. **Dashboard (`HTML/CSS/JS`)**: A premium, "glassmorphism" styled dark-mode Reactivity layer actively streaming live system states, Edge Device telemetry, and XGBoost Risk metrics.

---

## 🔌 Hardware Wiring Guide

| Sensor / Module | Pin Component | Arduino Pin |
| :--- | :--- | :--- |
| **DHT22** (Temp/Humidity) | Data / Signal | Digital `2` (Requires 10k resistor if 4-pin) |
| **LM393** (Light/LDR) | AO (Analog Out) | Analog `A0` |
| **Soil Moisture** | AO (Analog Out) | Analog `A1` |
| **I2C LCD (16x2)** | SDA | Analog `A4` |
| **I2C LCD (16x2)** | SCL | Analog `A5` |
| **Water Pump Relay** | Signal | Digital `8` (Software disabled by default for dev) |

---

## ⚙️ Quick Start

**1. Flash the Edge Hardware**
Open `edge/arduino_firmware/arduino_firmware.ino` in the Arduino IDE. Install the `LiquidCrystal_I2C` and `DHT sensor library` via the Library Manager. Upload to your board.

**2. Setup Python Environment**
```bash
python -m venv venv
# Activate the environment (Windows)
.\venv\Scripts\Activate
# Install dependencies
pip install -r requirements.txt
```

**3. Train the ML Model**
```bash
cd ml_pipeline
python generate_dummy_data.py
python train_model.py
```

**4. Start the Cloud API**
```bash
cd cloud/backend
python main.py
```

**5. Start the Connectivity Pipeline (New Terminal)**
```bash
cd edge/gateway
python serial_bridge.py
```

**6. View the Dashboard**
Open `frontend/index.html` in any modern web browser to view the real-time data flow!

---
*Developed as an advanced agentic agriculture solution.*
