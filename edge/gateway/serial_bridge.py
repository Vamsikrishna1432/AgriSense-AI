import serial
import serial.tools.list_ports
import time
import json
import requests
from datetime import datetime

# Configuration
BAUD_RATE = 9600
API_ENDPOINT = "http://localhost:8000/api/sensor_data"

def setup_serial():
    ports = serial.tools.list_ports.comports()
    arduino_port = None
    
    for port in ports:
        # Match common Arduino identifiers
        if "Arduino" in port.description or "CH340" in port.description or "Serial Device" in port.description:
            arduino_port = port.device
            break
            
    if not arduino_port and ports:
        arduino_port = ports[0].device # Fallback to first available COM port
        
    if not arduino_port:
        print("[ERROR] No COM ports detected. Please plug in the Arduino!")
        return None

    try:
        ser = serial.Serial(arduino_port, BAUD_RATE, timeout=2)
        print(f"[SUCCESS] Auto-connected to Arduino on {arduino_port} at {BAUD_RATE} baud.")
        return ser
    except serial.SerialException as e:
        print(f"[ERROR] Could not open port {arduino_port}: {e}")
        return None

def forward_data(payload):
    try:
        # Add timestamp if not provided by device
        if "timestamp" not in payload:
            payload["timestamp"] = datetime.utcnow().isoformat()
            
        print(f"[*] Sending data to cloud: {payload}")
        response = requests.post(API_ENDPOINT, json=payload, timeout=5)
        
        if response.status_code == 200 or response.status_code == 201:
            print("[✓] Cloud accepted data.")
        else:
            print(f"[!] Cloud responded with {response.status_code}: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Cloud connection failed: {e}")

def main():
    print("=== AgriSense AI Edge Gateway ===")
    ser = setup_serial()
    
    if not ser:
        print("Waiting for serial device... Exiting.")
        return

    # Flush initial data that might be garbage
    ser.flushInput()
    time.sleep(2) 

    while True:
        try:
            line = ser.readline().decode('utf-8').strip()
            if line:
                try:
                    payload = json.loads(line)
                    forward_data(payload)
                except json.JSONDecodeError:
                    print(f"[IGNORED] Non-JSON data from device: {line}")
        except KeyboardInterrupt:
            print("\nShutting down Gateway...")
            break
        except Exception as e:
            print(f"[ERROR] Gateway Exception: {e}")
            time.sleep(1)

if __name__ == "__main__":
    main()
