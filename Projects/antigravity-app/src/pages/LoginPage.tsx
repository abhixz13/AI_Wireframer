import React from 'react';
import InputField from '../components/molecules/InputField';
import ButtonGroup from '../components/molecules/ButtonGroup';

const LoginPage: React.FC = () => {
  return (
    <div className='container mx-auto px-4 py-8'>
      <h2 className='text-2xl font-semibold'>Login to your account</h2>
      <form className='mt-4'>
        <InputField label='Email' type='email' placeholder='Enter your email' />
        <InputField label='Password' type='password' placeholder='Enter your password' />
        <ButtonGroup>
          <button type='submit' className='btn btn-primary'>Login</button>
        </ButtonGroup>
      </form>
    </div>
  );
};

export default LoginPage;