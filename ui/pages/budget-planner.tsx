import { useState } from 'react'
import Layout from '../components/Layout'
import { DollarSign, TrendingUp, Calendar } from 'lucide-react'

export default function BudgetPlanner() {
  const [budget, setBudget] = useState({
    total: 10000,
    social: 3000,
    ads: 5000,
    seo: 1500,
    email: 500
  })

  const [forecast, setForecast] = useState({
    leads: 250,
    cost: 8500,
    roi: 2.8
  })

  const updateBudget = (channel, value) => {
    setBudget({...budget, [channel]: parseInt(value)})
  }

  return (
    <Layout title="Budget Planner">
      <div className="p-6">
        <h1 className="text-3xl font-bold mb-6">Budget Planner</h1>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white p-6 rounded-lg border">
            <h2 className="text-xl font-semibold mb-4">Channel Allocation</h2>
            <div className="space-y-4">
              {Object.entries(budget).filter(([key]) => key !== 'total').map(([channel, value]) => (
                <div key={channel}>
                  <label className="block text-sm font-medium mb-2 capitalize">{channel}</label>
                  <input
                    type="number"
                    value={value}
                    onChange={(e) => updateBudget(channel, e.target.value)}
                    className="w-full px-3 py-2 border rounded-lg"
                  />
                </div>
              ))}
              <div className="pt-4 border-t">
                <div className="flex justify-between font-semibold">
                  <span>Total Allocated:</span>
                  <span>${Object.values(budget).filter((_, i) => i > 0).reduce((a, b) => a + b, 0)}</span>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg border">
            <h2 className="text-xl font-semibold mb-4">Forecast</h2>
            <div className="space-y-4">
              <div className="flex items-center justify-between p-4 bg-blue-50 rounded-lg">
                <div className="flex items-center gap-3">
                  <TrendingUp className="w-6 h-6 text-blue-500" />
                  <span>Estimated Leads</span>
                </div>
                <span className="text-xl font-bold text-blue-600">{forecast.leads}</span>
              </div>
              <div className="flex items-center justify-between p-4 bg-green-50 rounded-lg">
                <div className="flex items-center gap-3">
                  <DollarSign className="w-6 h-6 text-green-500" />
                  <span>Estimated Cost</span>
                </div>
                <span className="text-xl font-bold text-green-600">${forecast.cost}</span>
              </div>
              <div className="flex items-center justify-between p-4 bg-purple-50 rounded-lg">
                <div className="flex items-center gap-3">
                  <Calendar className="w-6 h-6 text-purple-500" />
                  <span>ROI</span>
                </div>
                <span className="text-xl font-bold text-purple-600">{forecast.roi}x</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}