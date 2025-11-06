import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Play, Pause, RotateCcw, AlertCircle } from 'lucide-react'

export default function Execution() {
  const [executions, setExecutions] = useState([
    { id: 1, proposal: 'Google Ads Campaign', status: 'running', progress: 75, logs: ['Starting execution...', 'Budget approved', 'Creating ad groups'] },
    { id: 2, proposal: 'Content Generation', status: 'completed', progress: 100, logs: ['Content generated', 'Published to blog'] },
    { id: 3, proposal: 'Email Campaign', status: 'failed', progress: 30, logs: ['Starting...', 'Error: API limit exceeded'] }
  ])

  const rollback = async (id) => {
    try {
      await fetch(`http://localhost:8004/execution/${id}/rollback`, { method: 'POST' })
      setExecutions(executions.map(e => e.id === id ? {...e, status: 'rolling_back'} : e))
    } catch (error) {
      console.error('Rollback failed:', error)
    }
  }

  return (
    <Layout title="Execution Console">
      <div className="p-6">
        <h1 className="text-3xl font-bold mb-6">Execution Console</h1>
        
        <div className="space-y-4">
          {executions.map(exec => (
            <div key={exec.id} className="bg-white p-6 rounded-lg border">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="font-semibold">{exec.proposal}</h3>
                  <span className={`px-2 py-1 rounded text-xs ${
                    exec.status === 'running' ? 'bg-blue-100 text-blue-800' :
                    exec.status === 'completed' ? 'bg-green-100 text-green-800' :
                    'bg-red-100 text-red-800'
                  }`}>
                    {exec.status}
                  </span>
                </div>
                <div className="flex gap-2">
                  {exec.status === 'failed' && (
                    <button onClick={() => rollback(exec.id)} className="bg-yellow-600 text-white px-3 py-1 rounded text-sm">
                      <RotateCcw className="w-4 h-4 inline mr-1" />
                      Rollback
                    </button>
                  )}
                </div>
              </div>
              
              <div className="mb-4">
                <div className="flex justify-between text-sm mb-1">
                  <span>Progress</span>
                  <span>{exec.progress}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className={`h-2 rounded-full ${
                    exec.status === 'completed' ? 'bg-green-500' :
                    exec.status === 'failed' ? 'bg-red-500' : 'bg-blue-500'
                  }`} style={{width: `${exec.progress}%`}}></div>
                </div>
              </div>

              <div className="bg-gray-50 p-3 rounded">
                <h4 className="text-sm font-medium mb-2">Execution Log</h4>
                {exec.logs.map((log, i) => (
                  <div key={i} className="text-xs text-gray-600 font-mono">{log}</div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  )
}