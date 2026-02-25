from typing import Tuple, Optional, List, Dict
import numpy as np
from scipy import signal, stats
from scipy.fft import fft, fftfreq
import pywt
import logging
from dataclasses import dataclass, field
import mne
from sklearn.preprocessing import RobustScaler

logger = logging.getLogger(__name__)


@dataclass
class SignalProcessingConfig:
    """Configuration for signal processing.

    Updated per feasibility assessment Section 12 ML pipeline:
    - Band-pass 1-40 Hz (was 0.5-100 Hz; 40 Hz upper bound reduces muscle artifact)
    - Notch at 60 Hz for North American power line frequency
    - Artifact threshold at 100 uV (absolute) rather than z-score only
    - Aperiodic (1/f slope) features prioritized for classroom noise robustness
    """
    sampling_rate: float = 250.0
    notch_freq: float = 60.0          # 60 Hz for North America (configurable to 50 Hz)
    bandpass_low: float = 1.0          # High-pass at 1 Hz (was 0.5)
    bandpass_high: float = 40.0        # Low-pass at 40 Hz (was 100; reduces muscle artifact)
    filter_order: int = 4
    wavelet_name: str = 'db4'
    decomposition_level: int = 5
    artifact_threshold_z: float = 3.0   # Z-score threshold for statistical rejection
    artifact_threshold_uv: float = 100.0  # Absolute voltage threshold (microvolts)
    baseline_correction: bool = True
    ica_components: int = 10
    # Age-adjusted band definitions (Section 1: TBR linear decrease with age)
    theta_range: Tuple[float, float] = (4.0, 8.0)
    alpha_range: Tuple[float, float] = (8.0, 13.0)
    beta_range: Tuple[float, float] = (13.0, 30.0)
    high_beta_range: Tuple[float, float] = (24.0, 31.0)  # Math anxiety signature
    delta_range: Tuple[float, float] = (0.5, 4.0)
    gamma_range: Tuple[float, float] = (30.0, 40.0)  # Capped at bandpass_high


