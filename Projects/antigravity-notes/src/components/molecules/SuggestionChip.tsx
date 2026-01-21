import React from 'react'

interface SuggestionChipProps {
  suggestion: string
  onSelect: () => void
}

const SuggestionChip: React.FC<SuggestionChipProps> = ({ suggestion, onSelect }) => {
  return (
<div onClick={onSelect} className="cursor-pointer bg-primary rounded-md p-2">
  {suggestion}
</div>
  )
}

export default SuggestionChip
