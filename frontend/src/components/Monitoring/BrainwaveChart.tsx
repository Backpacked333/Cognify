import { useRef, useEffect } from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { useMonitoringStore } from '../../store/monitoring';
import { Box, Typography } from '@mui/material';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const options = {
  responsive: true,
  maintainAspectRatio: false,
  animation: {
    duration: 0
  },
  scales: {
    x: {
      type: 'linear',
      display: true,
      title: {
        display: true,
        text: 'Time (s)'
      }
    },
    y: {
      display: true,
      title: {
        display: true,
        text: 'Amplitude'
      }
    }
  },
  plugins: {
    legend: {
      position: 'top' as const,
    },
    title: {
      display: true,
      text: 'EEG Brainwave Activity'
    }
  }
};

export default function BrainwaveChart() {
  const readings = useMonitoringStore(state => state.readings);
  const chartRef = useRef<ChartJS>(null);

  const data = {
    datasets: Object.entries(readings[0]?.channels || {}).map(([channel, _], i) => ({
      label: channel,
      data: readings.map((reading, j) => ({
        x: j * 0.004, // 250Hz sampling rate
        y: reading.channels[channel]
      })),
      borderColor: `hsl(${i * 137.5}, 70%, 50%)`,
      borderWidth: 1,
      pointRadius: 0,
    }))
  };

  useEffect(() => {
    const chart = chartRef.current;
    if (chart) {
      chart.update('none');
    }
  }, [readings]);

  return (
    <Box height="100%">
      <Line ref={chartRef} data={data} options={options} />
    </Box>
  );
} 