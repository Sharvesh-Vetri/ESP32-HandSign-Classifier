import serial
import numpy as np
import pickle
import time
from collections import deque

# -------------------------------------------------------
# Load trained model
# -------------------------------------------------------
with open("Model/gesture_model.pkl", "rb") as f:
    model = pickle.load(f)

print("Model loaded. Waiting for ESP32 data...")

# -------------------------------------------------------
# Configure Serial Port
# -------------------------------------------------------
SERIAL_PORT = "COM7"        # <-- CHANGE THIS
BAUD_RATE = 115200

ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
time.sleep(2)

print("Connected to ESP32.\n")

# -------------------------------------------------------
# Unknown Class Threshold
# -------------------------------------------------------
THRESHOLD = 0.5     # You can increase to 0.7 for stricter detection

# -------------------------------------------------------
# Smoothing window (for stable predictions)
# -------------------------------------------------------
SMOOTHING_WINDOW = 5
recent_preds = deque(maxlen=SMOOTHING_WINDOW)

def get_smoothed_prediction():
    """Returns majority vote from recent predictions."""
    if len(recent_preds) < SMOOTHING_WINDOW:
        return "unknown"
    counts = {}
    for p in recent_preds:
        counts[p] = counts.get(p, 0) + 1
    # return prediction with highest count
    return max(counts, key=counts.get)

# -------------------------------------------------------
# Real-time prediction loop
# -------------------------------------------------------
while True:
    try:
        line = ser.readline().decode("utf-8").strip()
        if not line:
            continue

        parts = line.split(",")

        # Expect exactly 9 raw values
        if len(parts) != 9:
            print("Invalid input:", line)
            continue

        # Convert to float array
        values = np.array([float(x) for x in parts]).reshape(1, -1)

        # Predict with probability
        probs = model.predict_proba(values)[0]
        max_prob = np.max(probs)
        pred_class = model.classes_[np.argmax(probs)]

        # Threshold check
        if max_prob < THRESHOLD:
            pred = "unknown"
        else:
            pred = pred_class

        # Add to smoothing queue
        recent_preds.append(pred)

        # Get stable prediction
        stable_pred = get_smoothed_prediction()

        print(f"Gesture: {stable_pred}   (raw={pred}, conf={max_prob:.2f})")

    except KeyboardInterrupt:
        print("\nStopped by user.")
        break

    except Exception as e:
        print("Error:", e)

