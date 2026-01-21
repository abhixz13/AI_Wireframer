import React from 'react'
import { Link } from 'react-router-dom'

interface NavButtonProps {
  to: string
  label: string
}

const NavButton: React.FC<NavButtonProps> = ({ to, label }) => {
  return (
    <Link
      to={to}
      className="inline-flex items-center justify-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 transition-all shadow-sm hover:shadow-md"
    >
      {label}
    </Link>
  )
}

export default NavButton
