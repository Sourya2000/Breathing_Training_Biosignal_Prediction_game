import ast
import os
import sys

from matplotlib import pyplot as plt
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../project_root')))
from project_root.core.peak_analyzer import PeakAnalyzer

def plot_peak_analysis(
    t: np.ndarray,
    volume: np.ndarray,
    smooth_volume: np.ndarray,
    peak_times: np.ndarray,
    peak_values: np.ndarray,
    valley_times: np.ndarray,
    valley_values: np.ndarray,
    fev1_fvc: dict | None = None,
):
    plt.figure(figsize=(12, 4))
    plt.plot(t, volume, label='Corrected Volume', alpha=0.4)
    plt.plot(t, smooth_volume, label='Smoothed', linewidth=2)
    plt.plot(peak_times, peak_values, 'o', label='Maxima')
    plt.plot(valley_times, valley_values, 'x', label='Minima')

    if fev1_fvc is not None:
        peak_idx = np.searchsorted(t, fev1_fvc["highest_peak_time"])
        plt.scatter(t[peak_idx], volume[peak_idx], color='g')
        plt.text(t[peak_idx], volume[peak_idx], "Peak", color='g', va='bottom', fontsize=14)

        valley_idx_fvc = np.searchsorted(t, fev1_fvc["next_valley_time_fvc"])
        plt.scatter(t[valley_idx_fvc], volume[valley_idx_fvc], color='b')
        plt.text(t[valley_idx_fvc], volume[valley_idx_fvc], f"FVC\n{fev1_fvc['FVC']:.2f}", color='b', va='top', fontsize=14)

        valley_idx_fev1 = np.searchsorted(t, fev1_fvc["next_valley_time_fev1"])
        plt.scatter(t[valley_idx_fev1], volume[valley_idx_fev1], color='r')
        plt.text(t[valley_idx_fev1], volume[valley_idx_fev1], f"FEV1\n{fev1_fvc['FEV1']:.2f}", color='r', va='top', fontsize=14)

    plt.title("Peak Analysis (Volume)", fontsize=18)
    plt.xlabel("Time (s)", fontsize=18)
    plt.ylabel("Volume (L)", fontsize=18)
    plt.legend(fontsize=18)
    plt.xticks(fontsize=16)
    plt.yticks(fontsize=16)
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def test_peak_analyzer():
    path = "./project_root/data/sessions/test_spirometer_data_raw_25-08-29.txt"
    try:
        with open(path, "r") as f:
            text = f.read().strip()
        data_list = ast.literal_eval(text)
        signal = np.array([float(x.strip()) for x in data_list], dtype=float)
        signal = signal[1600:3910]
    except Exception as e:
        raise ValueError(f"Could not parse file '{path}': {e}")

    fs = 100
    analyzer = PeakAnalyzer(signal, fs)
    print(analyzer.analyze())
    plot_peak_analysis(
        analyzer.t,
        analyzer.volume,
        analyzer.smooth_volume,
        analyzer.peak_times,
        analyzer.peak_values,
        analyzer.valley_times,
        analyzer.valley_values,
    )

def test_f_score():
    path = "./project_root/data/sessions/fi_test_spirometer_data_with_high_pass.txt"
    try:
        with open(path, "r") as f:
            text = f.read().strip()
        data_list = ast.literal_eval(text)
        signal = np.array([float(x.strip()) for x in data_list], dtype=float)
        signal = signal[:2000]
    except Exception as e:
        raise ValueError(f"Could not parse file '{path}': {e}")

    fs = 100
    analyzer = PeakAnalyzer(signal, fs)
    fev1_fvc = analyzer.compute_f_scores()
    print(fev1_fvc)
    plot_peak_analysis(
        analyzer.t,
        analyzer.volume,
        analyzer.smooth_volume,
        analyzer.peak_times,
        analyzer.peak_values,
        analyzer.valley_times,
        analyzer.valley_values,
        fev1_fvc,
    )

test_peak_analyzer()
test_f_score()