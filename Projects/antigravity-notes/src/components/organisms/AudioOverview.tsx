import React from 'react'

interface AudioOverviewProps {
  audioInfo: string
}

const AudioOverview: React.FC<AudioOverviewProps> = ({ audioInfo }) => {
  return (
<div className="p-3 border rounded-md border-gray-300">
  <h2 className="text-2xl font-semibold">Audio Overview</h2>
  <p>{audioInfo}</p>
</div>
  )
}

export default AudioOverview
