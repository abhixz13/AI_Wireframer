import React from 'react'
import NavButton from '../atoms/NavButton'

const UserMenu: React.FC = () => {
  return (
    <div className="absolute right-0 bg-white shadow-lg rounded-md mt-2">
      <NavButton to="/settings" label="Settings" />
      <NavButton to="/login" label="Logout" />
    </div>
  )
}

export default UserMenu
