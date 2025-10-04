import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { Box } from '@mui/material';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import Opportunities from './pages/Opportunities';
import Meetings from './pages/Meetings';
import Analytics from './pages/Analytics';
import Municipalities from './pages/Municipalities';
import Companies from './pages/Companies';
import Alerts from './pages/Alerts';

function App() {
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <Navbar />
      <Box component="main" sx={{ flexGrow: 1, p: 3 }}>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/opportunities" element={<Opportunities />} />
          <Route path="/meetings" element={<Meetings />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/municipalities" element={<Municipalities />} />
          <Route path="/companies" element={<Companies />} />
          <Route path="/alerts" element={<Alerts />} />
        </Routes>
      </Box>
    </Box>
  );
}

export default App;
