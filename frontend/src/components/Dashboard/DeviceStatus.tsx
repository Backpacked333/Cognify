import { useQuery } from '@tanstack/react-query';
import { 
  Box, 
  Typography, 
  Button, 
  CircularProgress,
  Alert,
  Stack,
  Chip
} from '@mui/material';
import { eegApi } from '../../services/api';
import { useState } from 'react';

export default function DeviceStatus() {
  const [connecting, setConnecting] = useState(false);

  const { data: status, isLoading, error, refetch } = useQuery(
    ['deviceStatus'],
    eegApi.getDeviceStatus,
    { refetchInterval: 5000 } // Refresh every 5 seconds
  );

  const handleConnect = async () => {
    try {
      setConnecting(true);
      await eegApi.connectDevice('mock'); // Replace with actual device type
      refetch();
    } catch (error) {
      console.error('Failed to connect:', error);
    } finally {
      setConnecting(false);
    }
  };

  if (isLoading) {
    return <CircularProgress />;
  }

  if (error) {
    return <Alert severity="error">Failed to get device status</Alert>;
  }

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Device Status
      </Typography>
      
      <Stack spacing={2}>
        <Box display="flex" alignItems="center" gap={2}>
          <Typography>Status:</Typography>
          <Chip 
            label={status?.connected ? 'Connected' : 'Disconnected'}
            color={status?.connected ? 'success' : 'error'}
          />
        </Box>

        {status?.connected && status.device_info && (
          <Box>
            <Typography variant="subtitle2" gutterBottom>
              Device Information
            </Typography>
            {Object.entries(status.device_info).map(([key, value]) => (
              <Typography key={key} variant="body2">
                {key}: {value}
              </Typography>
            ))}
          </Box>
        )}

        {status?.signal_quality && (
          <Box>
            <Typography variant="subtitle2" gutterBottom>
              Signal Quality
            </Typography>
            {Object.entries(status.signal_quality).map(([channel, quality]) => (
              <Box key={channel} display="flex" alignItems="center" gap={1}>
                <Typography variant="body2">{channel}:</Typography>
                <CircularProgress 
                  variant="determinate" 
                  value={quality * 100}
                  size={20}
                />
                <Typography variant="body2">
                  {Math.round(quality * 100)}%
                </Typography>
              </Box>
            ))}
          </Box>
        )}

        {!status?.connected && (
          <Button 
            variant="contained" 
            onClick={handleConnect}
            disabled={connecting}
          >
            {connecting ? 'Connecting...' : 'Connect Device'}
          </Button>
        )}
      </Stack>
    </Box>
  );
} 