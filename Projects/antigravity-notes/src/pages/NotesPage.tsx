import React from 'react'
import NotebookGuide from '../components/organisms/NotebookGuide'

const NotesPage: React.FC = () => {
  return (
<div className="flex flex-col">
  <NotebookGuide />
  <div className="flex flex-col gap-4">
    <h1 className="text-4xl font-bold">Your Notes</h1>
    {/* Notes will be rendered here */}
  </div>
</div>
  )
}

export default NotesPage
