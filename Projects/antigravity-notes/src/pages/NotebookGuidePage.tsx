import React from 'react'
import NotebookSummary from '../components/organisms/NotebookSummary'
import KeyTopics from '../components/organisms/KeyTopics'
import AudioOverview from '../components/organisms/AudioOverview'

const NotebookGuidePage: React.FC = () => {
  return (
<div>
  <NotebookSummary summary="This is your guide to using the notebook efficiently." />
  <KeyTopics topics={['Topic A', 'Topic B', 'Topic C']} />
  <AudioOverview audioInfo="Overview of the key concepts in audio format." />
</div>
  )
}

export default NotebookGuidePage
