import { Grid, Paper, Typography } from '@mui/material';
import BrainwaveChart from './BrainwaveChart';
import CognitiveStateMonitor from './CognitiveStateMonitor';
import SignalQualityIndicator from './SignalQualityIndicator';
import { useMonitoringStore } from '../../store/monitoring';
import { useEffect } from 'react';

export default function Monitoring() {
  const startMonitoring = useMonitoringStore(state => state.startMonitoring);
  const stopMonitoring = useMonitoringStore(state => state.stopMonitoring);

  useEffect(() => {
    startMonitoring();
    return () => stopMonitoring();
  }, [startMonitoring, stopMonitoring]);

  return (
    <Grid container spacing={3}>
      <Grid item xs={12}>
        <Typography variant="h4" gutterBottom>
          Real-time Monitoring
        </Typography>
      </Grid>

      <Grid item xs={12}>
        <Paper sx={{ p: 2 }}>
          <SignalQualityIndicator />
        </Paper>
      </Grid>

      <Grid item xs={12} md={8}>
        <Paper sx={{ p: 2, height: '400px' }}>
          <BrainwaveChart />
        </Paper>
      </Grid>

      <Grid item xs={12} md={4}>
        <Paper sx={{ p: 2, height: '400px' }}>
          <CognitiveStateMonitor />
        </Paper>
      </Grid>
    </Grid>
  );
} 