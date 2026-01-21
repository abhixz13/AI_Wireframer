import React from 'react'

interface ChatHistoryProps {
  messages: string[]
}

const ChatHistory: React.FC<ChatHistoryProps> = ({ messages }) => {
  return (
<div className="space-y-4">
  {messages.map((msg, index) => (
    <div key={index} className="p-2 border rounded-md border-gray-300">
      <p>{msg}</p>
    </div>
  ))}
</div>
  )
}

export default ChatHistory
