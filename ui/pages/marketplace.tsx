import { useState } from 'react'
import Layout from '../components/Layout'
import { ShoppingCart, Star, DollarSign, Zap } from 'lucide-react'

export default function Marketplace() {
  const [integrations, setIntegrations] = useState([
    { id: 1, name: 'Advanced Analytics', price: 29, rating: 4.8, category: 'Analytics', enabled: false, description: 'Deep dive analytics with custom reports' },
    { id: 2, name: 'AI Content Pro', price: 49, rating: 4.9, category: 'AI Services', enabled: true, description: 'Premium AI content generation' },
    { id: 3, name: 'Social Scheduler', price: 19, rating: 4.6, category: 'Social Media', enabled: false, description: 'Advanced social media scheduling' },
    { id: 4, name: 'Email Automation+', price: 39, rating: 4.7, category: 'Email Marketing', enabled: false, description: 'Advanced email automation features' }
  ])

  const toggleIntegration = (id) => {
    setIntegrations(integrations.map(i => 
      i.id === id ? {...i, enabled: !i.enabled} : i
    ))
  }

  return (
    <Layout title="Marketplace">
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-3xl font-bold">Marketplace</h1>
          <p className="text-gray-600">Discover and manage premium integrations</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {integrations.map(integration => (
            <div key={integration.id} className="bg-white p-6 rounded-lg border">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="font-semibold text-lg">{integration.name}</h3>
                  <p className="text-sm text-gray-600">{integration.category}</p>
                </div>
                <div className="flex items-center gap-1">
                  <Star className="w-4 h-4 text-yellow-500 fill-current" />
                  <span className="text-sm">{integration.rating}</span>
                </div>
              </div>

              <p className="text-gray-600 text-sm mb-4">{integration.description}</p>

              <div className="flex justify-between items-center mb-4">
                <div className="flex items-center gap-1">
                  <DollarSign className="w-4 h-4 text-green-500" />
                  <span className="font-semibold">${integration.price}/month</span>
                </div>
                {integration.enabled && (
                  <span className="bg-green-100 text-green-800 px-2 py-1 rounded-full text-xs">
                    Active
                  </span>
                )}
              </div>

              <button
                onClick={() => toggleIntegration(integration.id)}
                className={`w-full py-2 px-4 rounded-lg flex items-center justify-center gap-2 ${
                  integration.enabled
                    ? 'bg-red-600 text-white hover:bg-red-700'
                    : 'bg-blue-600 text-white hover:bg-blue-700'
                }`}
              >
                <Zap className="w-4 h-4" />
                {integration.enabled ? 'Disable' : 'Enable'}
              </button>
            </div>
          ))}
        </div>

        <div className="mt-8 bg-white p-6 rounded-lg border">
          <h2 className="text-xl font-semibold mb-4">Billing Summary</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">
                ${integrations.filter(i => i.enabled).reduce((sum, i) => sum + i.price, 0)}
              </div>
              <div className="text-sm text-gray-600">Monthly Total</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {integrations.filter(i => i.enabled).length}
              </div>
              <div className="text-sm text-gray-600">Active Integrations</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">
                {integrations.length}
              </div>
              <div className="text-sm text-gray-600">Available Integrations</div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}