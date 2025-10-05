import { Box, Typography, LinearProgress, Stack } from '@mui/material';
import { useMonitoringStore } from '../../store/monitoring';

export default function CognitiveMetrics() {
  const cognitiveStates = useMonitoringStore(state => state.cognitiveStates);
  const latestState = cognitiveStates[cognitiveStates.length - 1];

  const metrics = [
    { label: 'Attention', value: latestState?.attention || 0, color: '#2196f3' },
    { label: 'Engagement', value: latestState?.engagement || 0, color: '#4caf50' },
    { label: 'Cognitive Load', value: latestState?.cognitive_load || 0, color: '#ff9800' },
    { label: 'Fatigue', value: latestState?.fatigue || 0, color: '#f44336' },
  ];

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Current Cognitive Metrics
      </Typography>

      {!latestState ? (
        <Typography variant="body2" color="text.secondary">
          No data available. Start monitoring to see metrics.
        </Typography>
      ) : (
        <Stack spacing={2}>
          {metrics.map((metric) => (
            <Box key={metric.label}>
              <Box display="flex" justifyContent="space-between" mb={0.5}>
                <Typography variant="body2">{metric.label}</Typography>
                <Typography variant="body2" fontWeight="bold">
                  {Math.round(metric.value * 100)}%
                </Typography>
              </Box>
              <LinearProgress 
                variant="determinate" 
                value={metric.value * 100}
                sx={{
                  height: 8,
                  borderRadius: 1,
                  backgroundColor: 'rgba(0,0,0,0.1)',
                  '& .MuiLinearProgress-bar': {
                    backgroundColor: metric.color
                  }
                }}
              />
            </Box>
          ))}
        </Stack>
      )}
    </Box>
  );
}
