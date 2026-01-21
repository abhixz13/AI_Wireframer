import React from 'react'

interface SourceListProps {
  sources: string[]
}

const SourceList: React.FC<SourceListProps> = ({ sources }) => {
  return (
<div className="space-y-4">
  {sources.map((source) => (
    <div key={source} className="p-3 border rounded-md border-gray-300">
      <p>{source}</p>
    </div>
  ))}
</div>
  )
}

export default SourceList
