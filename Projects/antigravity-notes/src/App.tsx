import { Routes, Route } from 'react-router-dom'
import MainChatPage from './pages/MainChatPage'
import MainLayout from './layouts/MainLayout'
import NotebookGuidePage from './pages/NotebookGuidePage'
import SourceManagementPage from './pages/SourceManagementPage'

function App() {
  return (
    <Routes>
      <Route element={<MainLayout />}>
        <Route path="/" element={<SourceManagementPage />} />
        <Route path="/sources" element={<SourceManagementPage />} />
        <Route path="/chat" element={<MainChatPage />} />
        <Route path="/guide" element={<NotebookGuidePage />} />
      </Route>
    </Routes>
  )
}

export default App
