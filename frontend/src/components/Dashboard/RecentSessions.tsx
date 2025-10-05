import { 
  Box, 
  Typography, 
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip
} from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { eegApi } from '../../services/api';
import type { TestSession } from '../../types/eeg';

export default function RecentSessions() {
  const { data: sessions, isLoading } = useQuery<TestSession[]>(
    ['recentSessions'],
    async () => {
      const response = await eegApi.getRecentSessions();
      return response;
    }
  );

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const getSessionStatus = (session: TestSession) => {
    if (session.end_time) {
      return <Chip label="Completed" color="success" size="small" />;
    }
    return <Chip label="In Progress" color="primary" size="small" />;
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Recent Test Sessions
      </Typography>

      {isLoading ? (
        <Typography>Loading...</Typography>
      ) : (
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Student ID</TableCell>
                <TableCell>Start Time</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Questions</TableCell>
                <TableCell>Score</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {sessions?.map((session) => (
                <TableRow key={session.id}>
                  <TableCell>{session.student_id.substring(0, 8)}...</TableCell>
                  <TableCell>{formatDate(session.start_time)}</TableCell>
                  <TableCell>{getSessionStatus(session)}</TableCell>
                  <TableCell>{session.questions_asked.length}</TableCell>
                  <TableCell>
                    {session.final_score !== undefined 
                      ? `${Math.round(session.final_score * 100)}%`
                      : '-'
                    }
                  </TableCell>
                </TableRow>
              ))}
              {(!sessions || sessions.length === 0) && (
                <TableRow>
                  <TableCell colSpan={5} align="center">
                    <Typography variant="body2" color="text.secondary">
                      No sessions yet
                    </Typography>
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Box>
  );
}
