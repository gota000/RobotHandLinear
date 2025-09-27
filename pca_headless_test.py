"""
Headless PCA9685 diagnostic for Raspberry Pi
Run this on the Raspberry Pi (SSH or local shell). It will scan I2C, initialize the PCA9685,
then pulse channels 0-3 sequentially so you can observe motor driver/actuator behavior.

Usage:
  python3 pca_headless_test.py

Notes:
- Ensure I2C is enabled (raspi-config) and that you installed dependencies:
    sudo apt update; sudo apt install -y python3-pip i2c-tools
    sudo pip3 install adafruit-circuitpython-pca9685 adafruit-blinka
- This script only toggles PWM outputs; it does NOT supply motor power. Make sure your motor
  driver has a separate motor power supply and that grounds are common.
"""

import time
import sys

try:
    import busio
    from board import SCL, SDA
    from adafruit_pca9685 import PCA9685
except Exception as e:
    print("Missing hardware-specific libraries:", e)
    print("Install with: sudo pip3 install adafruit-circuitpython-pca9685 adafruit-blinka")
    sys.exit(1)


def i2c_scan(i2c):
    try:
        addrs = i2c.scan()
        print("I2C addresses found:", [hex(a) for a in addrs])
        return addrs
    except Exception as e:
        print("I2C scan failed:", e)
        return []


def pulse_channel(pca, ch, duty_pct=40, duration=0.5):
    duty = int(0xFFFF * max(0, min(100, duty_pct)) / 100.0)
    print(f"Pulsing channel {ch} -> 0x{duty:04X} for {duration}s")
    pca.channels[ch].duty_cycle = duty
    time.sleep(duration)
    pca.channels[ch].duty_cycle = 0x0000


if __name__ == '__main__':
    i2c = busio.I2C(SCL, SDA)
    time.sleep(0.1)
    i2c_scan(i2c)

    try:
        pca = PCA9685(i2c)
        pca.frequency = 60
        print("PCA9685 initialized at frequency", pca.frequency)
    except Exception as e:
        print("Failed to initialize PCA9685:", e)
        sys.exit(1)

    try:
        # Pulse channels 0..3
        for ch in range(4):
            pulse_channel(pca, ch, duty_pct=50, duration=0.6)
            time.sleep(0.12)
    except KeyboardInterrupt:
        print("Interrupted by user")
    finally:
        try:
            pca.deinit()
        except Exception:
            pass
        print("Done")
