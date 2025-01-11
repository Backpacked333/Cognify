export interface EEGReading {
  id: string;
  timestamp: string;
  channels: Record<string, number>;
  quality?: number;
}

export interface CognitiveState {
  attention: number;
  engagement: number;
  cognitive_load: number;
  fatigue: number;
}

export interface TestQuestion {
  id: string;
  content: string;
  difficulty: number;
  subject: string;
  topic: string;
  options: string[];
}

export interface TestSession {
  id: string;
  student_id: string;
  start_time: string;
  end_time?: string;
  questions_asked: string[];
  cognitive_states: CognitiveState[];
  final_score?: number;
}

export interface Student {
  id: string;
  name: string;
  age: number;
  grade_level: number;
  baseline_metrics?: Record<string, number>;
} 