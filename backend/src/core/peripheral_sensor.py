"""Peripheral sensor processing for wrist-worn biosensors (EDA, PPG/HRV).

Evidence base (feasibility assessment Sections 2 and 3):
- RMSSD is the only HRV metric reliably extractable from ultra-short windows
  (r = 0.93+ in 30-second windows, Munoz et al., N = 3,387)
- Wrist EDA achieves 93% binary stress classification (WESAD benchmark)
- Motion artifacts can be 10x larger than pulsatile signal; accelerometer-based
  quality gating is essential
- 14-49% of PPG data is corrupted by artifacts in ambulatory recordings
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy import signal
import logging

from .cognitive_state import PhysiologicalState

logger = logging.getLogger(__name__)


@dataclass
class WristSensorConfig:
    """Configuration for wrist-worn sensor processing."""
    ppg_sampling_rate: float = 64.0    # Empatica E4/EmbracePlus PPG rate
    eda_sampling_rate: float = 4.0      # Standard EDA sampling rate
    accel_sampling_rate: float = 32.0   # Accelerometer sampling rate
    rmssd_window_seconds: float = 30.0  # Minimum window for reliable RMSSD
    motion_threshold_g: float = 0.3     # Motion artifact rejection threshold
    scr_min_amplitude: float = 0.01     # Minimum SCR amplitude (microsiemens)
    quality_window_seconds: float = 10.0


class PeripheralSensorProcessor:
    """Process wrist-worn biosensor data (PPG, EDA, accelerometer).

    Designed for late fusion with EEG data per feasibility Section 3:
    late fusion handles degraded/missing sensor data more gracefully
    than early fusion.
    """

    def __init__(self, config: Optional[WristSensorConfig] = None):
        self.config = config or WristSensorConfig()
        self._ppg_buffer: List[float] = []
        self._eda_buffer: List[float] = []
        self._accel_buffer: List[Tuple[float, float, float]] = []
        self._ibi_buffer: List[float] = []  # Inter-beat intervals

    def process_ppg(self, ppg_samples: np.ndarray,
                    accel_samples: Optional[np.ndarray] = None
                    ) -> Tuple[float, float, float]:
        """Extract heart rate and RMSSD from PPG with motion artifact gating.

        Per feasibility Section 2: RMSSD is the ONLY metric reliably
        extractable from ultra-short windows. LF/HF ratio is excluded
        by design (requires 300 seconds).

        Args:
            ppg_samples: Raw PPG signal
            accel_samples: Optional accelerometer magnitude for artifact gating

        Returns:
            Tuple of (heart_rate_bpm, rmssd_ms, signal_quality)
        """
        try:
            quality = 1.0

            # Motion artifact gating (Section 2: motion 10x larger than signal)
            if accel_samples is not None:
                motion_mag = np.sqrt(np.sum(accel_samples**2, axis=-1)) \
                    if accel_samples.ndim > 1 else accel_samples
                motion_ratio = np.mean(motion_mag > self.config.motion_threshold_g)
                quality *= max(0.0, 1.0 - motion_ratio)

                if motion_ratio > 0.5:
                    logger.warning("PPG data >50%% motion-corrupted, quality-gating")
                    return (0.0, 0.0, quality)

            # Band-pass filter PPG (0.5-4 Hz for cardiac signal)
            if len(ppg_samples) < 10:
                return (0.0, 0.0, 0.0)

            nyquist = self.config.ppg_sampling_rate / 2
            b, a = signal.butter(3, [0.5 / nyquist, 4.0 / nyquist], btype='band')
            filtered = signal.filtfilt(b, a, ppg_samples)

            # Peak detection for IBI extraction
            peaks, properties = signal.find_peaks(
                filtered,
                distance=int(self.config.ppg_sampling_rate * 0.4),  # Min 0.4s between beats
                prominence=np.std(filtered) * 0.3
            )

            if len(peaks) < 3:
                return (0.0, 0.0, quality * 0.3)

            # Inter-beat intervals in milliseconds
            ibis = np.diff(peaks) / self.config.ppg_sampling_rate * 1000

            # Reject physiologically impossible IBIs (< 300ms or > 2000ms)
            valid_mask = (ibis >= 300) & (ibis <= 2000)
            ibis = ibis[valid_mask]

            if len(ibis) < 2:
                return (0.0, 0.0, quality * 0.3)

            # Heart rate from mean IBI
            hr = 60000.0 / np.mean(ibis)

            # RMSSD calculation (the gold standard for ultra-short HRV)
            successive_diffs = np.diff(ibis)
            rmssd = np.sqrt(np.mean(successive_diffs ** 2))

            # Quality based on IBI consistency
            ibi_cv = np.std(ibis) / np.mean(ibis) if np.mean(ibis) > 0 else 1.0
            quality *= max(0.0, 1.0 - min(1.0, ibi_cv))

            return (float(hr), float(rmssd), float(quality))

        except Exception as e:
            logger.error(f"PPG processing failed: {e}")
            return (0.0, 0.0, 0.0)

    def process_eda(self, eda_samples: np.ndarray) -> Tuple[float, float, float]:
        """Extract tonic SCL and phasic SCR frequency from EDA signal.

        Per feasibility Section 2: wrist EDA achieves 81% recall for
        engaged vs disengaged students (Di Lascio et al. 2018).
        SCR onset latency is 1-3 seconds after stimulus.

        Returns:
            Tuple of (skin_conductance_level, scr_frequency_per_min, signal_quality)
        """
        try:
            if len(eda_samples) < 4:
                return (0.0, 0.0, 0.0)

            # Tonic component: low-pass filtered SCL
            nyquist = self.config.eda_sampling_rate / 2
            if nyquist > 0.05:
                b, a = signal.butter(2, 0.05 / nyquist, btype='low')
                tonic = signal.filtfilt(b, a, eda_samples)
            else:
                tonic = eda_samples

            scl = float(np.mean(tonic))

            # Phasic component (SCR detection)
            phasic = eda_samples - tonic

            # Count non-specific SCRs (amplitude > threshold)
            peaks, properties = signal.find_peaks(
                phasic,
                height=self.config.scr_min_amplitude,
                distance=int(self.config.eda_sampling_rate * 1.0)  # Min 1s between SCRs
            )

            duration_minutes = len(eda_samples) / self.config.eda_sampling_rate / 60
            scr_freq = len(peaks) / max(duration_minutes, 1/60)

            # Quality: EDA should be positive and within physiological range
            quality = 1.0
            if scl < 0.01 or scl > 40:  # Microsiemens
                quality = 0.2

            return (scl, float(scr_freq), quality)

        except Exception as e:
            logger.error(f"EDA processing failed: {e}")
            return (0.0, 0.0, 0.0)

    def compute_physiological_state(
        self,
        ppg_samples: Optional[np.ndarray] = None,
        eda_samples: Optional[np.ndarray] = None,
        accel_samples: Optional[np.ndarray] = None,
        temperature: Optional[float] = None,
    ) -> PhysiologicalState:
        """Compute complete physiological state from available wrist sensor data.

        Handles partial data gracefully — any combination of sensors can be
        absent without failure (graceful degradation per Section 12).
        """
        state = PhysiologicalState()

        # PPG -> HR + RMSSD
        if ppg_samples is not None and len(ppg_samples) > 0:
            hr, rmssd, ppg_quality = self.process_ppg(ppg_samples, accel_samples)
            state.heart_rate = hr
            state.rmssd = rmssd
            state.signal_quality = ppg_quality

        # EDA -> SCL + SCR frequency
        if eda_samples is not None and len(eda_samples) > 0:
            scl, scr_freq, eda_quality = self.process_eda(eda_samples)
            state.skin_conductance_level = scl
            state.scr_frequency = scr_freq
            # Blend quality from both sources
            if state.signal_quality > 0:
                state.signal_quality = (state.signal_quality + eda_quality) / 2
            else:
                state.signal_quality = eda_quality

        # Accelerometer -> motion magnitude
        if accel_samples is not None and len(accel_samples) > 0:
            if accel_samples.ndim > 1:
                state.motion_magnitude = float(
                    np.mean(np.sqrt(np.sum(accel_samples**2, axis=-1))))
            else:
                state.motion_magnitude = float(np.mean(np.abs(accel_samples)))

        # Temperature
        if temperature is not None:
            state.skin_temperature = temperature

        return state
