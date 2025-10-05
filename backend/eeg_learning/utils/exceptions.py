class EEGLearningError(Exception):
    """Base exception for EEG Learning System"""

    pass


class DeviceError(EEGLearningError):
    """Raised when there's an issue with the EEG device"""

    pass


class ProcessingError(EEGLearningError):
    """Raised when there's an error processing EEG data"""

    pass


class StorageError(EEGLearningError):
    """Raised when there's an error with data storage"""

    pass


class CalibrationError(EEGLearningError):
    """Raised when there's an error during calibration"""

    pass


class TestingError(EEGLearningError):
    """Raised when there's an error during test administration"""

    pass
