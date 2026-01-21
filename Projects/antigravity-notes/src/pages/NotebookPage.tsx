import React from 'react'


const NotebookPage: React.FC = () => {
  return (
<div className="container mx-auto">
  <h2 className="text-2xl font-semibold mb-4">Notebooks</h2>
  <p className="text-pretty">Manage your research notebooks efficiently and intuitively.</p>
  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-8">
    {/* Sample Notebook Cards would be mapped here */}
  </div>
</div>
  )
}

export default NotebookPage
