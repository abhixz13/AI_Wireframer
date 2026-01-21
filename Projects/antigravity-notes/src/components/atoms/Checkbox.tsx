import React from 'react'

interface CheckboxProps {
  checked: boolean
  onChange: () => void
}

const Checkbox: React.FC<CheckboxProps> = ({ checked, onChange }) => {
  return (
<input type="checkbox" checked={checked} onChange={onChange} className="cursor-pointer" />
  )
}

export default Checkbox
