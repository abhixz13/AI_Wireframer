import React from 'react'
import { Outlet } from 'react-router-dom'

const MainLayout: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header/Navigation would go here */}
      <main className="container mx-auto px-4 py-8">
        <Outlet />
      </main>
      {/* Footer would go here */}
    </div>
  )
}

export default MainLayout
