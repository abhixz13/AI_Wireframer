import React from 'react'
import SourceList from '../components/organisms/SourceList'
import ActionButton from '../components/molecules/ActionButton'
import Breadcrumb from '../components/molecules/Breadcrumb'

const SourceManagementPage: React.FC = () => {
  return (
<div>
  <Breadcrumb crumbs={['Home', 'Sources']} />
  <SourceList sources={['Source A', 'Source B', 'Source C']} />
  <ActionButton label="Add New Source" onClick={() => console.log('Add source clicked')} />
</div>
  )
}

export default SourceManagementPage
