import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks, medfilt, detrend
import ast

class PeakAnalyzer:
    """
        Analyses peaks in a spirometer signal to compute average peak and average frequency of the signal as well as metrics like FEV1 and FVC.
    """

    def __init__(self, signal: np.ndarray, sampling_frequency: float):
        self.signal = signal
        self.fs = sampling_frequency
        self.t = np.arange(len(signal)) / self.fs

        self.smooth_volume = None
        self.volume = None
        self.peaks_idx = None
        self.decreasing_peak_idx = None
        self.peak_times = None
        self.peak_values = None

        self.valleys_idx = None
        self.valley_times = None
        self.valley_values = None

        self.mean_frequency = None
        self.mean_peak_height = None

    def analyze(self):
        """ Call this function to get mean frequency and mean peak height of the signal. Used for normal breathing analysis."""
        self.volume = self._process_signal(self.signal, self.fs)
        self._smooth(median_kernel=5, ma_window=30)
        self._find_maxima(
            min_distance_s=0.8,
            min_prominence=0.1,
        )
        return self._results()

    def compute_f_scores(self):
        """ Call this function to compute FEV1 and FVC values from the signal. Used for deep breathing analysis."""
        self.analyze()
        if self.peaks_idx is None or len(self.peaks_idx) == 0:
            raise ValueError("No peaks detected. Run find_maxima() first.")

        def find_next_valley_after_peak(peak_idx):
            valleys_after = self.valleys_idx[self.valleys_idx > peak_idx]
            return valleys_after[0] if len(valleys_after) > 0 else None

        def find_next_highest_peak(current_peak_idx):
            peaks_after = self.decreasing_peak_idx[self.decreasing_peak_idx > current_peak_idx]
            if len(peaks_after) == 0:
                return None
            return peaks_after[0]

        peak_idx = int(self.decreasing_peak_idx[0])
        peak_time = self.t[peak_idx]

        valley_idx = None
        valley_idx_fev1 = None

        valley_idx = find_next_valley_after_peak(peak_idx)
        # If no valley found, keep searching with next highest peaks
        if valley_idx is None:
            while valley_idx is not None:
                peak_idx = find_next_highest_peak(peak_idx)
                if peak_idx is not None:
                    valley_idx = find_next_valley_after_peak(peak_idx)

        # FVC
        fvc = self.volume[peak_idx] - self.volume[valley_idx]
        fvc_time = self.t[valley_idx]

        # FEV1
        fev1_time = peak_time + 1.0
        valley_idx_fev1 = np.searchsorted(self.t, fev1_time)
        fev1 = self.volume[peak_idx] - self.volume[valley_idx_fev1]

        return {
            "FEV1": float(fev1),
            "FVC": float(fvc),
            "highest_peak_time": peak_time,
            "next_valley_time_fev1": fev1_time,
            "next_valley_time_fvc": fvc_time
        }

    # Private methods
    def _moving_average(self, x: np.ndarray, w: int) -> np.ndarray:
        if w < 1:
            raise ValueError("Moving average window 'w' must be >= 1.")
        return np.convolve(x, np.ones(w, dtype=float), mode='same') / float(w)

    def _smooth(self, median_kernel: int = 5, ma_window: int = 9):
        if median_kernel % 2 == 0 or median_kernel < 1:
            raise ValueError("median_kernel must be a positive odd integer.")
        if ma_window < 1:
            raise ValueError("ma_window must be >= 1.")

        med = medfilt(self.volume, kernel_size=median_kernel)
        self.smooth_volume = self._moving_average(med, w=ma_window)

    def _process_signal(self, signal, fs=100):
        dt = 0.01

        # Move signal by mean of all the signals so that it is above zero line
        signal_zero_centered = signal - np.mean(signal)

        # Convert to volume
        volume = np.cumsum(signal_zero_centered * dt)

        # Find the peaks in the volume
        valleys, _ = find_peaks(-volume, distance=int(fs * 0.8), prominence=0.1)
        volume_corrected = volume.copy()

        if len(valleys) > 1:
            # Create anchor point list including start and end signal
            anchor_points = np.concatenate(([0], valleys, [len(volume) - 1]))

            for i in range(len(anchor_points) - 1):
                start_idx = anchor_points[i]
                end_idx = anchor_points[i+1]

                if start_idx >= end_idx:
                    continue

                segment = volume[start_idx:end_idx]

                drift_in_segment = np.linspace(volume[start_idx], volume[end_idx], num=len(segment))
                corrected_segment = segment - drift_in_segment
                volume_corrected[start_idx:end_idx] = corrected_segment

            volume_final = volume_corrected - volume_corrected[0]

        else:
            print("Warning: Not enough valleys found for per-cycle correction. Falling back to linear detrend.")
            volume_final = detrend(volume)
        return volume_final

    def _find_maxima(
        self,
        min_distance_s: float | None = None,
        min_prominence: float | None = None,
        min_height: float | None = None,
        exclude_first_last: bool = True,
    ):
        if self.smooth_volume is None:
            raise ValueError("Call smooth() before find_maxima().")

        kwargs = {}
        if min_distance_s is not None:
            if min_distance_s < 0:
                raise ValueError("min_distance_s must be >= 0.")
            kwargs["distance"] = max(1, int(np.round(min_distance_s * self.fs)))
        if min_prominence is not None:
            kwargs["prominence"] = min_prominence
        if min_height is not None:
            kwargs["height"] = min_height

        peaks_idx, _ = find_peaks(self.smooth_volume, **kwargs)
        self.peaks_idx = peaks_idx
        self.peak_times = self.t[self.peaks_idx]
        self.peak_values = self.smooth_volume[self.peaks_idx]
        # Sort peak index by descending peak_values
        peak_values_sorted_idx = np.argsort(self.peak_values)[::-1]
        self.decreasing_peak_idx = self.peaks_idx[peak_values_sorted_idx]

        valleys_idx, _ = find_peaks(-self.smooth_volume, **kwargs)
        self.valleys_idx = valleys_idx
        self.valley_times = self.t[self.valleys_idx]
        self.valley_values = self.smooth_volume[self.valleys_idx]

        if exclude_first_last and self.peak_values.size >= 3:
            interior_heights = self.peak_values[1:-1]
        else:
            interior_heights = self.peak_values

        self.mean_peak_height = (
            float(interior_heights.mean()) if interior_heights.size > 0 else None
        )

        periods = np.diff(self.peak_times)  # length = n_peaks - 1

        if exclude_first_last:
            if periods.size >= 3:
                interior_periods = periods[1:-1]
            else:
                interior_periods = np.array([])
        else:
            interior_periods = periods

        if interior_periods.size > 0:
            mean_period = interior_periods.mean()
            self.mean_frequency = 1.0 / mean_period if mean_period > 0 else None
        else:
            self.mean_frequency = None


    def _results(self) -> dict:
        return {
            "mean_frequency": self.mean_frequency,
            "mean_peak_height": self.mean_peak_height,
            "n_peaks": int(self.peaks_idx.size) if self.peaks_idx is not None else 0,
        }