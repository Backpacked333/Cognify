import axios from 'axios';
import type { 
  EEGReading, 
  CognitiveState, 
  TestSession, 
  Student 
} from '../types/eeg';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const eegApi = {
  // Device management
  connectDevice: async (deviceType: string) => {
    const response = await api.post(`/device/connect/${deviceType}`);
    return response.data;
  },

  getDeviceStatus: async () => {
    const response = await api.get('/device/status');
    return response.data;
  },

  // Student management
  createStudent: async (studentData: Omit<Student, 'id'>) => {
    const response = await api.post('/students', studentData);
    return response.data;
  },

  getStudentSessions: async (studentId: string) => {
    const response = await api.get<TestSession[]>(
      `/students/${studentId}/sessions`
    );
    return response.data;
  },

  // Real-time processing
  processReading: async (reading: EEGReading) => {
    const response = await api.post<{
      cognitive_state: CognitiveState;
      difficulty_adjustment: number;
    }>('/process/reading', reading);
    return response.data;
  },

  // Test sessions
  startTestSession: async (studentId: string, subject: string) => {
    const response = await api.post<TestSession>('/sessions/start', {
      student_id: studentId,
      subject,
    });
    return response.data;
  },

  endTestSession: async (sessionId: string) => {
    const response = await api.post<TestSession>(
      `/sessions/${sessionId}/end`
    );
    return response.data;
  },
}; 