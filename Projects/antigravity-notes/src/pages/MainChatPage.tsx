import React from 'react'
import ChatHistory from '../components/organisms/ChatHistory'
import InputField from '../components/organisms/InputField'

const MainChatPage: React.FC = () => {
  return (
<div>
  <ChatHistory messages={['Hello!', 'How can I help you?']} />
  <InputField placeholder="Type your message here..." />
</div>
  )
}

export default MainChatPage
