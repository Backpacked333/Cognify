import { create } from 'zustand';
import { EEGReading, CognitiveState } from '../types/eeg';
import { eegApi } from '../services/api';

interface MonitoringState {
  readings: EEGReading[];
  cognitiveStates: CognitiveState[];
  isMonitoring: boolean;
  error: string | null;
  monitoringInterval: NodeJS.Timeout | null;
  startMonitoring: () => void;
  stopMonitoring: () => void;
  addReading: (reading: EEGReading) => void;
  addCognitiveState: (state: CognitiveState) => void;
}

export const useMonitoringStore = create<MonitoringState>((set, get) => ({
  readings: [],
  cognitiveStates: [],
  isMonitoring: false,
  error: null,
  monitoringInterval: null,

  startMonitoring: () => {
    if (get().isMonitoring) return;

    const interval = setInterval(async () => {
      try {
        // Simulate reading from device
        const reading: EEGReading = {
          id: crypto.randomUUID(),
          timestamp: new Date().toISOString(),
          channels: {
            'Fz': Math.sin(Date.now() / 1000) + Math.random() * 0.1,
            'Cz': Math.cos(Date.now() / 1000) + Math.random() * 0.1,
            'Pz': Math.sin(Date.now() / 1000 + Math.PI/4) + Math.random() * 0.1,
          }
        };

        const response = await eegApi.processReading(reading);
        
        get().addReading(reading);
        get().addCognitiveState(response.cognitive_state);
        
      } catch (error) {
        set({ error: 'Failed to process reading' });
      }
    }, 4); // 250Hz sampling rate

    set({ isMonitoring: true, error: null, monitoringInterval: interval });
  },

  stopMonitoring: () => {
    if (get().monitoringInterval) {
      clearInterval(get().monitoringInterval);
    }
    set({ isMonitoring: false });
  },

  addReading: (reading: EEGReading) => {
    set(state => ({
      readings: [...state.readings.slice(-750), reading] // Keep last 3 seconds
    }));
  },

  addCognitiveState: (cogState: CognitiveState) => {
    set(state => ({
      cognitiveStates: [...state.cognitiveStates.slice(-100), cogState]
    }));
  },
}));     