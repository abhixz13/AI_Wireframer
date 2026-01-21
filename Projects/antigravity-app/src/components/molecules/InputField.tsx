import React from 'react';

interface InputFieldProps {
  label: string;
  type: string;
  placeholder: string;
}

const InputField: React.FC<InputFieldProps> = ({ label, type, placeholder }) => {
  return (
    <div className='mt-4'>
      <label className='block text-pretty'>{label}</label>
      <input className='border border-gray-300 rounded p-2 w-full' type={type} placeholder={placeholder} />
    </div>
  );
};

export default InputField;