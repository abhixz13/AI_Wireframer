import React from 'react'
import Header from '../components/organisms/Header'
import MainChatArea from '../components/organisms/MainChatArea'

const MainPage: React.FC = () => {
  return (
<div className='max-w-7xl mx-auto px-4 py-8'>
  <Header />
  <MainChatArea />
</div>
  )
}

export default MainPage
