import time
from config import VERBOSE

STABILIZING_ALPHA = 0.9
LOW_VARIANCE_ALPHA = 0.9999
SAMPLE_COUNT = 100

class Offset:
    __ema_offset = 0.0
    __sample_count = 0
    __printed = False
    __stop_sampling = False

    # Kalman filter
    __offset = None
    __p = 1.0 # Current Estimate Variance
    __q = 0.01 # Process Noise Variance
    __r = 0.1 # Measurement Variance

    def frequent_value_offset(self, line_value, frequent_value = 0.26):
        offset_adjusted_value = float(line_value) - frequent_value
        rounded_value = round(offset_adjusted_value, 2)
        if -0.05 < rounded_value < 0.05:
            return 0.0
        else:
            return offset_adjusted_value

    # Implementation of: https://tttapa.github.io/Pages/Mathematics/Systems-and-Control-Theory/Digital-filters/Exponential%20Moving%20Average/Exponential-Moving-Average.html
    def exponential_moving_average(self, line_value):
        # Switch alpha value after stable offset
        if self.__stop_sampling:
            print(f"Sample count: {self.__sample_count}") if not self.__printed and VERBOSE else None
            print(f"EMA Offset: {self.__ema_offset}") if not self.__printed and VERBOSE else None
            self.__printed = True
            alpha = LOW_VARIANCE_ALPHA
        else:
            alpha = STABILIZING_ALPHA
            self.__sample_count += 1
        line_value = float(line_value)
        if self.__ema_offset is None:
            self.__ema_offset = line_value
        else:
            self.__ema_offset = alpha * self.__ema_offset + (1 - alpha) * line_value
        return float(line_value - self.__ema_offset)

    def get_sampling_status(self):
        return self.__stop_sampling, self.__ema_offset

    def stop_sampling(self):
        self.__stop_sampling = True

    def start_sampling(self):
        print("Starting offset sampling")
        self.__ema_offset = 0.0
        self.__sample_count = 0
        self.__printed = False
        self.__stop_sampling = False

    # Implementation of: https://www.kalmanfilter.net/kalman1d.html
    def kalman_offset(self, line_value, start_time=None, duration=10):
        line_value = float(line_value)
        if self.__offset is None:
            self.__offset = line_value

        current_time = time.time()
        # print("Initial Offset:", self.__offset)
        if current_time - start_time > duration:
            print(f"Sample count: {self.__sample_count}") if not self.__printed and VERBOSE else None
            print(f"EMA Offset: {self.__offset}") if not self.__printed and VERBOSE else None
            self.__printed = True
            self.__q = 0.0
            self.__r = 1e6
        else:
            self.__q = 1e-4
            self.__r = 0.2
            self.__sample_count += 1

        # Step: Predict
        self.__p += self.__q

        # Step: Update
        # Kalman Gain
        K = self.__p / (self.__p + self.__r)
        # State Update: Estimating the current state
        self.__offset = self.__offset + K * (line_value - self.__offset)
        # Covariance Update: Update the current estimate variance
        self.__p = (1.0 - K) * self.__p

        return line_value - self.__offset
