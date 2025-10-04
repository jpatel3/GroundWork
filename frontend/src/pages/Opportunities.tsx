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
} from '@mui/material';
import {
  Search,
  FilterList,
  AttachMoney,
  LocationOn,
  Business,
  CalendarToday,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { api } from '../services/api';

const Opportunities: React.FC = () => {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState('');
  const [filters, setFilters] = useState({
    municipality: '',
    opportunity_type: '',
    min_amount: '',
    max_amount: '',
    priority: '',
  });

  const { data: opportunities, isLoading } = useQuery(
    ['opportunities', page, search, filters],
    () => {
      const params = new URLSearchParams({
        page: page.toString(),
        search,
        ...Object.fromEntries(Object.entries(filters).filter(([_, v]) => v)),
      });
      return api.get(`/opportunities/?${params}`).then(res => res.data);
    }
  );

  const { data: municipalities } = useQuery(
    'municipalities',
    () => api.get('/municipalities/').then(res => res.data.results || res.data)
  );

  const handleFilterChange = (field: string, value: string) => {
    setFilters(prev => ({ ...prev, [field]: value }));
    setPage(1);
  };

  const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setSearch(event.target.value);
    setPage(1);
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 80) return 'success';
    if (score >= 60) return 'warning';
    return 'error';
  };

  if (isLoading) {
    return <div>Loading...</div>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Opportunities
      </Typography>

      {/* Search and Filters */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                placeholder="Search opportunities..."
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
                  value={filters.opportunity_type}
                  onChange={(e) => handleFilterChange('opportunity_type', e.target.value)}
                >
                  <MenuItem value="">All</MenuItem>
                  <MenuItem value="contract_award">Contract Award</MenuItem>
                  <MenuItem value="budget_allocation">Budget Allocation</MenuItem>
                  <MenuItem value="land_use_change">Land Use Change</MenuItem>
                  <MenuItem value="infrastructure_project">Infrastructure Project</MenuItem>
                  <MenuItem value="edtech_purchase">EdTech Purchase</MenuItem>
                  <MenuItem value="tax_incentive">Tax Incentive</MenuItem>
                  <MenuItem value="permit_approval">Permit Approval</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <TextField
                fullWidth
                label="Min Amount"
                type="number"
                value={filters.min_amount}
                onChange={(e) => handleFilterChange('min_amount', e.target.value)}
                InputProps={{
                  startAdornment: <InputAdornment position="start">$</InputAdornment>,
                }}
              />
            </Grid>
            <Grid item xs={12} md={2}>
              <TextField
                fullWidth
                label="Max Amount"
                type="number"
                value={filters.max_amount}
                onChange={(e) => handleFilterChange('max_amount', e.target.value)}
                InputProps={{
                  startAdornment: <InputAdornment position="start">$</InputAdornment>,
                }}
              />
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Opportunities List */}
      <Grid container spacing={2}>
        {opportunities?.results?.map((opportunity: any) => (
          <Grid item xs={12} md={6} lg={4} key={opportunity.id}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <CardContent sx={{ flexGrow: 1 }}>
                <Typography variant="h6" gutterBottom>
                  {opportunity.title}
                </Typography>
                
                <Box display="flex" alignItems="center" mb={1}>
                  <LocationOn fontSize="small" color="action" sx={{ mr: 1 }} />
                  <Typography variant="body2" color="textSecondary">
                    {opportunity.municipality_name}, {opportunity.county_name}
                  </Typography>
                </Box>

                <Box display="flex" alignItems="center" mb={1}>
                  <Business fontSize="small" color="action" sx={{ mr: 1 }} />
                  <Typography variant="body2" color="textSecondary">
                    {opportunity.primary_company_name || 'N/A'}
                  </Typography>
                </Box>

                <Box display="flex" alignItems="center" mb={2}>
                  <CalendarToday fontSize="small" color="action" sx={{ mr: 1 }} />
                  <Typography variant="body2" color="textSecondary">
                    {new Date(opportunity.announcement_date).toLocaleDateString()}
                  </Typography>
                </Box>

                <Box display="flex" gap={1} mb={2} flexWrap="wrap">
                  <Chip
                    label={opportunity.opportunity_type.replace('_', ' ')}
                    size="small"
                    color="primary"
                  />
                  <Chip
                    label={opportunity.priority}
                    size="small"
                    color={getPriorityColor(opportunity.priority)}
                  />
                  <Chip
                    label={`${opportunity.confidence_score}% confidence`}
                    size="small"
                    color={getConfidenceColor(opportunity.confidence_score)}
                  />
                </Box>

                {opportunity.amount && (
                  <Box display="flex" alignItems="center" mb={2}>
                    <AttachMoney color="primary" />
                    <Typography variant="h6" color="primary">
                      ${opportunity.amount.toLocaleString()}
                    </Typography>
                  </Box>
                )}

                <Typography variant="body2" color="textSecondary">
                  {opportunity.description?.substring(0, 150)}...
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Pagination */}
      {opportunities?.count > 20 && (
        <Box display="flex" justifyContent="center" mt={3}>
          <Pagination
            count={Math.ceil(opportunities.count / 20)}
            page={page}
            onChange={(_, value) => setPage(value)}
            color="primary"
          />
        </Box>
      )}
    </Box>
  );
};

export default Opportunities;
