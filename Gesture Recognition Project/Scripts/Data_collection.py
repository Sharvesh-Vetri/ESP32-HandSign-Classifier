import serial
import time
import threading

PORT = "COM7"
BAUD = 115200

ser = serial.Serial(PORT, BAUD)
time.sleep(2)

filename = "dataset.csv"

# CSV header
with open(filename, "w") as f:
    f.write("timestamp,accX,accY,accZ,gyroX,gyroY,gyroZ,flex1,flex2,flex3,label\n")

current_label = input("Enter initial label: ")

def change_label():
    global current_label
    while True:
        new_label = input("Change label (or press Enter to keep current): ")
        if new_label.strip():
            current_label = new_label.strip()
            print(f"Label changed to: {current_label}")

threading.Thread(target=change_label, daemon=True).start()

print(f"Recording... Current label: {current_label}. Press Ctrl+C to stop.")

try:
    while True:
        raw = ser.readline().decode(errors="ignore").strip()
        if ',' not in raw:
            continue

        parts = raw.split(",")
        if len(parts) < 9:
            continue  # 9 values needed: ax ay az gx gy gz flex1 flex2 flex3

        timestamp = time.time()
        row = f"{timestamp},{','.join(parts)},{current_label}\n"

        with open(filename, "a") as f:
            f.write(row)

        print("Saved:", row.strip())

except KeyboardInterrupt:
    print("Stopped. File saved:", filename)