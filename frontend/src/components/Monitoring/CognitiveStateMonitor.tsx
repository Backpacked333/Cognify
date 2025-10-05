import { Box, Typography, CircularProgress, Stack } from '@mui/material';
import { useMonitoringStore } from '../../store/monitoring';

export default function CognitiveStateMonitor() {
  const cognitiveStates = useMonitoringStore(state => state.cognitiveStates);
  const latestState = cognitiveStates[cognitiveStates.length - 1];

  const metrics = [
    { label: 'Attention', value: latestState?.attention || 0, color: '#2196f3' },
    { label: 'Engagement', value: latestState?.engagement || 0, color: '#4caf50' },
    { label: 'Cognitive Load', value: latestState?.cognitive_load || 0, color: '#ff9800' },
    { label: 'Fatigue', value: latestState?.fatigue || 0, color: '#f44336' },
  ];

  return (
    <Box height="100%" display="flex" flexDirection="column">
      <Typography variant="h6" gutterBottom>
        Cognitive State
      </Typography>

      <Box flex={1} display="flex" alignItems="center" justifyContent="center">
        {!latestState ? (
          <Typography variant="body2" color="text.secondary">
            Waiting for data...
          </Typography>
        ) : (
          <Stack spacing={3} width="100%">
            {metrics.map((metric) => (
              <Box 
                key={metric.label} 
                display="flex" 
                alignItems="center" 
                justifyContent="space-between"
              >
                <Typography variant="body1" sx={{ minWidth: 120 }}>
                  {metric.label}
                </Typography>
                <Box position="relative" display="inline-flex">
                  <CircularProgress 
                    variant="determinate" 
                    value={metric.value * 100}
                    size={60}
                    sx={{ 
                      color: metric.color,
                      '& .MuiCircularProgress-circle': {
                        strokeLinecap: 'round',
                      }
                    }}
                  />
                  <Box
                    sx={{
                      top: 0,
                      left: 0,
                      bottom: 0,
                      right: 0,
                      position: 'absolute',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <Typography 
                      variant="caption" 
                      component="div" 
                      color="text.secondary"
                      fontWeight="bold"
                    >
                      {Math.round(metric.value * 100)}
                    </Typography>
                  </Box>
                </Box>
              </Box>
            ))}
          </Stack>
        )}
      </Box>
    </Box>
  );
}
