import time

import sys
import os
import matplotlib.pyplot as plt

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../project_root')))

from project_root.constants.offset_type import OffsetType

from serial import Serial

from project_root.config import BAUD_RATE, SERIAL_PORT
from project_root.core.offset_manager import OffsetManager


sr = Serial(SERIAL_PORT, BAUD_RATE)
start_time = time.time()
end_time = 30 + 10

raw_flow_rates = []
raw_values = []
corrected_values = []
hp_corrected_values = []

raw_volume = 0.0
corrected_volume = 0.0
hp_corrected_volume = 0.0
sampled = False

ema_offset_manager = OffsetManager(offset_type=OffsetType.EMA)
kalman_offset_manager = OffsetManager(offset_type=OffsetType.KALMAN)

def plot_graph():
    plt.figure(figsize=(12, 6))
    plt.plot(raw_values, label='Raw Value', alpha=0.5)
    plt.plot(corrected_values, label='Corrected Value (Frequent Value Offset)', alpha=0.7)
    plt.plot(hp_corrected_values, label='HP Corrected Value (EMA)', alpha=0.7)
    plt.title('Spirometer Volume Data with Offset Corrections')
    plt.xlabel('Sample Index')
    plt.ylabel('Volume (Liters)')
    plt.axhline(0, color='black', linewidth=0.5, linestyle='--')
    plt.legend()
    plt.grid()
    plt.show()

def save_formatted(list, file):
    file.write("[")
    file.write(", ".join(f'"{str(value)}\\r\\n"' for value in list))
    file.write("]")

def build_dataset():
    global raw_volume, corrected_volume, hp_corrected_volume, sampled
    while time.time() - start_time < end_time:
        raw_line = sr.readline().decode('utf-8').strip()
        raw_flow_rates.append(raw_line)

        corrected_value = kalman_offset_manager.modify(raw_line)
        hp_corrected_value = ema_offset_manager.modify(line_value=raw_line)

        # Print message after 10 seconds
        if time.time() - start_time > 10 and not ema_offset_manager.get_sampling_status():
            ema_offset_manager.stop_sampling()
            sampled = True

        raw_volume += float(raw_line) * 0.01
        corrected_volume += corrected_value * 0.01
        hp_corrected_volume += hp_corrected_value * 0.01
        # store numeric value
        if time.time() - start_time > 10:
            raw_values.append(raw_volume)
            corrected_values.append(corrected_volume)
            hp_corrected_values.append(hp_corrected_volume)

    plot_graph()

    with open("n_test_spirometer_data_raw.txt", "w") as f:
        save_formatted(raw_flow_rates, f)

    with open("n_test_spirometer_data.txt", "w") as f:
        save_formatted(corrected_values, f)

    with open("n_test_spirometer_data_with_high_pass.txt", "w") as f:
        save_formatted(hp_corrected_values, f)

build_dataset()