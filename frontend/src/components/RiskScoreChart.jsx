import React from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Filler,
  Legend,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Filler,
  Legend
);

const RiskScoreChart = ({ data }) => {
  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        mode: 'index',
        intersect: false,
        backgroundColor: '#161B22',
        titleColor: '#8B949E',
        bodyColor: '#C9D1D9',
        borderColor: '#30363D',
        borderWidth: 1,
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
        grid: { color: 'rgba(48, 54, 61, 0.5)' },
        ticks: { color: '#8B949E' },
      },
      x: {
        grid: { display: false },
        ticks: { color: '#8B949E' },
      },
    },
  };

  const chartData = {
    labels: data.map(d => d.time),
    datasets: [
      {
        fill: true,
        label: 'Global Risk Index',
        data: data.map(d => d.score),
        borderColor: '#F85149',
        backgroundColor: 'rgba(248, 81, 73, 0.1)',
        tension: 0.4,
      },
    ],
  };

  return (
    <div style={{ height: '180px' }}>
      <Line options={options} data={chartData} />
    </div>
  );
};

export default RiskScoreChart;
