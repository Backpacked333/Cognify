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
    const response = await api.post(`/api/v1/device/connect/${deviceType}`);
    return response.data;
  },

  getDeviceStatus: async () => {
    const response = await api.get('/api/v1/device/status');
    return response.data;
  },

  // Student management
  createStudent: async (studentData: Omit<Student, 'id'>) => {
    const response = await api.post('/api/v1/users/students', studentData);
    return response.data;
  },

  getStudentSessions: async (studentId: string) => {
    const response = await api.get<TestSession[]>(
      `/api/v1/users/${studentId}/sessions`
    );
    return response.data;
  },

  // Real-time processing
  processReading: async (reading: EEGReading) => {
    const response = await api.post<{
      cognitive_state: CognitiveState;
      difficulty_adjustment: number;
    }>('/api/v1/sessions/reading', reading);
    return response.data;
  },

  // Test sessions
  startTestSession: async (studentId: string, subject: string) => {
    const response = await api.post<TestSession>('/api/v1/sessions/start', {
      student_id: studentId,
      subject,
    });
    return response.data;
  },

  endTestSession: async (sessionId: string) => {
    const response = await api.post<TestSession>(
      `/api/v1/sessions/${sessionId}/end`
    );
    return response.data;
  },

  getStudents: async () => {
    const response = await api.get<Student[]>('/api/v1/users/students');
    return response.data;
  },

  getRecentSessions: async () => {
    const response = await api.get<TestSession[]>('/api/v1/sessions/recent');
    return response.data;
  },

  getNextQuestion: async (sessionId: string) => {
    const response = await api.get(`/api/v1/sessions/${sessionId}/next-question`);
    return response.data;
  },

  submitAnswer: async (sessionId: string, questionId: string, answer: string) => {
    const response = await api.post(`/api/v1/sessions/${sessionId}/answer`, {
      question_id: questionId,
      answer
    });
    return response.data;
  },
};      