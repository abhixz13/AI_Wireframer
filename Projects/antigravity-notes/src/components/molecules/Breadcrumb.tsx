import React from 'react'

interface BreadcrumbProps {
  crumbs: string[]
}

const Breadcrumb: React.FC<BreadcrumbProps> = ({ crumbs }) => {
  return (
<nav className="flex space-x-2">
  {crumbs.map((crumb, index) => (
    <span key={index} className="text-primary cursor-pointer hover:underline">{crumb}</span>
  ))}
</nav>
  )
}

export default Breadcrumb
