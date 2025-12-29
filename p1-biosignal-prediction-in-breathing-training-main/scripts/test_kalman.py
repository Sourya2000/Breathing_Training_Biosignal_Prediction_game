import ast
import os
import sys
import numpy as np
import matplotlib.pyplot as plt

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../project_root')))
from project_root.constants.offset_type import OffsetType
from project_root.core.offset_manager import OffsetManager


offset_manager = OffsetManager(OffsetType.KALMAN)
ema_offset_manager = OffsetManager(OffsetType.EMA)
SAMPLE_SIZE = 420

def plot_kalman_flow_rate(kalman_offset_list, raw_signals, signal_list):
    plt.figure(figsize=(12, 5))
    plt.plot(kalman_offset_list, label="Kalman Estimated Offset", color='blue', alpha=0.7)
    plt.plot(raw_signals, label="Raw Flow Rate", color='red', alpha=0.7)
    plt.plot(signal_list, label="Kalman Corrected Flow Rate", color='green', alpha=0.7)
    plt.axvline(x=422, color='orange', linestyle='--', label='EMA Sampling Stopped')
    plt.axhline(y=0, color='red', linestyle='--', alpha=0.5)
    plt.legend(fontsize=18)
    plt.xlabel("Sample Number", fontsize=18)
    plt.ylabel("Flow Rate", fontsize=18)
    plt.title("Kalman Corrected Flow Rate", fontsize=18)
    plt.grid(True)
    plt.tight_layout()
    plt.xticks(fontsize=16)
    plt.yticks(fontsize=16)
    plt.show()

def plot_raw_flow_rate(raw_signals):
    plt.figure(figsize=(12, 5))
    plt.plot(raw_signals, label="Raw Flow Rate", color='green', alpha=0.7)
    plt.axhline(y=0, color='red', linestyle='--', alpha=0.7, label="Zero Baseline")
    plt.axhline(y=0.25, color='blue', linestyle='--', alpha=0.7, label="Offset Displacement")
    plt.legend(fontsize=18)
    plt.xlabel("Sample Number", fontsize=18)
    plt.ylabel("Flow Rate", fontsize=18)
    plt.title("Spirometer Flow Rate without Correction", fontsize=18)
    plt.grid(True)
    plt.tight_layout()
    plt.xticks(fontsize=16)
    plt.yticks(fontsize=16)
    plt.show()

def plot_ema_flow_rate(ema_offset_list, raw_signals, signal_list):
    plt.figure(figsize=(12, 5))
    plt.plot(ema_offset_list, label="EMA Estimated Offset", color='blue', alpha=0.7)
    plt.plot(raw_signals, label="Raw Flow Rate", color='red', alpha=0.7)
    plt.plot(signal_list, label="EMA Corrected Flow Rate", color='green', alpha=0.7)
    plt.axvline(x=1230, color='orange', linestyle='--', label='EMA Sampling Stopped')
    plt.axhline(y=0, color='red', linestyle='--', alpha=0.5)
    plt.legend(fontsize=18)
    plt.xlabel("Sample Number", fontsize=18)
    plt.ylabel("Flow Rate", fontsize=18)
    plt.title("EMA Corrected Flow Rate", fontsize=18)
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def plot_volumes(raw_volumes, kalman_volumes, ema_volumes):
    plt.figure(figsize=(12, 5))
    plt.plot(raw_volumes, label="Raw Volume",  color='red', alpha=0.7, linewidth=2)
    plt.plot(kalman_volumes, label="Kalman Corrected Volume", color='green', alpha=0.7, linewidth=2)
    plt.plot(ema_volumes, label="EMA Corrected Volume", color='blue', alpha=0.7, linewidth=2)
    plt.axvline(x=1230, color='maroon', linestyle='--', label='EMA Sampling Stopped')
    plt.xlabel("Sample Number", fontsize=18)
    plt.ylabel("Volume (Liters)", fontsize=18)
    plt.title("Volume Correction Comparison", fontsize=18)
    plt.legend(fontsize=18)
    plt.tight_layout()
    plt.xticks(fontsize=16)
    plt.yticks(fontsize=16)
    plt.show()

def test_kalman():
    # Offset and signal lists
    kalman_offset_list = []
    ema_offset_list = []
    signal_list = []
    ema_corrected_signals = []

    # Volume lists
    raw_volumes = []
    kalman_volumes = []
    ema_volumes = []

    # Initialize
    raw_volume = 0.0
    kalman_volume = 0.0
    ema_corrected_volume = 0.0

    # path = "./project_root/data/sessions/fi_test_spirometer_data_with_high_pass.txt"
    path = "./project_root/data/sessions/test_spirometer_data_raw_25-08-29.txt"

    try:
        with open(path, "r") as f:
            text = f.read().strip()
        data_list = ast.literal_eval(text)
        signals = np.array([float(x.strip()) for x in data_list], dtype=float)
        # signals = signals[800:2000]
        # signals = signals[:4000]
        signals = signals[:3000]
    except Exception as e:
        raise ValueError(f"Could not parse file '{path}': {e}")

    for idx, z in enumerate(signals):
        # EMA Signal Conversion
        ema_corrected_signal = ema_offset_manager.modify(line_value=z)
        ema_offset_est = ema_offset_manager.get_offset()
        # Reduce sampling after 10 seconds
        if idx > SAMPLE_SIZE:
            ema_offset_manager.stop_sampling()

        # Raw volume
        ema_corrected_signals.append(ema_corrected_signal)
        ema_offset_list.append(ema_offset_est)
        raw_volume += float(z) * 0.01
        raw_volumes.append(raw_volume)

        # EMA volume
        ema_corrected_volume += ema_corrected_signal * 0.01
        ema_volumes.append(ema_corrected_volume)

        # Kalman Flow Rate
        corrected = offset_manager.modify(z)
        offset_est = offset_manager.get_offset()
        kalman_offset_list.append(offset_est)
        signal_list.append(corrected)

        # Kalman Volume
        kalman_volume += corrected * 0.01
        kalman_volumes.append(kalman_volume)


    plot_kalman_flow_rate(kalman_offset_list, signals, signal_list)
    plot_ema_flow_rate(ema_offset_list, signals, ema_corrected_signals)
    plot_volumes(raw_volumes, kalman_volumes, ema_volumes)
    plot_raw_flow_rate(signals)

test_kalman()