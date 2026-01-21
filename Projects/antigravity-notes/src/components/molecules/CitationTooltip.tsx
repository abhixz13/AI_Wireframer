import React from 'react'

interface CitationTooltipProps {
  citationInfo: string
}

const CitationTooltip: React.FC<CitationTooltipProps> = ({ citationInfo }) => {
  return (
<div className="tooltip">
  <span className="text-primary cursor-help">i</span>
  <span className="tooltiptext">{citationInfo}</span>
</div>
  )
}

export default CitationTooltip
