import React from 'react'
import { Link } from 'react-router-dom'

const Header: React.FC = () => {
  return (
<header className="flex justify-between items-center">
  <h1 className="text-2xl font-bold">Antigravity Notes</h1>
  <nav>
    <Link to="/notes" className="text-foreground mr-4">Notes</Link>
    <Link to="/guide" className="text-foreground mr-4">Guide</Link>
    <Link to="/chat" className="text-foreground">Chat</Link>
  </nav>
</header>
  )
}

export default Header
