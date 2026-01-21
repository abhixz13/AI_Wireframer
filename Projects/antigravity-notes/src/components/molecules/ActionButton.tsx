import React from 'react'

interface ActionButtonProps {
  label: string
  onClick: () => void
}

const ActionButton: React.FC<ActionButtonProps> = ({ label, onClick }) => {
  return (
<button onClick={onClick} className="bg-primary hover:bg-primary-light text-white font-bold py-2 px-4 rounded">
  {label}
</button>
  )
}

export default ActionButton
