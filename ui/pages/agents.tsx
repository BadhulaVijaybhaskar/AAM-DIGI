import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Bot, Activity, Clock, CheckCircle } from 'lucide-react'

export default function Agents() {
  const [agents, setAgents] = useState([
    { id: 1, name: 'Content Agent', status: 'active', tasks: 5, lastActive: '2 min ago', queue: 12 },
    { id: 2, name: 'Ads Agent', status: 'active', tasks: 3, lastActive: '1 min ago', queue: 8 },
    { id: 3, name: 'Social Agent', status: 'idle', tasks: 0, lastActive: '15 min ago', queue: 0 },
    { id: 4, name: 'Analytics Agent', status: 'active', tasks: 2, lastActive: '30 sec ago', queue: 4 }
  ])

  return (
    <Layout title="Agent Status">
      <div className="p-6">
        <h1 className="text-3xl font-bold mb-6">Agent Status Dashboard</h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {agents.map(agent => (
            <div key={agent.id} className="bg-white p-6 rounded-lg border">
              <div className="flex items-center justify-between mb-4">
                <Bot className="w-8 h-8 text-blue-500" />
                <div className={`w-3 h-3 rounded-full ${
                  agent.status === 'active' ? 'bg-green-500' : 'bg-gray-400'
                }`} />
              </div>
              
              <h3 className="font-semibold text-lg mb-2">{agent.name}</h3>
              
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">Status:</span>
                  <span className={agent.status === 'active' ? 'text-green-600' : 'text-gray-600'}>
                    {agent.status}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Active Tasks:</span>
                  <span>{agent.tasks}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Queue:</span>
                  <span>{agent.queue}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Last Active:</span>
                  <span>{agent.lastActive}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  )
}