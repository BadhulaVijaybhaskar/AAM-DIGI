import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { TrendingUp, DollarSign, Users, Target } from 'lucide-react'

export default function Analytics() {
  const [metrics, setMetrics] = useState({
    totalSpend: 12450,
    leads: 342,
    conversions: 89,
    roas: 3.2
  })

  const [plans, setPlans] = useState([
    { id: 1, name: 'Primary', budget: 5000, leads: 150, cost: 2500, active: true },
    { id: 2, name: 'Reduced', budget: 3000, leads: 90, cost: 1500, active: false },
    { id: 3, name: 'Emergency', budget: 1000, leads: 30, cost: 500, active: false }
  ])

  const activatePlan = async (planId) => {
    try {
      await fetch('http://localhost:8001/orchestrator/adjust', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ plan_id: planId })
      })
      setPlans(plans.map(p => ({ ...p, active: p.id === planId })))
    } catch (error) {
      console.error('Plan activation failed:', error)
    }
  }

  return (
    <Layout title="Analytics">
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Analytics & Planning</h1>
          <p className="text-gray-600">Performance metrics and budget planning</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Spend</p>
                <p className="text-2xl font-bold text-blue-600">${metrics.totalSpend}</p>
              </div>
              <DollarSign className="w-8 h-8 text-blue-500" />
            </div>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Leads Generated</p>
                <p className="text-2xl font-bold text-green-600">{metrics.leads}</p>
              </div>
              <Users className="w-8 h-8 text-green-500" />
            </div>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Conversions</p>
                <p className="text-2xl font-bold text-purple-600">{metrics.conversions}</p>
              </div>
              <Target className="w-8 h-8 text-purple-500" />
            </div>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">ROAS</p>
                <p className="text-2xl font-bold text-orange-600">{metrics.roas}x</p>
              </div>
              <TrendingUp className="w-8 h-8 text-orange-500" />
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h2 className="text-xl font-bold mb-6">Budget Plans</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {plans.map(plan => (
              <div key={plan.id} className={`p-6 rounded-lg border-2 ${
                plan.active ? 'border-blue-500 bg-blue-50' : 'border-gray-200'
              }`}>
                <div className="flex justify-between items-start mb-4">
                  <h3 className="text-lg font-semibold">{plan.name}</h3>
                  {plan.active && (
                    <span className="bg-blue-600 text-white px-2 py-1 rounded-full text-xs">Active</span>
                  )}
                </div>
                <div className="space-y-2 mb-4">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Budget:</span>
                    <span className="font-medium">${plan.budget}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Est. Leads:</span>
                    <span className="font-medium">{plan.leads}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Est. Cost:</span>
                    <span className="font-medium">${plan.cost}</span>
                  </div>
                </div>
                {!plan.active && (
                  <button
                    onClick={() => activatePlan(plan.id)}
                    className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700"
                  >
                    Activate Plan
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </Layout>
  )
}