import { useState } from 'react';
import {
  Box,
  Typography,
  Paper,
  Button,
  Radio,
  RadioGroup,
  FormControlLabel,
  FormControl,
  LinearProgress,
  Grid,
  Chip,
  Stack
} from '@mui/material';
import { useMutation } from '@tanstack/react-query';
import { eegApi } from '../../services/api';
import { useMonitoringStore } from '../../store/monitoring';
import type { TestQuestion, TestSession } from '../../types/eeg';

export default function Testing() {
  const [currentSession, setCurrentSession] = useState<TestSession | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<TestQuestion | null>(null);
  const [selectedAnswer, setSelectedAnswer] = useState<string>('');
  const [questionsAnswered, setQuestionsAnswered] = useState(0);
  
  const cognitiveStates = useMonitoringStore(state => state.cognitiveStates);
  const latestState = cognitiveStates[cognitiveStates.length - 1];

  const startSessionMutation = useMutation(
    (studentId: string) => eegApi.startTestSession(studentId, 'mathematics'),
    {
      onSuccess: (session) => {
        setCurrentSession(session);
        setQuestionsAnswered(0);
        fetchNextQuestion();
      }
    }
  );

  const endSessionMutation = useMutation(
    (sessionId: string) => eegApi.endTestSession(sessionId),
    {
      onSuccess: () => {
        setCurrentSession(null);
        setCurrentQuestion(null);
        setSelectedAnswer('');
        setQuestionsAnswered(0);
      }
    }
  );

  const fetchNextQuestion = async () => {
    if (!currentSession) return;
    
    try {
      const question = await eegApi.getNextQuestion(currentSession.id);
      setCurrentQuestion(question);
      setSelectedAnswer('');
    } catch (error) {
      console.error('Failed to fetch question:', error);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!currentSession || !currentQuestion || !selectedAnswer) return;

    try {
      await eegApi.submitAnswer(currentSession.id, currentQuestion.id, selectedAnswer);
      setQuestionsAnswered(prev => prev + 1);
      
      if (questionsAnswered >= 9) {
        endSessionMutation.mutate(currentSession.id);
      } else {
        fetchNextQuestion();
      }
    } catch (error) {
      console.error('Failed to submit answer:', error);
    }
  };

  const handleStartTest = () => {
    const studentId = 'demo-student-id';
    startSessionMutation.mutate(studentId);
  };

  const handleEndTest = () => {
    if (currentSession) {
      endSessionMutation.mutate(currentSession.id);
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Adaptive Testing
      </Typography>

      {!currentSession ? (
        <Paper sx={{ p: 4, textAlign: 'center' }}>
          <Typography variant="h6" gutterBottom>
            Ready to start a test?
          </Typography>
          <Typography variant="body2" color="text.secondary" paragraph>
            The system will adapt question difficulty based on your cognitive state.
          </Typography>
          <Button 
            variant="contained" 
            size="large"
            onClick={handleStartTest}
            disabled={startSessionMutation.isLoading}
          >
            {startSessionMutation.isLoading ? 'Starting...' : 'Start Test'}
          </Button>
        </Paper>
      ) : (
        <Grid container spacing={3}>
          <Grid item xs={12} md={8}>
            <Paper sx={{ p: 3 }}>
              <Box mb={3}>
                <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                  <Typography variant="h6">
                    Question {questionsAnswered + 1} of 10
                  </Typography>
                  <Chip 
                    label={`Difficulty: ${Math.round((currentQuestion?.difficulty || 0) * 100)}%`}
                    color="primary"
                  />
                </Box>
                <LinearProgress 
                  variant="determinate" 
                  value={(questionsAnswered / 10) * 100}
                  sx={{ mb: 2 }}
                />
              </Box>

              {currentQuestion ? (
                <Box>
                  <Typography variant="h5" gutterBottom>
                    {currentQuestion.content}
                  </Typography>

                  <FormControl component="fieldset" fullWidth sx={{ mt: 3 }}>
                    <RadioGroup
                      value={selectedAnswer}
                      onChange={(e) => setSelectedAnswer(e.target.value)}
                    >
                      {currentQuestion.options.map((option, index) => (
                        <FormControlLabel
                          key={index}
                          value={option}
                          control={<Radio />}
                          label={option}
                          sx={{ 
                            mb: 1,
                            p: 2,
                            border: '1px solid',
                            borderColor: 'divider',
                            borderRadius: 1,
                            '&:hover': {
                              backgroundColor: 'action.hover'
                            }
                          }}
                        />
                      ))}
                    </RadioGroup>
                  </FormControl>

                  <Box mt={3} display="flex" gap={2}>
                    <Button
                      variant="contained"
                      onClick={handleSubmitAnswer}
                      disabled={!selectedAnswer}
                      fullWidth
                    >
                      Submit Answer
                    </Button>
                    <Button
                      variant="outlined"
                      onClick={handleEndTest}
                    >
                      End Test
                    </Button>
                  </Box>
                </Box>
              ) : (
                <Typography>Loading question...</Typography>
              )}
            </Paper>
          </Grid>

          <Grid item xs={12} md={4}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Current Cognitive State
              </Typography>
              {latestState ? (
                <Stack spacing={2} mt={2}>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Attention
                    </Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={latestState.attention * 100}
                      sx={{ mt: 1 }}
                    />
                  </Box>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Engagement
                    </Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={latestState.engagement * 100}
                      sx={{ mt: 1 }}
                    />
                  </Box>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Cognitive Load
                    </Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={latestState.cognitive_load * 100}
                      sx={{ mt: 1 }}
                    />
                  </Box>
                  <Box>
                    <Typography variant="body2" color="text.secondary">
                      Fatigue
                    </Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={latestState.fatigue * 100}
                      sx={{ mt: 1 }}
                    />
                  </Box>
                </Stack>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No data available
                </Typography>
              )}
            </Paper>
          </Grid>
        </Grid>
      )}
    </Box>
  );
}
