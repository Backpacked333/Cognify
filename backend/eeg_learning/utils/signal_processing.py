import logging
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import mne
import numpy as np
import pywt
from scipy import signal, stats
from scipy.fft import fft, fftfreq
from sklearn.preprocessing import RobustScaler

logger = logging.getLogger(__name__)


@dataclass
class SignalProcessingConfig:
    """Configuration for signal processing"""

    sampling_rate: float = 250.0
    notch_freq: float = 50.0  # Power line frequency
    filter_order: int = 4
    wavelet_name: str = "db4"
    decomposition_level: int = 5
    artifact_threshold: float = 3.0  # Z-score threshold
    baseline_correction: bool = True
    ica_components: int = 10


class SignalProcessor:
    """Advanced EEG signal processing with artifact removal and feature extraction"""

    def __init__(self, config: Optional[SignalProcessingConfig] = None):
        self.config = config or SignalProcessingConfig()
        self.scaler = RobustScaler()
        self._initialize_filters()

    def _initialize_filters(self):
        """Initialize all required filters"""
        nyquist = self.config.sampling_rate / 2

        # Notch filter for power line interference
        self.notch_b, self.notch_a = signal.iirnotch(
            self.config.notch_freq, Q=30.0, fs=self.config.sampling_rate
        )

        # High-pass filter for DC offset removal
        self.hp_b, self.hp_a = signal.butter(
            self.config.filter_order, 0.5 / nyquist, btype="high"
        )

        # Low-pass filter for anti-aliasing
        self.lp_b, self.lp_a = signal.butter(
            self.config.filter_order, 100 / nyquist, btype="low"
        )

    def preprocess_signal(
        self, data: np.ndarray, remove_artifacts: bool = True, apply_ica: bool = True
    ) -> np.ndarray:
        """
        Comprehensive signal preprocessing pipeline

        Args:
            data: Raw EEG signal
            remove_artifacts: Whether to perform artifact removal
            apply_ica: Whether to apply ICA for artifact removal

        Returns:
            Preprocessed signal
        """
        try:
            # Apply notch filter
            data = signal.filtfilt(self.notch_b, self.notch_a, data)

            # Apply high-pass filter
            data = signal.filtfilt(self.hp_b, self.hp_a, data)

            # Apply low-pass filter
            data = signal.filtfilt(self.lp_b, self.lp_a, data)

            if remove_artifacts:
                data = self.remove_artifacts(data)

            if apply_ica and len(data) > self.config.ica_components:
                data = self.apply_ica(data)

            return data

        except Exception as e:
            logger.error(f"Signal preprocessing failed: {e}")
            return data

    def remove_artifacts(self, data: np.ndarray) -> np.ndarray:
        """Remove artifacts using statistical methods"""
        try:
            # Z-score based artifact removal
            z_scores = np.abs(stats.zscore(data))
            mask = z_scores < self.config.artifact_threshold

            # Interpolate artifacts
            clean_data = data.copy()
            artifact_indices = ~mask

            if np.any(artifact_indices):
                clean_indices = np.where(~artifact_indices)[0]
                artifact_indices = np.where(artifact_indices)[0]

                clean_data[artifact_indices] = np.interp(
                    artifact_indices, clean_indices, data[clean_indices]
                )

            return clean_data

        except Exception as e:
            logger.error(f"Artifact removal failed: {e}")
            return data

    def apply_ica(self, data: np.ndarray) -> np.ndarray:
        """Apply ICA for artifact removal"""
        try:
            # Create MNE Raw object
            ch_names = ["EEG"]
            ch_types = ["eeg"]
            info = mne.create_info(ch_names, self.config.sampling_rate, ch_types)
            raw = mne.io.RawArray(data.reshape(1, -1), info)

            # Apply ICA
            ica = mne.preprocessing.ICA(
                n_components=self.config.ica_components, random_state=42
            )
            ica.fit(raw)

            # Identify and remove artifact components
            artifact_components = self._identify_artifact_components(ica)
            ica.exclude = artifact_components

            # Apply ICA to remove artifacts
            clean_raw = ica.apply(raw.copy())
            return clean_raw.get_data()[0]

        except Exception as e:
            logger.error(f"ICA application failed: {e}")
            return data

    def _identify_artifact_components(self, ica) -> List[int]:
        """Identify ICA components that represent artifacts"""
        artifact_components = []

        # Get component properties
        properties = ica.get_properties()

        for idx, prop in enumerate(properties):
            # Check for eye blink patterns
            if prop["kurtosis"] > 2.0:
                artifact_components.append(idx)

            # Check for muscle artifacts
            if prop["high_freq"] > 0.4:
                artifact_components.append(idx)

        return list(set(artifact_components))

    def extract_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract comprehensive set of features from the signal"""
        features = {}

        # Time domain features
        features.update(self._extract_time_domain_features(data))

        # Frequency domain features
        features.update(self._extract_frequency_domain_features(data))

        # Wavelet features
        features.update(self._extract_wavelet_features(data))

        # Complexity measures
        features.update(self._extract_complexity_features(data))

        return features

    def _extract_time_domain_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract time domain features"""
        return {
            "mean": float(np.mean(data)),
            "std": float(np.std(data)),
            "skewness": float(stats.skew(data)),
            "kurtosis": float(stats.kurtosis(data)),
            "rms": float(np.sqrt(np.mean(data**2))),
            "zero_crossings": float(np.sum(np.diff(np.signbit(data).astype(int)))),
            "mobility": self._calculate_mobility(data),
            "complexity": self._calculate_complexity(data),
        }

    def _extract_frequency_domain_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract frequency domain features"""
        freqs, psd = signal.welch(
            data, fs=self.config.sampling_rate, nperseg=min(256, len(data))
        )

        median_freq_idx = np.argwhere(np.cumsum(psd) >= 0.5 * np.sum(psd))
        median_freq = (
            float(freqs[median_freq_idx[0][0]]) if len(median_freq_idx) > 0 else 0.0
        )

        return {
            "peak_frequency": float(freqs[np.argmax(psd)]),
            "mean_frequency": float(np.average(freqs, weights=psd)),
            "median_frequency": median_freq,
            "spectral_entropy": float(stats.entropy(psd)),
            "band_power": float(np.sum(psd)),
            "mean_power": float(np.mean(psd)),
        }

    def _extract_wavelet_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract wavelet-based features"""
        coeffs = pywt.wavedec(
            data, self.config.wavelet_name, level=self.config.decomposition_level
        )

        features = {}
        for i, coef in enumerate(coeffs):
            features.update(
                {
                    f"wavelet_energy_{i}": np.sum(coef**2),
                    f"wavelet_entropy_{i}": stats.entropy(np.abs(coef)),
                    f"wavelet_std_{i}": np.std(coef),
                }
            )

        return features

    def _calculate_mobility(self, data: np.ndarray) -> float:
        """Calculate Hjorth mobility parameter"""
        if len(data) < 2:
            return 0.0
        diff = np.diff(data)
        std_data = np.std(data)
        if std_data == 0:
            return 0.0
        return float(np.std(diff) / std_data)

    def _calculate_complexity(self, data: np.ndarray) -> float:
        """Calculate signal complexity using Hjorth complexity"""
        diff1 = np.diff(data)
        diff2 = np.diff(diff1)

        mob_data = self._calculate_mobility(data)
        mob_diff = self._calculate_mobility(diff1)

        return mob_diff / mob_data if mob_data != 0 else 0

    def calculate_band_power(
        self, data: np.ndarray, freq_range: Tuple[float, float]
    ) -> float:
        """Calculate power in a specific frequency band"""
        freqs, psd = signal.welch(
            data, fs=self.config.sampling_rate, nperseg=min(256, len(data))
        )

        freq_mask = (freqs >= freq_range[0]) & (freqs <= freq_range[1])
        band_power = np.trapz(psd[freq_mask], freqs[freq_mask])

        return float(band_power)

    def compute_coherence(self, signal1: np.ndarray, signal2: np.ndarray) -> float:
        """Compute coherence between two signals"""
        if len(signal1) != len(signal2):
            min_len = min(len(signal1), len(signal2))
            signal1 = signal1[:min_len]
            signal2 = signal2[:min_len]

        freqs, coherence = signal.coherence(
            signal1, signal2, fs=self.config.sampling_rate
        )

        mean_coherence = np.mean(coherence)
        return float(mean_coherence)

    def _extract_complexity_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract complexity-based features"""
        features = {}

        features["sample_entropy"] = self._calculate_sample_entropy(data)
        features["hjorth_complexity"] = self._calculate_complexity(data)
        features["fractal_dimension"] = self._calculate_fractal_dimension(data)

        return features

    def _calculate_sample_entropy(
        self, data: np.ndarray, m: int = 2, r: float = 0.2
    ) -> float:
        """Calculate sample entropy of the signal"""
        N = len(data)
        if N < m + 1:
            return 0.0

        std_data = np.std(data)
        if std_data == 0:
            return 0.0

        r_threshold = r * std_data

        def _maxdist(xi, xj, m):
            return max([abs(xi[k] - xj[k]) for k in range(m)])

        def _phi(m):
            patterns = np.array([data[i : i + m] for i in range(N - m)])
            count = 0
            for i in range(len(patterns)):
                for j in range(len(patterns)):
                    if i != j and _maxdist(patterns[i], patterns[j], m) < r_threshold:
                        count += 1
            return count / (N - m)

        phi_m = _phi(m)
        phi_m1 = _phi(m + 1)

        if phi_m == 0 or phi_m1 == 0:
            return 0.0

        return float(-np.log(phi_m1 / phi_m))

    def _calculate_fractal_dimension(self, data: np.ndarray) -> float:
        """Calculate Higuchi fractal dimension"""
        k_max = 5
        N = len(data)

        L = []
        for k in range(1, k_max + 1):
            Lk = 0
            for m in range(k):
                Lmk = 0
                for i in range(1, int((N - m) / k)):
                    Lmk += abs(data[m + i * k] - data[m + (i - 1) * k])
                Lmk = Lmk * (N - 1) / (k * int((N - m) / k) * k)
                Lk += Lmk
            L.append(Lk / k)

        if len(L) < 2:
            return 1.0

        x = np.log(np.arange(1, k_max + 1))
        y = np.log(L)

        coeffs = np.polyfit(x, y, 1)
        return float(-coeffs[0])
