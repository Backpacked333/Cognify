import pytest
import asyncio
from datetime import datetime
import numpy as np

from eeg_learning.core.eeg_processor import EEGProcessor
from eeg_learning.data.models import EEGReading
from eeg_learning.utils.exceptions import ProcessingError

@pytest.fixture
def eeg_processor():
    return EEGProcessor(window_size=100)

@pytest.fixture
def mock_reading():
    return EEGReading(
        id=None,
        timestamp=datetime.now(),
        channels={
            'Fz': 0.5,
            'Cz': 0.3,
            'Pz': 0.4
        }
    )

@pytest.mark.asyncio
async def test_process_reading(eeg_processor, mock_reading):
    # Process single reading
    cognitive_state = await eeg_processor.process_reading(mock_reading)
    assert cognitive_state is not None
    assert 0 <= cognitive_state.attention <= 1
    assert 0 <= cognitive_state.engagement <= 1
    assert 0 <= cognitive_state.cognitive_load <= 1

@pytest.mark.asyncio
async def test_calibration(eeg_processor, mock_reading):
    # Process enough readings for calibration
    for _ in range(eeg_processor.window_size):
        await eeg_processor.process_reading(mock_reading)
        
    assert eeg_processor.calibrated
    assert len(eeg_processor.baseline_values) > 0

@pytest.mark.asyncio
async def test_difficulty_adjustment(eeg_processor, mock_reading):
    # Process readings and check difficulty adjustment
    for _ in range(eeg_processor.window_size):
        await eeg_processor.process_reading(mock_reading)
        
    adjustment = eeg_processor.get_difficulty_adjustment()
    assert -1 <= adjustment <= 1

@pytest.mark.asyncio
async def test_invalid_reading(eeg_processor):
    with pytest.raises(ProcessingError):
        await eeg_processor.process_reading(None) 