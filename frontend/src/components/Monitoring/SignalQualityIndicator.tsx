import { Box, Typography, LinearProgress, Stack } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { eegApi } from '../../services/api';

export default function SignalQualityIndicator() {
  const { data: deviceStatus } = useQuery(
    ['deviceStatus'],
    eegApi.getDeviceStatus,
    { refetchInterval: 2000 }
  );

  const signalQuality = deviceStatus?.signal_quality || {};
  const channels = Object.entries(signalQuality);

  const getQualityColor = (quality: number) => {
    if (quality >= 0.8) return '#4caf50';
    if (quality >= 0.5) return '#ff9800';
    return '#f44336';
  };

  const getQualityLabel = (quality: number) => {
    if (quality >= 0.8) return 'Good';
    if (quality >= 0.5) return 'Fair';
    return 'Poor';
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Signal Quality
      </Typography>

      {channels.length === 0 ? (
        <Typography variant="body2" color="text.secondary">
          No device connected
        </Typography>
      ) : (
        <Stack spacing={2}>
          {channels.map(([channel, quality]) => {
            const qualityValue = typeof quality === 'number' ? quality : 0;
            return (
              <Box key={channel}>
                <Box display="flex" justifyContent="space-between" mb={0.5}>
                  <Typography variant="body2" fontWeight="medium">
                    {channel}
                  </Typography>
                  <Typography 
                    variant="body2" 
                    sx={{ color: getQualityColor(qualityValue) }}
                    fontWeight="bold"
                  >
                    {getQualityLabel(qualityValue)} ({Math.round(qualityValue * 100)}%)
                  </Typography>
                </Box>
                <LinearProgress 
                  variant="determinate" 
                  value={qualityValue * 100}
                  sx={{
                    height: 6,
                    borderRadius: 1,
                    backgroundColor: 'rgba(0,0,0,0.1)',
                    '& .MuiLinearProgress-bar': {
                      backgroundColor: getQualityColor(qualityValue),
                      borderRadius: 1
                    }
                  }}
                />
              </Box>
            );
          })}
        </Stack>
      )}
    </Box>
  );
}
