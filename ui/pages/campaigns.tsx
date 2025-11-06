import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Plus, Play, Pause, Settings, BarChart3 } from 'lucide-react'

export default function Campaigns() {
  const [campaigns, setCampaigns] = useState([
    { id: 1, name: 'Q4 Product Launch', status: 'active', budget: 5000, spent: 1250, platform: 'Google Ads' },
    { id: 2, name: 'Brand Awareness', status: 'paused', budget: 3000, spent: 890, platform: 'Meta Ads' },
    { id: 3, name: 'Retargeting Campaign', status: 'active', budget: 2000, spent: 450, platform: 'LinkedIn' }
  ])

  const [showCreateForm, setShowCreateForm] = useState(false)
  const [newCampaign, setNewCampaign] = useState({ name: '', budget: '', platform: 'Google Ads' })

  const createCampaign = () => {
    const campaign = {
      id: Date.now(),
      name: newCampaign.name,
      status: 'active',
      budget: parseInt(newCampaign.budget),
      spent: 0,
      platform: newCampaign.platform
    }
    setCampaigns([...campaigns, campaign])
    setNewCampaign({ name: '', budget: '', platform: 'Google Ads' })
    setShowCreateForm(false)
  }

  const toggleCampaign = (id) => {
    setCampaigns(campaigns.map(c => 
      c.id === id ? { ...c, status: c.status === 'active' ? 'paused' : 'active' } : c
    ))
  }

  return (
    <Layout title="Campaigns">
      <div className="min-h-screen bg-gray-50">
        <div className="bg-white border-b">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <div className="flex justify-between items-center">
              <div>
                <h1 className="text-3xl font-bold text-gray-900">Campaigns</h1>
                <p className="text-gray-600">Manage your marketing campaigns</p>
              </div>
              <button
                onClick={() => setShowCreateForm(true)}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg flex items-center gap-2 hover:bg-blue-700"
              >
                <Plus className="w-4 h-4" />
                New Campaign
              </button>
            </div>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-6 py-8">
          {showCreateForm && (
            <div className="bg-white p-6 rounded-lg shadow-sm border mb-6">
              <h3 className="text-lg font-semibold mb-4">Create New Campaign</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <input
                  type="text"
                  placeholder="Campaign Name"
                  value={newCampaign.name}
                  onChange={(e) => setNewCampaign({...newCampaign, name: e.target.value})}
                  className="px-3 py-2 border rounded-lg"
                />
                <input
                  type="number"
                  placeholder="Budget ($)"
                  value={newCampaign.budget}
                  onChange={(e) => setNewCampaign({...newCampaign, budget: e.target.value})}
                  className="px-3 py-2 border rounded-lg"
                />
                <select
                  value={newCampaign.platform}
                  onChange={(e) => setNewCampaign({...newCampaign, platform: e.target.value})}
                  className="px-3 py-2 border rounded-lg"
                >
                  <option>Google Ads</option>
                  <option>Meta Ads</option>
                  <option>LinkedIn</option>
                  <option>Microsoft Ads</option>
                </select>
              </div>
              <div className="flex gap-2 mt-4">
                <button onClick={createCampaign} className="bg-green-600 text-white px-4 py-2 rounded-lg">
                  Create
                </button>
                <button onClick={() => setShowCreateForm(false)} className="bg-gray-300 px-4 py-2 rounded-lg">
                  Cancel
                </button>
              </div>
            </div>
          )}

          <div className="grid gap-6">
            {campaigns.map(campaign => (
              <div key={campaign.id} className="bg-white p-6 rounded-lg shadow-sm border">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900">{campaign.name}</h3>
                    <p className="text-gray-600">{campaign.platform}</p>
                    <div className="flex items-center gap-4 mt-2">
                      <span className={`px-2 py-1 rounded-full text-xs ${
                        campaign.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {campaign.status}
                      </span>
                      <span className="text-sm text-gray-600">
                        ${campaign.spent} / ${campaign.budget}
                      </span>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => toggleCampaign(campaign.id)}
                      className={`p-2 rounded-lg ${
                        campaign.status === 'active' ? 'bg-yellow-100 text-yellow-600' : 'bg-green-100 text-green-600'
                      }`}
                    >
                      {campaign.status === 'active' ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                    </button>
                    <button className="p-2 bg-gray-100 text-gray-600 rounded-lg">
                      <Settings className="w-4 h-4" />
                    </button>
                    <button className="p-2 bg-blue-100 text-blue-600 rounded-lg">
                      <BarChart3 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Layout>
  )
}