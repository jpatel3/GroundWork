import React from 'react';
import { Box, Typography, Grid, Card, CardContent, Chip } from '@mui/material';
import { Business, Public, AttachMoney } from '@mui/icons-material';
import { useQuery } from 'react-query';
import { api } from '../services/api';

const Companies: React.FC = () => {
  const { data: companies, isLoading } = useQuery(
    'companies',
    () => api.get('/companies/').then(res => res.data.results || res.data)
  );

  if (isLoading) {
    return <div>Loading...</div>;
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Companies
      </Typography>
      
      <Grid container spacing={2}>
        {companies?.map((company: any) => (
          <Grid item xs={12} sm={6} md={4} key={company.id}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  {company.name}
                </Typography>
                
                <Box display="flex" gap={1} mb={2} flexWrap="wrap">
                  <Chip label={company.industry} size="small" color="primary" />
                  <Chip label={company.sector} size="small" color="secondary" />
                  {company.is_public && (
                    <Chip label="Public" size="small" color="success" />
                  )}
                  {company.is_contractor && (
                    <Chip label="Contractor" size="small" color="warning" />
                  )}
                </Box>
                
                {company.stock_ticker && (
                  <Typography variant="body2" color="textSecondary">
                    Ticker: {company.stock_ticker}
                  </Typography>
                )}
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
};

export default Companies;
