import React from 'react';
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Paper,
  List,
  ListItem,
  ListItemText,
  Chip,
  Divider,
} from '@mui/material';
import {
  TrendingUp,
  Business,
  LocationOn,
  AttachMoney,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { api } from '../services/api';

const Dashboard: React.FC = () => {
  const { data: opportunities, isLoading: opportunitiesLoading } = useQuery(
    'recent-opportunities',
    () => api.get('/opportunities/recent/').then(res => res.data.results || res.data)
  );

  const { data: meetings, isLoading: meetingsLoading } = useQuery(
    'upcoming-meetings',
    () => api.get('/meetings/upcoming/').then(res => res.data.results || res.data)
  );

  const { data: analytics, isLoading: analyticsLoading } = useQuery(
    'dashboard-analytics',
    () => api.get('/analytics/dashboard/summary/').then(res => res.data)
  );

  const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8'];

  if (opportunitiesLoading || meetingsLoading || analyticsLoading) {
    return <div>Loading...</div>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>
      
      <Grid container spacing={3}>
        {/* Statistics Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <AttachMoney color="primary" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Value
                  </Typography>
                  <Typography variant="h5">
                    ${analytics?.statistics?.total_value?.toLocaleString() || '0'}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <Business color="primary" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Opportunities
                  </Typography>
                  <Typography variant="h5">
                    {analytics?.statistics?.total_opportunities || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <LocationOn color="primary" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Municipalities
                  </Typography>
                  <Typography variant="h5">
                    {analytics?.municipalities?.length || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <TrendingUp color="primary" sx={{ mr: 1 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Growth Rate
                  </Typography>
                  <Typography variant="h5">
                    +12.5%
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Opportunities */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Recent Opportunities
            </Typography>
            <List>
              {opportunities?.slice(0, 5).map((opportunity: any, index: number) => (
                <React.Fragment key={opportunity.id}>
                  <ListItem>
                    <ListItemText
                      primary={opportunity.title}
                      secondary={
                        <Box>
                          <Typography variant="body2" color="textSecondary">
                            {opportunity.municipality_name} • {opportunity.county_name}
                          </Typography>
                          <Box display="flex" gap={1} mt={1}>
                            <Chip 
                              label={opportunity.opportunity_type.replace('_', ' ')} 
                              size="small" 
                              color="primary" 
                            />
                            {opportunity.amount && (
                              <Chip 
                                label={`$${opportunity.amount.toLocaleString()}`} 
                                size="small" 
                                color="secondary" 
                              />
                            )}
                          </Box>
                        </Box>
                      }
                    />
                  </ListItem>
                  {index < 4 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </Paper>
        </Grid>

        {/* Upcoming Meetings */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Upcoming Meetings
            </Typography>
            <List>
              {meetings?.slice(0, 5).map((meeting: any, index: number) => (
                <React.Fragment key={meeting.id}>
                  <ListItem>
                    <ListItemText
                      primary={meeting.title}
                      secondary={
                        <Box>
                          <Typography variant="body2" color="textSecondary">
                            {meeting.municipality_name} • {meeting.county_name}
                          </Typography>
                          <Typography variant="body2" color="textSecondary">
                            {new Date(meeting.scheduled_date).toLocaleDateString()} at {new Date(meeting.scheduled_date).toLocaleTimeString()}
                          </Typography>
                          <Chip 
                            label={meeting.meeting_type.replace('_', ' ')} 
                            size="small" 
                            color="primary" 
                            sx={{ mt: 1 }}
                          />
                        </Box>
                      }
                    />
                  </ListItem>
                  {index < 4 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          </Paper>
        </Grid>

        {/* Activity by Type Chart */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Activity by Type
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={analytics?.statistics?.activity_by_type || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="opportunity_type" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#8884d8" />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Value Distribution Chart */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Value Distribution
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={analytics?.statistics?.activity_by_type || []}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="total_amount"
                >
                  {(analytics?.statistics?.activity_by_type || []).map((entry: any, index: number) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
