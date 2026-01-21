import React from 'react';
import StatsGrid from '../components/organisms/StatsGrid';

const DashboardPage: React.FC = () => {
  const stats = [
    { title: 'Total Sales', value: 1500 },
    { title: 'Total Revenue', value: 50000 },
    { title: 'Total Expenses', value: 30000 },
  ];

  return (
    <div className='container mx-auto px-4 py-8'>
      <StatsGrid data={stats} />
    </div>
  );
};

export default DashboardPage;