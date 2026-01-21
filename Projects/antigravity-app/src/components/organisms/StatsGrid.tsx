import React from 'react';
import Card from '../atoms/Card';

interface StatsGridProps {
  data: Array<{ title: string; value: number; }>;
}

const StatsGrid: React.FC<StatsGridProps> = ({ data }) => {
  return (
    <div className='grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6'>
      {data.map((stat, index) => (
        <Card key={index} title={stat.title} content={<span className="text-2xl font-bold text-blue-600">${stat.value.toLocaleString()}</span>} />
      ))}
    </div>
  );
};

export default StatsGrid;