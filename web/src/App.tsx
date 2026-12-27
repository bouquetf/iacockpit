import React, { useState } from 'react'
import { ProjectList } from './components/ProjectList'
import { ProjectDetail } from './components/ProjectDetail'
import { LocalChat } from './components/LocalChat'

const App: React.FC = () => {
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null)
  const [hasDraft, setHasDraft] = useState(false)

  const selectProject = (id: string) => {
    if (id === selectedProjectId) return
    if (hasDraft && !window.confirm('Discard unsaved changes and switch projects? Requests already sent will continue.')) return
    setHasDraft(false)
    setSelectedProjectId(id)
  }

  return (
    <div className="container">
      <header>
        <h1>iaCockpit</h1>
      </header>
      <main className="flex-container">
        <aside className="sidebar">
          <ProjectList onSelectProject={selectProject} selectedProjectId={selectedProjectId} />
        </aside>
        <section className="main-content">
          {selectedProjectId ? (
            <ProjectDetail key={selectedProjectId} projectId={selectedProjectId} onDraftChange={setHasDraft} />
          ) : (
            <div className="card">
              <p>Select a project from the list to view its details and manage actions.</p>
            </div>
          )}
          <LocalChat />
        </section>
      </main>
    </div>
  )
}

export default App
