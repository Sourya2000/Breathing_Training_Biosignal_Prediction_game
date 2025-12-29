from core.peak_analyzer import PeakAnalyzer


class PeakAnalysis:
    """Manages the signals and handles execution of peak analysis in calibration game."""
    __signal: list[float] = []

    def add_signal(self,value):
        PeakAnalysis.__signal.append(value)

    def reset_signal(self):
        PeakAnalysis.__signal = []

    def get_signal(self):
        return PeakAnalysis.__signal

    def get_peak(self):
        analyzer = PeakAnalyzer(self.__signal, sampling_frequency=100)
        result = analyzer.analyze()
        return result

    def get_f_scores(self):
        analyzer = PeakAnalyzer(self.__signal, sampling_frequency=100)
        result = analyzer.compute_f_scores()

        return {
            "FEV1": result["FEV1"],
            "FVC": result["FVC"]
        }