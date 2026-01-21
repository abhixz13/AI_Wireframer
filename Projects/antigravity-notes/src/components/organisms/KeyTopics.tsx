import React from 'react'

interface KeyTopicsProps {
  topics: string[]
}

const KeyTopics: React.FC<KeyTopicsProps> = ({ topics }) => {
  return (
<div className="space-y-2">
  {topics.map((topic) => (
    <div key={topic} className="p-2 border rounded-md border-gray-300">
      <p>{topic}</p>
    </div>
  ))}
</div>
  )
}

export default KeyTopics
