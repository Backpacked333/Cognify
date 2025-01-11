import { Grid, Paper, Typography } from '@mui/material';
import DeviceStatus from './DeviceStatus';
import StudentList from './StudentList';
import RecentSessions from './RecentSessions';
import CognitiveMetrics from './CognitiveMetrics';

export default function Dashboard() {
  return (
    <Grid container spacing={3}>
      <Grid item xs={12}>
        <Typography variant="h4" gutterBottom>
          Dashboard
        </Typography>
      </Grid>
      
      <Grid item xs={12} md={6}>
        <Paper sx={{ p: 2 }}>
          <DeviceStatus />
        </Paper>
      </Grid>
      
      <Grid item xs={12} md={6}>
        <Paper sx={{ p: 2 }}>
          <CognitiveMetrics />
        </Paper>
      </Grid>
      
      <Grid item xs={12} md={8}>
        <Paper sx={{ p: 2 }}>
          <RecentSessions />
        </Paper>
      </Grid>
      
      <Grid item xs={12} md={4}>
        <Paper sx={{ p: 2 }}>
          <StudentList />
        </Paper>
      </Grid>
    </Grid>
  );
} 