import React from 'react';
import { Box, Typography, Grid, Paper } from '@mui/material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';

const Analytics: React.FC = () => {
  // Mock data for demonstration
  const activityData = [
    { month: 'Jan', opportunities: 45, value: 1200000 },
    { month: 'Feb', opportunities: 52, value: 1500000 },
    { month: 'Mar', opportunities: 38, value: 1100000 },
    { month: 'Apr', opportunities: 61, value: 1800000 },
    { month: 'May', opportunities: 55, value: 1600000 },
    { month: 'Jun', opportunities: 67, value: 2000000 },
  ];

  const sectorData = [
    { sector: 'Infrastructure', count: 25, value: 800000 },
    { sector: 'Education', count: 18, value: 600000 },
    { sector: 'Development', count: 15, value: 500000 },
    { sector: 'Technology', count: 12, value: 400000 },
    { sector: 'Transportation', count: 8, value: 300000 },
  ];

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Analytics
      </Typography>
      
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Monthly Activity Trend
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={activityData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="opportunities" stroke="#8884d8" />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Value by Sector
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={sectorData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="sector" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#82ca9d" />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Analytics;
