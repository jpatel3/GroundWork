import React, { useState } from 'react';
import {
  Box,
  Typography,
  TextField,
  Button,
  Grid,
  Card,
  CardContent,
  Chip,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Pagination,
  InputAdornment,
  Tabs,
  Tab,
} from '@mui/material';
import {
  Search,
  LocationOn,
  CalendarToday,
  VideoCall,
  Description,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { api } from '../services/api';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`meetings-tabpanel-${index}`}
      aria-labelledby={`meetings-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

const Meetings: React.FC = () => {
  const [tabValue, setTabValue] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [filters, setFilters] = useState({
    municipality: '',
    meeting_type: '',
    status: '',
  });

  const { data: upcomingMeetings, isLoading: upcomingLoading } = useQuery(
    ['upcoming-meetings', page, search, filters],
    () => {
      const params = new URLSearchParams({
        page: page.toString(),
        search,
        ...Object.fromEntries(Object.entries(filters).filter(([_, v]) => v)),
      });
      return api.get(`/meetings/upcoming/?${params}`).then(res => res.data);
    }
  );

  const { data: recentMeetings, isLoading: recentLoading } = useQuery(
    ['recent-meetings', page, search, filters],
    () => {
      const params = new URLSearchParams({
        page: page.toString(),
        search,
        ...Object.fromEntries(Object.entries(filters).filter(([_, v]) => v)),
      });
      return api.get(`/meetings/recent/?${params}`).then(res => res.data);
    }
  );

  const { data: municipalities } = useQuery(
    'municipalities',
    () => api.get('/municipalities/').then(res => res.data.results || res.data)
  );

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
    setPage(1);
  };

  const handleFilterChange = (field: string, value: string) => {
    setFilters(prev => ({ ...prev, [field]: value }));
    setPage(1);
  };

  const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setSearch(event.target.value);
    setPage(1);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'scheduled': return 'primary';
      case 'in_progress': return 'warning';
      case 'completed': return 'success';
      case 'cancelled': return 'error';
      default: return 'default';
    }
  };

  const getMeetingTypeColor = (type: string) => {
    switch (type) {
      case 'council': return 'primary';
      case 'school_board': return 'secondary';
      case 'planning_board': return 'success';
      case 'zoning_board': return 'warning';
      default: return 'default';
    }
  };

  const meetings = tabValue === 0 ? upcomingMeetings : recentMeetings;
  const isLoading = tabValue === 0 ? upcomingLoading : recentLoading;

  if (isLoading) {
    return <div>Loading...</div>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Meetings
      </Typography>

      {/* Search and Filters */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                placeholder="Search meetings..."
                value={search}
                onChange={handleSearchChange}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <Search />
                    </InputAdornment>
                  ),
                }}
              />
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>Municipality</InputLabel>
                <Select
                  value={filters.municipality}
                  onChange={(e) => handleFilterChange('municipality', e.target.value)}
                >
                  <MenuItem value="">All</MenuItem>
                  {municipalities?.map((municipality: any) => (
                    <MenuItem key={municipality.id} value={municipality.id}>
                      {municipality.name}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>Type</InputLabel>
                <Select
                  value={filters.meeting_type}
                  onChange={(e) => handleFilterChange('meeting_type', e.target.value)}
                >
                  <MenuItem value="">All</MenuItem>
                  <MenuItem value="council">Council Meeting</MenuItem>
                  <MenuItem value="school_board">School Board Meeting</MenuItem>
                  <MenuItem value="planning_board">Planning Board Meeting</MenuItem>
                  <MenuItem value="zoning_board">Zoning Board Meeting</MenuItem>
                  <MenuItem value="budget">Budget Meeting</MenuItem>
                  <MenuItem value="special">Special Meeting</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>Status</InputLabel>
                <Select
                  value={filters.status}
                  onChange={(e) => handleFilterChange('status', e.target.value)}
                >
                  <MenuItem value="">All</MenuItem>
                  <MenuItem value="scheduled">Scheduled</MenuItem>
                  <MenuItem value="in_progress">In Progress</MenuItem>
                  <MenuItem value="completed">Completed</MenuItem>
                  <MenuItem value="cancelled">Cancelled</MenuItem>
                </Select>
              </FormControl>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Tabs */}
      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={tabValue} onChange={handleTabChange}>
          <Tab label="Upcoming Meetings" />
          <Tab label="Recent Meetings" />
        </Tabs>
      </Box>

      {/* Upcoming Meetings */}
      <TabPanel value={tabValue} index={0}>
        <Grid container spacing={2}>
          {upcomingMeetings?.results?.map((meeting: any) => (
            <Grid item xs={12} md={6} lg={4} key={meeting.id}>
              <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <CardContent sx={{ flexGrow: 1 }}>
                  <Typography variant="h6" gutterBottom>
                    {meeting.title}
                  </Typography>
                  
                  <Box display="flex" alignItems="center" mb={1}>
                    <LocationOn fontSize="small" color="action" sx={{ mr: 1 }} />
                    <Typography variant="body2" color="textSecondary">
                      {meeting.municipality_name}, {meeting.county_name}
                    </Typography>
                  </Box>

                  <Box display="flex" alignItems="center" mb={1}>
                    <CalendarToday fontSize="small" color="action" sx={{ mr: 1 }} />
                    <Typography variant="body2" color="textSecondary">
                      {new Date(meeting.scheduled_date).toLocaleDateString()} at {new Date(meeting.scheduled_date).toLocaleTimeString()}
                    </Typography>
                  </Box>

                  {meeting.location && (
                    <Typography variant="body2" color="textSecondary" mb={1}>
                      📍 {meeting.location}
                    </Typography>
                  )}

                  <Box display="flex" gap={1} mb={2} flexWrap="wrap">
                    <Chip
                      label={meeting.meeting_type.replace('_', ' ')}
                      size="small"
                      color={getMeetingTypeColor(meeting.meeting_type)}
                    />
                    <Chip
                      label={meeting.status}
                      size="small"
                      color={getStatusColor(meeting.status)}
                    />
                    {meeting.is_virtual && (
                      <Chip
                        icon={<VideoCall />}
                        label="Virtual"
                        size="small"
                        color="info"
                      />
                    )}
                  </Box>

                  {meeting.description && (
                    <Typography variant="body2" color="textSecondary">
                      {meeting.description.substring(0, 150)}...
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>

        {/* Pagination */}
        {upcomingMeetings?.count > 20 && (
          <Box display="flex" justifyContent="center" mt={3}>
            <Pagination
              count={Math.ceil(upcomingMeetings.count / 20)}
              page={page}
              onChange={(_, value) => setPage(value)}
              color="primary"
            />
          </Box>
        )}
      </TabPanel>

      {/* Recent Meetings */}
      <TabPanel value={tabValue} index={1}>
        <Grid container spacing={2}>
          {recentMeetings?.results?.map((meeting: any) => (
            <Grid item xs={12} md={6} lg={4} key={meeting.id}>
              <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                <CardContent sx={{ flexGrow: 1 }}>
                  <Typography variant="h6" gutterBottom>
                    {meeting.title}
                  </Typography>
                  
                  <Box display="flex" alignItems="center" mb={1}>
                    <LocationOn fontSize="small" color="action" sx={{ mr: 1 }} />
                    <Typography variant="body2" color="textSecondary">
                      {meeting.municipality_name}, {meeting.county_name}
                    </Typography>
                  </Box>

                  <Box display="flex" alignItems="center" mb={1}>
                    <CalendarToday fontSize="small" color="action" sx={{ mr: 1 }} />
                    <Typography variant="body2" color="textSecondary">
                      {new Date(meeting.scheduled_date).toLocaleDateString()} at {new Date(meeting.scheduled_date).toLocaleTimeString()}
                    </Typography>
                  </Box>

                  <Box display="flex" gap={1} mb={2} flexWrap="wrap">
                    <Chip
                      label={meeting.meeting_type.replace('_', ' ')}
                      size="small"
                      color={getMeetingTypeColor(meeting.meeting_type)}
                    />
                    <Chip
                      label={meeting.status}
                      size="small"
                      color={getStatusColor(meeting.status)}
                    />
                  </Box>

                  {meeting.description && (
                    <Typography variant="body2" color="textSecondary">
                      {meeting.description.substring(0, 150)}...
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>

        {/* Pagination */}
        {recentMeetings?.count > 20 && (
          <Box display="flex" justifyContent="center" mt={3}>
            <Pagination
              count={Math.ceil(recentMeetings.count / 20)}
              page={page}
              onChange={(_, value) => setPage(value)}
              color="primary"
            />
          </Box>
        )}
      </TabPanel>
    </Box>
  );
};

export default Meetings;
