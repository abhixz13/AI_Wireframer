import React from 'react'

interface InputFieldProps {
  placeholder: string
}

const InputField: React.FC<InputFieldProps> = ({ placeholder }) => {
  return (
<input type="text" placeholder={placeholder} className="border border-gray-300 rounded-md p-2 w-full" />
  )
}

export default InputField
