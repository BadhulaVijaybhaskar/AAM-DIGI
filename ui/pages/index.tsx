import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import { Activity, Users, Zap, CreditCard, Brain, ShoppingCart, Rocket } from 'lucide-react'
import Layout from '../components/Layout'

export default function AAMDashboard() {
  const router = useRouter()
  const [services, setServices] = useState([])
  const [proposals, setProposals] = useState([])
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState({
    activeCampaigns: 0,
    pendingProposals: 0,
    totalExecutions: 0,
    monthlySpend: 0
  })

  useEffect(() => {
    loadDashboardData()
    const interval = setInterval(loadDashboardData, 5000)
    return () => clearInterval(interval)
  }, [])

  const loadDashboardData = async () => {
    try {
      const serviceChecks = await Promise.allSettled([
        fetch('http://localhost:8001/health').then(r => r.json()),
        fetch('http://localhost:8002/health').then(r => r.json()),
        fetch('http://localhost:8003/health').then(r => r.json()),
        fetch('http://localhost:8004/health').then(r => r.json()),
        fetch('http://localhost:8005/health').then(r => r.json())
      ])

      const serviceStatus = [
        { name: 'Orchestrator', port: 8001, status: serviceChecks[0].status === 'fulfilled' ? 'online' : 'offline', description: 'Budget & Planning' },
        { name: 'CRM Service', port: 8002, status: serviceChecks[1].status === 'fulfilled' ? 'online' : 'offline', description: 'State Management' },
        { name: 'Content Agent', port: 8003, status: serviceChecks[2].status === 'fulfilled' ? 'online' : 'offline', description: 'AI Content' },
        { name: 'Execution Engine', port: 8004, status: serviceChecks[3].status === 'fulfilled' ? 'online' : 'offline', description: 'Deployment' },
        { name: 'Marketplace', port: 8005, status: serviceChecks[4].status === 'fulfilled' ? 'online' : 'offline', description: 'Connectors' }
      ]

      setServices(serviceStatus)

      if (serviceChecks[1].status === 'fulfilled') {
        try {
          const proposalsRes = await fetch('http://localhost:8002/crm/proposals')
          if (proposalsRes.ok) {
            const proposalsData = await proposalsRes.json()
            setProposals(proposalsData)
            setStats(prev => ({
              ...prev,
              pendingProposals: proposalsData.filter(p => p.status === 'pending').length
            }))
          }
        } catch (e) {
          console.log('CRM data fetch failed:', e)
        }
      }

      setStats(prev => ({
        ...prev,
        activeCampaigns: 3,
        totalExecutions: 156,
        monthlySpend: 2847.50
      }))

    } catch (error) {
      console.log('Dashboard load error:', error)
    } finally {
      setLoading(false)
    }
  }

  const approveProposal = async (proposalId) => {
    try {
      await fetch(`http://localhost:8002/crm/proposals/${proposalId}/decide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          proposal_id: proposalId,
          user_id: 'dashboard_user',
          action: 'approve',
          reason: 'Dashboard approval'
        })
      })
      loadDashboardData()
    } catch (error) {
      console.error('Approval failed:', error)
    }
  }

  return (
    <Layout title="AAM Dashboard">
      <div className="min-h-screen neural-background">
        <div className="bg-gradient-to-r from-teal-500/10 via-primary/5 to-violet-500/10 border-b border-border/50">
          <div className="max-w-7xl mx-auto px-6 py-12">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-3 h-3 bg-emerald-500 rounded-full animate-pulse" />
              <span className="text-sm font-medium text-emerald-600">Neural Network Active</span>
            </div>
            <h1 className="text-4xl font-bold mb-4 neural-text">AAM Dashboard</h1>
            <p className="text-xl text-muted-foreground">Autonomous Advertising & Marketing Platform</p>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="quantum-card p-6 rounded-lg">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Active Campaigns</p>
                  <p className="text-2xl font-bold text-teal-500">{stats.activeCampaigns}</p>
                </div>
                <Activity className="w-8 h-8 text-teal-500" />
              </div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm border">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Pending Reviews</p>
                  <p className="text-2xl font-bold text-yellow-600">{stats.pendingProposals}</p>
                </div>
                <Users className="w-8 h-8 text-yellow-500" />
              </div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm border">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Total Executions</p>
                  <p className="text-2xl font-bold text-green-600">{stats.totalExecutions}</p>
                </div>
                <Zap className="w-8 h-8 text-green-500" />
              </div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm border">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Monthly Spend</p>
                  <p className="text-2xl font-bold text-purple-600">${stats.monthlySpend}</p>
                </div>
                <CreditCard className="w-8 h-8 text-purple-500" />
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow-sm border mb-8">
            <h2 className="text-xl font-bold mb-4 text-gray-800">System Status</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {services.map(service => (
                <div key={service.name} className="flex items-center justify-between p-4 border rounded-lg">
                  <div>
                    <h3 className="font-semibold text-indigo-600">{service.name}</h3>
                    <p className="text-sm text-gray-600">{service.description}</p>
                    <p className="text-xs text-gray-500">Port: {service.port}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className={`w-3 h-3 rounded-full ${service.status === 'online' ? 'bg-green-500' : 'bg-red-500'}`} />
                    <span className={`text-sm font-medium ${service.status === 'online' ? 'text-green-600' : 'text-red-600'}`}>
                      {service.status}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {proposals.filter(p => p.status === 'pending').length > 0 && (
            <div className="bg-white p-6 rounded-lg shadow-sm border mb-8">
              <h2 className="text-xl font-bold mb-4 text-gray-800">Pending Proposals</h2>
              <div className="space-y-4">
                {proposals.filter(p => p.status === 'pending').slice(0, 3).map(proposal => (
                  <div key={proposal.id} className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <h3 className="font-semibold text-indigo-600">{proposal.type.replace('_', ' ')}</h3>
                      <p className="text-sm text-gray-600">Agent: {proposal.agent}</p>
                      <p className="text-xs text-gray-500">Risk: {(proposal.risk_score * 100).toFixed(0)}%</p>
                    </div>
                    <div className="flex gap-2">
                      <button 
                        onClick={() => approveProposal(proposal.id)}
                        className="bg-green-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-green-700"
                      >
                        Approve
                      </button>
                      <button className="bg-gray-100 text-gray-700 px-4 py-2 rounded-lg text-sm hover:bg-gray-200">
                        Review
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="bg-white p-6 rounded-lg shadow-sm border hover:shadow-md transition-shadow cursor-pointer">
              <div className="flex items-center gap-3 mb-2">
                <Activity className="w-5 h-5 text-blue-500" />
                <div className="text-lg font-semibold text-indigo-600">Campaigns</div>
              </div>
              <div className="text-sm text-gray-600">Manage campaigns</div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm border hover:shadow-md transition-shadow cursor-pointer">
              <div className="flex items-center gap-3 mb-2">
                <Brain className="w-5 h-5 text-blue-500" />
                <div className="text-lg font-semibold text-indigo-600">Proposals</div>
              </div>
              <div className="text-sm text-gray-600">Review AI proposals</div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm border hover:shadow-md transition-shadow cursor-pointer">
              <div className="flex items-center gap-3 mb-2">
                <ShoppingCart className="w-5 h-5 text-blue-500" />
                <div className="text-lg font-semibold text-indigo-600">Marketplace</div>
              </div>
              <div className="text-sm text-gray-600">Browse connectors</div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm border hover:shadow-md transition-shadow cursor-pointer">
              <div className="flex items-center gap-3 mb-2">
                <Zap className="w-5 h-5 text-blue-500" />
                <div className="text-lg font-semibold text-indigo-600">Analytics</div>
              </div>
              <div className="text-sm text-gray-600">Performance metrics</div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}