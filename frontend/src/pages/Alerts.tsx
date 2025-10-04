import React from 'react';
import { Box, Typography, Button, Grid, Card, CardContent, Chip } from '@mui/material';
import { Add, Notifications } from '@mui/icons-material';

const Alerts: React.FC = () => {
  // Mock data for demonstration
  const alerts = [
    {
      id: 1,
      name: 'High Value Opportunities',
      description: 'Alerts for opportunities over $500K',
      type: 'amount_threshold',
      is_active: true,
      last_triggered: '2024-01-15',
    },
    {
      id: 2,
      name: 'Infrastructure Projects',
      description: 'New infrastructure projects in Bergen County',
      type: 'municipality',
      is_active: true,
      last_triggered: '2024-01-14',
    },
    {
      id: 3,
      name: 'EdTech Purchases',
      description: 'Education technology purchases',
      type: 'project_type',
      is_active: false,
      last_triggered: null,
    },
  ];

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          Alerts
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => {/* Handle create alert */}}
        >
          Create Alert
        </Button>
      </Box>
      
      <Grid container spacing={2}>
        {alerts.map((alert) => (
          <Grid item xs={12} md={6} key={alert.id}>
            <Card>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
                  <Typography variant="h6">
                    {alert.name}
                  </Typography>
                  <Chip
                    label={alert.is_active ? 'Active' : 'Inactive'}
                    size="small"
                    color={alert.is_active ? 'success' : 'default'}
                  />
                </Box>
                
                <Typography variant="body2" color="textSecondary" mb={2}>
                  {alert.description}
                </Typography>
                
                <Box display="flex" gap={1} mb={2}>
                  <Chip
                    label={alert.type.replace('_', ' ')}
                    size="small"
                    color="primary"
                  />
                  {alert.last_triggered && (
                    <Chip
                      label={`Last triggered: ${new Date(alert.last_triggered).toLocaleDateString()}`}
                      size="small"
                      color="info"
                    />
                  )}
                </Box>
                
                <Box display="flex" gap={1}>
                  <Button size="small" variant="outlined">
                    Edit
                  </Button>
                  <Button size="small" variant="outlined" color="error">
                    Delete
                  </Button>
                  <Button size="small" variant="outlined">
                    Test
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
};

export default Alerts;
