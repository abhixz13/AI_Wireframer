import React, { ReactNode } from 'react'

interface CardProps {
  title: string
  content: ReactNode
}

const Card: React.FC<CardProps> = ({ title, content }) => {
  return (
    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
      <h2 className="text-xl font-bold text-gray-800 mb-2">{title}</h2>
      <div className="text-gray-600">{content}</div>
    </div>
  )
}

export default Card
