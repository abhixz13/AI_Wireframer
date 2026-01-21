import React from 'react'
import NotebookGuide from '../components/organisms/NotebookGuide'

const GuidePage: React.FC = () => {
  return (
<div className="flex flex-col">
  <NotebookGuide />
  <div className="flex flex-col gap-4">
    <h1 className="text-4xl font-bold">Guide to Using Antigravity Notes</h1>
    <p className="text-pretty">This guide will assist you in getting started with the application.</p>
  </div>
</div>
  )
}

export default GuidePage
