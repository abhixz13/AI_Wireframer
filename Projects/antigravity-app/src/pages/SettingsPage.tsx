import React from 'react'
import UserMenu from '../components/molecules/UserMenu'

const SettingsPage: React.FC = () => {
  return (
    <div className="p-6">
      <h2 className="text-2xl font-semibold">Settings</h2>
      <UserMenu />
    </div>
  )
}

export default SettingsPage
