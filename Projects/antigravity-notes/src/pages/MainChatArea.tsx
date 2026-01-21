import React from 'react'


const MainChatArea: React.FC = () => {
  return (
<div className="container mx-auto">
  <h2 className="text-2xl font-semibold mb-4">Chat Area</h2>
  <p className="text-pretty">Engage in conversations regarding your research and notebooks.</p>
  <div className="border rounded-lg mt-4 p-4">
    {/* Chat UI would be embedded here */}
  </div>
</div>
  )
}

export default MainChatArea
