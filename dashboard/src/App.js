import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  Alert,
  CircularProgress
} from '@mui/material';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import axios from 'axios';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

function App() {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get('/api/dashboard');
        setDashboardData(response.data);
        setLoading(false);
      } catch (err) {
        setError('Failed to fetch dashboard data');
        setLoading(false);
        // Use mock data for development
        setDashboardData(getMockData());
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const getMockData = () => ({
    alerts: {
      total: 127,
      high: 15,
      medium: 42,
      low: 70,
      recent: [
        { id: 1, severity: 'high', message: 'Suspicious login activity detected', timestamp: new Date().toISOString() },
        { id: 2, severity: 'medium', message: 'Multiple failed login attempts', timestamp: new Date().toISOString() },
        { id: 3, severity: 'low', message: 'Unusual traffic pattern', timestamp: new Date().toISOString() },
      ]
    },
    logs: {
      processed: 15420,
      errors: 23,
      success_rate: 99.85
    },
    threats: {
      blocked: 89,
      allowed: 15331,
      categories: ['Malware', 'Phishing', 'Suspicious IPs', 'Brute Force']
    },
    system: {
      cpu: 45,
      memory: 67,
      disk: 23,
      uptime: '15d 7h 23m'
    }
  });

  const alertChartData = {
    labels: ['High', 'Medium', 'Low'],
    datasets: [
      {
        data: dashboardData ? [dashboardData.alerts.high, dashboardData.alerts.medium, dashboardData.alerts.low] : [0, 0, 0],
        backgroundColor: ['#f44336', '#ff9800', '#4caf50'],
        borderWidth: 2,
      },
    ],
  };

  const logProcessingData = {
    labels: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00', '24:00'],
    datasets: [
      {
        label: 'Logs Processed',
        data: [1200, 1900, 3000, 5000, 4500, 3200, 2100],
        borderColor: '#2196f3',
        backgroundColor: 'rgba(33, 150, 243, 0.1)',
        fill: true,
      },
    ],
  };

  if (loading) {
    return (
      <Container sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress size={60} />
      </Container>
    );
  }

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <Typography variant="h3" component="h1" gutterBottom sx={{ mb: 4, textAlign: 'center' }}>
        SIEM Lite Dashboard
      </Typography>

      {error && (
        <Alert severity="warning" sx={{ mb: 3 }}>
          {error} - Showing mock data for demonstration
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Statistics Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#f3e5f5' }}>
            <CardContent>
              <Typography variant="h6" color="textSecondary">
                Total Alerts
              </Typography>
              <Typography variant="h3" color="primary">
                {dashboardData?.alerts.total || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#e8f5e8' }}>
            <CardContent>
              <Typography variant="h6" color="textSecondary">
                Logs Processed
              </Typography>
              <Typography variant="h3" color="success.main">
                {dashboardData?.logs.processed?.toLocaleString() || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#fff3e0' }}>
            <CardContent>
              <Typography variant="h6" color="textSecondary">
                Threats Blocked
              </Typography>
              <Typography variant="h3" color="warning.main">
                {dashboardData?.threats.blocked || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ bgcolor: '#e3f2fd' }}>
            <CardContent>
              <Typography variant="h6" color="textSecondary">
                Success Rate
              </Typography>
              <Typography variant="h3" color="info.main">
                {dashboardData?.logs.success_rate || 0}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Alert Distribution Chart */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Alert Distribution
            </Typography>
            <Box sx={{ height: 300, display: 'flex', justifyContent: 'center' }}>
              <Doughnut data={alertChartData} options={{ maintainAspectRatio: false }} />
            </Box>
          </Paper>
        </Grid>

        {/* Log Processing Timeline */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Log Processing Timeline (24h)
            </Typography>
            <Box sx={{ height: 300 }}>
              <Line data={logProcessingData} options={{ maintainAspectRatio: false }} />
            </Box>
          </Paper>
        </Grid>

        {/* Recent Alerts */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Recent Alerts
            </Typography>
            {dashboardData?.alerts.recent?.map((alert) => (
              <Alert
                key={alert.id}
                severity={alert.severity === 'high' ? 'error' : alert.severity === 'medium' ? 'warning' : 'info'}
                sx={{ mb: 2 }}
              >
                <Typography variant="body1">{alert.message}</Typography>
                <Typography variant="caption" color="textSecondary">
                  {new Date(alert.timestamp).toLocaleString()}
                </Typography>
              </Alert>
            ))}
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
}

export default App;
