from core.filters.exponential_moving_average import ExponentialMovingAverage
from core.filters.kalman import Kalman
from constants.offset_type import OffsetType


class OffsetManager:
    """Creates an offset corrector using Exponential Moving Average or Kalman filter."""
    def __init__(self, offset_type: OffsetType):
        if offset_type == OffsetType.EMA:
            self.__offset = ExponentialMovingAverage()
        elif offset_type == OffsetType.KALMAN:
            self.__offset = Kalman()

    def modify(self, line_value):
        return self.__offset.update(line_value)

    def get_sampling_status(self):
        return self.__offset.get_sampling_status()

    def stop_sampling(self):
        self.__offset.stop_sampling()

    def start_sampling(self):
        self.__offset.start_sampling()

    def get_offset(self):
        return self.__offset.get_offset()