import { useState } from 'react';
import { 
  Box, 
  Typography, 
  List, 
  ListItem, 
  ListItemText,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField
} from '@mui/material';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { eegApi } from '../../services/api';
import type { Student } from '../../types/eeg';

export default function StudentList() {
  const [openDialog, setOpenDialog] = useState(false);
  const [newStudent, setNewStudent] = useState({
    name: '',
    age: '',
    grade_level: ''
  });
  const queryClient = useQueryClient();

  const { data: students, isLoading } = useQuery<Student[]>(
    ['students'],
    async () => {
      const response = await eegApi.getStudents();
      return response;
    }
  );

  const createMutation = useMutation(
    (student: Omit<Student, 'id'>) => eegApi.createStudent(student),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['students']);
        setOpenDialog(false);
        setNewStudent({ name: '', age: '', grade_level: '' });
      }
    }
  );

  const handleCreate = () => {
    createMutation.mutate({
      name: newStudent.name,
      age: parseInt(newStudent.age),
      grade_level: parseInt(newStudent.grade_level)
    });
  };

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">Students</Typography>
        <Button 
          variant="outlined" 
          size="small"
          onClick={() => setOpenDialog(true)}
        >
          Add Student
        </Button>
      </Box>

      {isLoading ? (
        <Typography>Loading...</Typography>
      ) : (
        <List>
          {students?.map((student) => (
            <ListItem key={student.id}>
              <ListItemText
                primary={student.name}
                secondary={`Grade ${student.grade_level}, Age ${student.age}`}
              />
            </ListItem>
          ))}
          {(!students || students.length === 0) && (
            <Typography variant="body2" color="text.secondary">
              No students yet
            </Typography>
          )}
        </List>
      )}

      <Dialog open={openDialog} onClose={() => setOpenDialog(false)}>
        <DialogTitle>Add New Student</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Name"
            fullWidth
            value={newStudent.name}
            onChange={(e) => setNewStudent({ ...newStudent, name: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Age"
            type="number"
            fullWidth
            value={newStudent.age}
            onChange={(e) => setNewStudent({ ...newStudent, age: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Grade Level"
            type="number"
            fullWidth
            value={newStudent.grade_level}
            onChange={(e) => setNewStudent({ ...newStudent, grade_level: e.target.value })}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button onClick={handleCreate} variant="contained">Create</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
