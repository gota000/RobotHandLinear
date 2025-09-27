import time
from adafruit_pca9685 import PCA9685
from board import SCL, SDA
import busio
import tkinter as tk

# Setup I2C and PCA9685
i2c = busio.I2C(SCL, SDA)
pca = PCA9685(i2c)
pca.frequency = 60  # 60Hz for servos/motors

# Define channels for H-bridge inputs
ACTUATORS = [
    (0, 1),  # Actuator 1: IN1, IN2
    (2, 3),  # Actuator 2: IN3, IN4
    # Add more actuators as needed
]

def set_actuator(actuator_idx, value):
    """Set actuator direction and speed based on value (-100 to 100)."""
    in_a, in_b = ACTUATORS[actuator_idx]
    if value > 0:
        # Extend
        pca.channels[in_a].duty_cycle = int(0xFFFF * abs(value) / 100)
        pca.channels[in_b].duty_cycle = 0x0000
    elif value < 0:
        # Compress
        pca.channels[in_a].duty_cycle = 0x0000
        pca.channels[in_b].duty_cycle = int(0xFFFF * abs(value) / 100)
    else:
        # Stop
        pca.channels[in_a].duty_cycle = 0x0000
        pca.channels[in_b].duty_cycle = 0x0000

def extend_pressed(idx):
    set_actuator(idx, -100)

def compress_pressed(idx):
    set_actuator(idx, 100)

def stop_pressed(idx):
    set_actuator(idx, 0)

def on_closing():
    # Stop all actuators before closing
    for idx in range(len(ACTUATORS)):
        set_actuator(idx, 0)
    pca.deinit()
    root.destroy()

# --- GUI Setup ---
root = (tk.Tk())
root.title("Linear Actuator Control")

for idx in range(len(ACTUATORS)):
    frame = tk.Frame(root)
    frame.pack(padx=10, pady=10)
    label = tk.Label(frame, text=f"Actuator {idx+1}")
    label.pack()
    btn_extend = tk.Button(frame, text="Extend", width=10,
                          command=lambda i=idx: extend_pressed(i))
    btn_extend.pack(side=tk.LEFT, padx=5)
    btn_compress = tk.Button(frame, text="Compress", width=10,
                            command=lambda i=idx: compress_pressed(i))
    btn_compress.pack(side=tk.LEFT, padx=5)
    btn_stop = tk.Button(frame, text="Stop", width=10,
                        command=lambda i=idx: stop_pressed(i))
    btn_stop.pack(side=tk.LEFT, padx=5)

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()