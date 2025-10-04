import React from 'react';
import { Box, Typography, Grid, Card, CardContent, Chip } from '@mui/material';
import { LocationOn, People, AttachMoney } from '@mui/icons-material';
import { useQuery } from 'react-query';
import { api } from '../services/api';

const Municipalities: React.FC = () => {
  const { data: municipalities, isLoading } = useQuery(
    'municipalities',
    () => api.get('/municipalities/').then(res => res.data.results || res.data)
  );

  if (isLoading) {
    return <div>Loading...</div>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Municipalities
      </Typography>
      
      <Grid container spacing={2}>
        {municipalities?.map((municipality: any) => (
          <Grid item xs={12} sm={6} md={4} key={municipality.id}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  {municipality.name}
                </Typography>
                <Typography variant="body2" color="textSecondary" gutterBottom>
                  {municipality.municipality_type} • {municipality.county_name}
                </Typography>
                
                <Box display="flex" alignItems="center" mb={1}>
                  <People fontSize="small" color="action" sx={{ mr: 1 }} />
                  <Typography variant="body2">
                    Population: {municipality.population?.toLocaleString() || 'N/A'}
                  </Typography>
                </Box>
                
                <Chip
                  label={municipality.scraping_enabled ? 'Active' : 'Inactive'}
                  size="small"
                  color={municipality.scraping_enabled ? 'success' : 'default'}
                />
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
};

export default Municipalities;
