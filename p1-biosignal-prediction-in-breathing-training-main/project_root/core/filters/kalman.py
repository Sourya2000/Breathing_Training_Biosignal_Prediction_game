import numpy as np

from config import VERBOSE
from core.filters.abstract_offset import AbstractOffset

INITIAL_OFFSET = 0.0
INITIAL_SIGNAL = 0.0
OFFSET_TUNE = 0.00002
SIGNAL_TUNE = 1e-2
NOISE_TUNE = 1e-6

class Kalman(AbstractOffset):
    """
        Implements a Kalman filter for offset correction.
        Implementation of and annotations based on: https://www.intechopen.com/chapters/63164
        State 1 = offset (bias)
        State 2 = signal
    """
    def __init__(
        self,
        offset_variance=OFFSET_TUNE,
        signal_variance=SIGNAL_TUNE,
        noise_variance=NOISE_TUNE
    ):

        # State vectors [offset, signal]
        self.__x = np.array([INITIAL_OFFSET, INITIAL_SIGNAL])

        # State covariance matrix
        self.__P = np.diag([100.0, 1.0])

        # State transition matrix
        self.__F = np.eye(2)

        # Measurement matrix
        self.__H = np.array([[1.0, 1.0]])

        # Tuning parameters
        self.__Q = np.diag([offset_variance, signal_variance])
        self.__R = np.array([[noise_variance]])

    def update(self, z):
        z = float(z)

        # Prediction:
        x_k = self.__F @ self.__x
        P_k = self.__F @ self.__P @ self.__F.T + self.__Q

        # Update:
        # Measurement residual
        y_k = z - (self.__H @ x_k)
        # Kalman Gain
        K = P_k @ self.__H.T @ np.linalg.inv(self.__R + self.__H @ P_k @ self.__H.T)

        # Updated state estimate
        self.__x = x_k + (K @ y_k).flatten()
        # Updated error covariance
        self.__P = (np.eye(2) - K @ self.__H) @ P_k

        if VERBOSE:
            # Extract states
            estimated_offset = self.__x[0]
            estimated_signal = self.__x[1]

            # Remove offset
            corrected_signal = z - estimated_offset

            print(f"Estimated Offset: {estimated_offset:.4f}, Corrected Signal: {corrected_signal:.4f}, Estimated Signal: {estimated_signal:.4f}")

        return self.__x[1]

    def get_offset(self):
        return self.__x[0]

    def get_sampling_status(self):
        return True

    def stop_sampling(self):
        print(f"Kalman Offset: {self.__x[0]}") if VERBOSE else None
        pass

    def start_sampling(self):
        pass