class SignalProcessor:
    """Advanced EEG signal processing with artifact removal and feature extraction.

    Aligned with feasibility assessment recommendations:
    - Preprocessing pipeline: band-pass 1-40 Hz, notch 60 Hz, threshold rejection, ASR
    - Feature extraction: Welch PSD, age-adjusted band power, aperiodic 1/f slope
    - Aperiodic features are more noise-robust than narrowband oscillatory measures
      in classroom settings (Section 6: lab 3.5% vs classroom 55% epoch rejection)
    """

    def __init__(self, config: Optional[SignalProcessingConfig] = None,
                 sampling_rate: Optional[float] = None):
        if config is None:
            config = SignalProcessingConfig()
        if sampling_rate is not None:
            config.sampling_rate = sampling_rate
        self.config = config
        self.scaler = RobustScaler()
        self._initialize_filters()

    def _initialize_filters(self):
        """Initialize all required filters."""
        nyquist = self.config.sampling_rate / 2

        # Notch filter for power line interference
        self.notch_b, self.notch_a = signal.iirnotch(
            self.config.notch_freq,
            Q=30.0,
            fs=self.config.sampling_rate
        )

        # Band-pass filter (1-40 Hz per feasibility recommendation)
        self.bp_b, self.bp_a = signal.butter(
            self.config.filter_order,
            [self.config.bandpass_low / nyquist,
             self.config.bandpass_high / nyquist],
            btype='band'
        )

    def preprocess_signal(
        self,
        data: np.ndarray,
        remove_artifacts: bool = True,
        apply_ica: bool = True
    ) -> np.ndarray:
        """
        Comprehensive signal preprocessing pipeline.

        Pipeline order per feasibility Section 12:
        1. Band-pass filter 1-40 Hz
        2. Notch at 60 Hz
        3. Threshold-based artifact rejection (> 100 uV)
        4. ASR for continuous artifact correction (via ICA fallback)
        """
        try:
            # Apply band-pass filter (replaces separate HP + LP)
            data = signal.filtfilt(self.bp_b, self.bp_a, data)

            # Apply notch filter
            data = signal.filtfilt(self.notch_b, self.notch_a, data)

            if remove_artifacts:
                data = self.remove_artifacts(data)

            if apply_ica and len(data) > self.config.ica_components:
                data = self.apply_ica(data)

            return data

        except Exception as e:
            logger.error(f"Signal preprocessing failed: {e}")
            return data

    def remove_artifacts(self, data: np.ndarray) -> np.ndarray:
        """Remove artifacts using both absolute threshold and statistical methods.

        Feasibility Section 12: threshold-based artifact rejection (> 100 uV)
        combined with z-score based statistical rejection.
        """
        try:
            clean_data = data.copy()

            # Absolute voltage threshold rejection (100 uV)
            abs_mask = np.abs(clean_data) < self.config.artifact_threshold_uv

            # Z-score based artifact detection
            z_scores = np.abs(stats.zscore(clean_data))
            z_mask = z_scores < self.config.artifact_threshold_z

            # Combined mask
            mask = abs_mask & z_mask
            artifact_indices = np.where(~mask)[0]

            if len(artifact_indices) > 0:
                clean_indices = np.where(mask)[0]
                if len(clean_indices) > 1:
                    clean_data[artifact_indices] = np.interp(
                        artifact_indices,
                        clean_indices,
                        data[clean_indices]
                    )

            return clean_data

        except Exception as e:
            logger.error(f"Artifact removal failed: {e}")
            return data

    def apply_ica(self, data: np.ndarray) -> np.ndarray:
        """Apply ICA for artifact removal."""
        try:
            ch_names = ['EEG']
            ch_types = ['eeg']
            info = mne.create_info(ch_names, self.config.sampling_rate, ch_types)
            raw = mne.io.RawArray(data.reshape(1, -1), info)

            ica = mne.preprocessing.ICA(
                n_components=self.config.ica_components,
                random_state=42
            )
            ica.fit(raw)

            artifact_components = self._identify_artifact_components(ica)
            ica.exclude = artifact_components

            clean_raw = ica.apply(raw.copy())
            return clean_raw.get_data()[0]

        except Exception as e:
            logger.error(f"ICA application failed: {e}")
            return data

    def _identify_artifact_components(self, ica) -> List[int]:
        """Identify ICA components that represent artifacts."""
        artifact_components = []

        properties = ica.get_properties()

        for idx, prop in enumerate(properties):
            if prop['kurtosis'] > 2.0:
                artifact_components.append(idx)
            if prop['high_freq'] > 0.4:
                artifact_components.append(idx)

        return list(set(artifact_components))

    def calculate_band_power(
        self,
        data: np.ndarray,
        freq_range: Tuple[float, float]
    ) -> float:
        """Calculate power in a specific frequency band using Welch's periodogram.

        This is the primary feature extraction method per feasibility Section 12.
        """
        try:
            if len(data) < 4:
                return 0.0
            freqs, psd = signal.welch(
                data,
                fs=self.config.sampling_rate,
                nperseg=min(256, len(data))
            )
            band_mask = (freqs >= freq_range[0]) & (freqs <= freq_range[1])
            return float(np.trapz(psd[band_mask], freqs[band_mask]))
        except Exception as e:
            logger.error(f"Band power calculation failed: {e}")
            return 0.0

    def compute_coherence(
        self,
        data1: np.ndarray,
        data2: np.ndarray
    ) -> float:
        """Compute coherence between two channels."""
        try:
            if len(data1) < 4 or len(data2) < 4:
                return 0.0
            freqs, coh = signal.coherence(
                data1, data2,
                fs=self.config.sampling_rate,
                nperseg=min(256, min(len(data1), len(data2)))
            )
            return float(np.mean(coh))
        except Exception as e:
            logger.error(f"Coherence computation failed: {e}")
            return 0.0

    def extract_aperiodic_slope(self, data: np.ndarray) -> Tuple[float, float]:
        """Extract aperiodic (1/f) spectral slope and offset.

        Aperiodic measures are MORE noise-robust than narrowband oscillatory
        measures in classroom settings (feasibility Section 6). A 2025 Springer
        study successfully measured aperiodic activity in 93 children (ages 9-10)
        using Emotiv EPOC X in a school setting.

        Returns:
            Tuple of (slope, offset) from linear fit to log-log PSD.
            Slope is typically negative (-1 to -3 for healthy EEG).
        """
        try:
            if len(data) < 4:
                return (0.0, 0.0)
            freqs, psd = signal.welch(
                data,
                fs=self.config.sampling_rate,
                nperseg=min(256, len(data))
            )

            # Fit 1/f in the 2-40 Hz range (avoid DC and above bandpass)
            fit_mask = (freqs >= 2.0) & (freqs <= self.config.bandpass_high)
            if np.sum(fit_mask) < 3:
                return (0.0, 0.0)

            log_freqs = np.log10(freqs[fit_mask])
            log_psd = np.log10(psd[fit_mask] + 1e-12)

            slope, offset = np.polyfit(log_freqs, log_psd, 1)
            return (float(slope), float(offset))

        except Exception as e:
            logger.error(f"Aperiodic slope extraction failed: {e}")
            return (0.0, 0.0)

    def extract_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract comprehensive set of features from the signal.

        Includes both traditional features and the research-recommended
        aperiodic slope for noise-robust classification.
        """
        features = {}

        # Time domain features
        features.update(self._extract_time_domain_features(data))

        # Frequency domain features
        features.update(self._extract_frequency_domain_features(data))

        # Wavelet features
        features.update(self._extract_wavelet_features(data))

        # Complexity measures
        features.update(self._extract_complexity_features(data))

        # Aperiodic features (noise-robust for classroom deployment)
        slope, offset = self.extract_aperiodic_slope(data)
        features['aperiodic_slope'] = slope
        features['aperiodic_offset'] = offset

        # Research-recommended band powers
        features['theta_power'] = self.calculate_band_power(
            data, self.config.theta_range)
        features['alpha_power'] = self.calculate_band_power(
            data, self.config.alpha_range)
        features['beta_power'] = self.calculate_band_power(
            data, self.config.beta_range)
        features['high_beta_power'] = self.calculate_band_power(
            data, self.config.high_beta_range)
        features['delta_power'] = self.calculate_band_power(
            data, self.config.delta_range)
        features['gamma_power'] = self.calculate_band_power(
            data, self.config.gamma_range)

        return features

    def _extract_time_domain_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract time domain features."""
        return {
            'mean': np.mean(data),
            'std': np.std(data),
            'skewness': stats.skew(data),
            'kurtosis': stats.kurtosis(data),
            'rms': np.sqrt(np.mean(data**2)),
            'zero_crossings': np.sum(np.diff(np.signbit(data).astype(int))),
            'mobility': self._calculate_mobility(data),
            'complexity': self._calculate_complexity(data)
        }

    def _extract_frequency_domain_features(
        self,
        data: np.ndarray
    ) -> Dict[str, float]:
        """Extract frequency domain features."""
        freqs, psd = signal.welch(
            data,
            fs=self.config.sampling_rate,
            nperseg=min(256, len(data))
        )

        return {
            'peak_frequency': freqs[np.argmax(psd)],
            'mean_frequency': np.average(freqs, weights=psd),
            'median_frequency': freqs[np.argwhere(
                np.cumsum(psd) >= 0.5 * np.sum(psd)
            )[0][0]],
            'spectral_entropy': stats.entropy(psd),
            'band_power': np.sum(psd),
            'relative_power': psd / np.sum(psd)
        }

    def _extract_wavelet_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract wavelet-based features."""
        coeffs = pywt.wavedec(
            data,
            self.config.wavelet_name,
            level=self.config.decomposition_level
        )

        features = {}
        for i, coef in enumerate(coeffs):
            features.update({
                f'wavelet_energy_{i}': np.sum(coef**2),
                f'wavelet_entropy_{i}': stats.entropy(np.abs(coef)),
                f'wavelet_std_{i}': np.std(coef)
            })

        return features

    def _extract_complexity_features(self, data: np.ndarray) -> Dict[str, float]:
        """Extract complexity-based features."""
        return {
            'hjorth_mobility': self._calculate_mobility(data),
            'hjorth_complexity': self._calculate_complexity(data),
        }

    def _calculate_mobility(self, data: np.ndarray) -> float:
        """Calculate Hjorth mobility parameter."""
        diff = np.diff(data)
        return np.std(diff) / np.std(data) if np.std(data) > 0 else 0.0

    def _calculate_complexity(self, data: np.ndarray) -> float:
        """Calculate signal complexity using Hjorth complexity."""
        diff1 = np.diff(data)
        diff2 = np.diff(diff1)

        mob_data = self._calculate_mobility(data)
        mob_diff = self._calculate_mobility(diff1)

        return mob_diff / mob_data if mob_data != 0 else 0
