import React from 'react'
import { Link } from 'react-router-dom'

const LeftSidebar: React.FC = () => {
  return (
<aside className="border-r border-gray-200">
  <h2 className="text-xl font-semibold">Navigation</h2>
  <ul className="mt-4">
    <li><Link to="/notes" aria-label="Go to Notes" className="block p-2 hover:bg-gray-100">Notes</Link></li>
    <li><Link to="/guide" aria-label="Go to Guide" className="block p-2 hover:bg-gray-100">Guide</Link></li>
    <li><Link to="/chat" aria-label="Go to Chat" className="block p-2 hover:bg-gray-100">Chat</Link></li>
  </ul>
</aside>
  )
}

export default LeftSidebar
