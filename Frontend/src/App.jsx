import React, { useState } from 'react'
import FlowCanvas from './components/FlowCanvas'
import Sidebar from './components/Sidebar'
import PlanView from './components/PlanView'
import { runFlow, runAgentic } from './api'
import './App.css'

export default function App() {
  const [flowResult, setFlowResult] = useState(null)
  const [agenticResult, setAgenticResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [mode, setMode] = useState('manual') // 'manual' or 'agentic'

  // Manual flow handler (drag-and-drop agents)
  const handleFlowRun = async (payload) => {
    setLoading(true)
    setError(null)
    setAgenticResult(null)
    try {
      const result = await runFlow(payload)
      if (result.ok) {
        setFlowResult(result.pipeline_result)
      } else {
        setError(result.error || result.detail)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // Agentic flow handler (planner + orchestrator)
  const handleAgenticRun = async (prompt) => {
    setLoading(true)
    setError(null)
    setFlowResult(null)
    setMode('agentic')
    try {
      const result = await runAgentic(prompt)
      if (result.ok) {
        setAgenticResult(result)
      } else {
        setError(result.error || result.detail)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={styles.container}>
      <Sidebar
        mode={mode}
        onModeChange={setMode}
        onAgenticRun={handleAgenticRun}
        loading={loading}
      />
      <div style={styles.main}>
        {mode === 'manual' && (
          <FlowCanvas
            onFlowRun={handleFlowRun}
            flowResult={flowResult}
            loading={loading}
            error={error}
          />
        )}
        {mode === 'agentic' && (
          <PlanView
            result={agenticResult}
            loading={loading}
            error={error}
            onRun={handleAgenticRun}
          />
        )}
      </div>
    </div>
  )
}

const styles = {
  container: {
    display: 'flex',
    height: '100vh',
    width: '100vw',
    overflow: 'hidden',
    fontFamily: "'Inter', 'Segoe UI', Arial, sans-serif",
    background: '#0f0f13',
  },
  main: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
  },
}
