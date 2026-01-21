import React from 'react'
import NavButton from '../components/atoms/NavButton'

const HomePage: React.FC = () => {
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] text-center space-y-8">
      <div className="max-w-2xl">
        <h1 className="text-5xl font-extrabold text-gray-900 mb-4">Investment Tracker</h1>
        <p className="text-xl text-gray-600 mb-8">Your autonomous command center for portfolio management and risk analysis.</p>
        <div className="flex justify-center space-x-4">
          <NavButton to="/dashboard" label="Open Dashboard" />
          <NavButton to="/login" label="Sign In" />
        </div>
      </div>
    </div>
  )
}

export default HomePage
