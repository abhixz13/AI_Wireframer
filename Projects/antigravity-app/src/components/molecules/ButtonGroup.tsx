import React from 'react';

interface ButtonGroupProps {
  children: React.ReactNode;
}

const ButtonGroup: React.FC<ButtonGroupProps> = ({ children }) => {
  return (
    <div className='flex space-x-4'>
      {children}
    </div>
  );
};

export default ButtonGroup;