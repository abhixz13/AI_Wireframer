import React from 'react'

interface NotebookSummaryProps {
  summary: string
}

const NotebookSummary: React.FC<NotebookSummaryProps> = ({ summary }) => {
  return (
<div className="p-3 border rounded-md border-gray-300">
  <h2 className="text-2xl font-semibold">Notebook Summary</h2>
  <p>{summary}</p>
</div>
  )
}

export default NotebookSummary
