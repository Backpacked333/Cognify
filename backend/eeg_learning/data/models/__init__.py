"""Database models - combines SQLAlchemy models and dataclass models"""

import importlib.util
from pathlib import Path

_models_py_path = Path(__file__).parent.parent / "models.py"
_spec = importlib.util.spec_from_file_location("_data_models_py", _models_py_path)
if _spec is not None and _spec.loader is not None:
    _data_models_module = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_data_models_module)

    BrainwaveType = _data_models_module.BrainwaveType
    EEGReading = _data_models_module.EEGReading
    Student = _data_models_module.Student
    TestQuestion = _data_models_module.TestQuestion
    TestSession = _data_models_module.TestSession
else:
    raise ImportError("Could not load dataclass models from models.py")

from eeg_learning.data.models.base import Base
from eeg_learning.data.models.session import CognitiveState
from eeg_learning.data.models.session import EEGReading as EEGReadingDB
from eeg_learning.data.models.session import Session
from eeg_learning.data.models.user import DevicePreference, User

__all__ = [
    "BrainwaveType",
    "EEGReading",
    "Student",
    "TestQuestion",
    "TestSession",
    "Base",
    "Session",
    "User",
    "DevicePreference",
    "CognitiveState",
    "EEGReadingDB",
]
