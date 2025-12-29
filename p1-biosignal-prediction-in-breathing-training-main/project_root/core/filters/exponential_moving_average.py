from config import VERBOSE
from core.filters.abstract_offset import AbstractOffset

STABILIZING_ALPHA = 0.1
LOW_VARIANCE_ALPHA = 0.0001

class ExponentialMovingAverage(AbstractOffset):
    """
        Implements an Exponential Moving Average (EMA) filter for offset correction.
        Implementation of: https://tttapa.github.io/Pages/Mathematics/Systems-and-Control-Theory/Digital-filters/Exponential%20Moving%20Average/Exponential-Moving-Average.html
    """
    __ema_offset = 0.0
    __sample_count = 0
    __printed = False
    __stop_sampling = False

    def update(self, line_value):
        # Switch alpha value after stable offset
        if self.__stop_sampling:
            self.__printed = True
            alpha = LOW_VARIANCE_ALPHA
        else:
            alpha = STABILIZING_ALPHA
            self.__sample_count += 1
        line_value = float(line_value)
        if self.__ema_offset is None:
            self.__ema_offset = line_value
        else:
            self.__ema_offset = alpha * line_value + (1 - alpha) * self.__ema_offset
        return float(line_value - self.__ema_offset)

    def get_sampling_status(self):
        return self.__stop_sampling

    def stop_sampling(self):
        print(f"Sample count: {self.__sample_count}") if not self.__printed and VERBOSE else None
        print(f"EMA Offset: {self.__ema_offset}") if not self.__printed and VERBOSE else None
        self.__stop_sampling = True

    def start_sampling(self):
        print("Starting offset sampling")
        self.__ema_offset = 0.0
        self.__sample_count = 0
        self.__printed = False
        self.__stop_sampling = False

    def get_offset(self):
        return self.__ema_offset