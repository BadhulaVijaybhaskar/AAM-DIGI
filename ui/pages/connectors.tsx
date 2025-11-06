import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { Plus, Settings, CheckCircle, XCircle, Zap } from 'lucide-react'

export default function Connectors() {
  const [connectors, setConnectors] = useState([
    // Ad Networks
    { id: 1, name: 'Google Ads', type: 'Ad Network', status: 'connected', config: { apiKey: '***' } },
    { id: 2, name: 'Meta Ads', type: 'Ad Network', status: 'disconnected', config: {} },
    { id: 3, name: 'LinkedIn Ads', type: 'Ad Network', status: 'connected', config: { token: '***' } },
    { id: 4, name: 'Microsoft Ads', type: 'Ad Network', status: 'disconnected', config: {} },
    { id: 5, name: 'X Ads (Twitter)', type: 'Ad Network', status: 'disconnected', config: {} },
    
    // AI Services
    { id: 6, name: 'OpenAI', type: 'AI Service', status: 'connected', config: { apiKey: '***' } },
    { id: 7, name: 'DALL-E', type: 'AI Service', status: 'disconnected', config: {} },
    
    // Analytics
    { id: 8, name: 'Google Analytics', type: 'Analytics', status: 'connected', config: { trackingId: '***' } },
    { id: 9, name: 'Google Search Console', type: 'Analytics', status: 'disconnected', config: {} },
    { id: 10, name: 'Ahrefs', type: 'Analytics', status: 'disconnected', config: {} },
    { id: 11, name: 'SEMrush', type: 'Analytics', status: 'disconnected', config: {} },
    
    // Email Marketing
    { id: 12, name: 'Mailchimp', type: 'Email Marketing', status: 'disconnected', config: {} },
    { id: 13, name: 'Brevo', type: 'Email Marketing', status: 'connected', config: { apiKey: '***' } },
    
    // Communication
    { id: 14, name: 'Slack', type: 'Communication', status: 'connected', config: { webhook: '***' } },
    { id: 15, name: 'Email SMTP', type: 'Communication', status: 'disconnected', config: {} },
    
    // Social Platforms
    { id: 16, name: 'LinkedIn Organic', type: 'Social Media', status: 'connected', config: { token: '***' } },
    { id: 17, name: 'YouTube', type: 'Social Media', status: 'disconnected', config: {} },
    { id: 18, name: 'Discord', type: 'Social Media', status: 'disconnected', config: {} },
    { id: 19, name: 'Reddit', type: 'Social Media', status: 'disconnected', config: {} },
    { id: 20, name: 'GitHub API', type: 'Social Media', status: 'disconnected', config: {} },
    { id: 21, name: 'Hacker News', type: 'Social Media', status: 'disconnected', config: {} },
    
    // SEO Tools
    { id: 22, name: 'Schema Generator', type: 'SEO Tools', status: 'connected', config: {} },
    { id: 23, name: 'Sitemap Generator', type: 'SEO Tools', status: 'connected', config: {} }
  ])

  const [showConfig, setShowConfig] = useState(null)
  const [configData, setConfigData] = useState({})

  const connectConnector = async (id) => {
    try {
      await fetch(`http://localhost:8005/connectors/${id}/connect`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(configData)
      })
      setConnectors(connectors.map(c => 
        c.id === id ? { ...c, status: 'connected', config: configData } : c
      ))
      setShowConfig(null)
      setConfigData({})
    } catch (error) {
      console.error('Connection failed:', error)
    }
  }

  const disconnectConnector = (id) => {
    setConnectors(connectors.map(c => 
      c.id === id ? { ...c, status: 'disconnected', config: {} } : c
    ))
  }

  const getConfigFields = (connector) => {
    switch (connector.name) {
      case 'Google Ads':
        return [
          { key: 'apiKey', label: 'API Key', type: 'password' },
          { key: 'customerId', label: 'Customer ID', type: 'text' }
        ]
      case 'Meta Ads':
        return [
          { key: 'accessToken', label: 'Access Token', type: 'password' },
          { key: 'adAccountId', label: 'Ad Account ID', type: 'text' }
        ]
      case 'OpenAI':
        return [
          { key: 'apiKey', label: 'API Key', type: 'password' },
          { key: 'model', label: 'Model', type: 'select', options: ['gpt-4', 'gpt-3.5-turbo'] }
        ]
      default:
        return [{ key: 'apiKey', label: 'API Key', type: 'password' }]
    }
  }

  return (
    <Layout title="Connectors">
      <div className="min-h-screen bg-gray-50">
        <div className="bg-white border-b">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Connectors</h1>
              <p className="text-gray-600">Configure integrations with external platforms</p>
            </div>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="mb-6">
            <div className="flex gap-2 flex-wrap">
              {['All', 'Ad Network', 'AI Service', 'Analytics', 'Email Marketing', 'Communication', 'Social Media', 'SEO Tools'].map(filter => (
                <button key={filter} className="px-3 py-1 bg-gray-100 hover:bg-gray-200 rounded-full text-sm">
                  {filter}
                </button>
              ))}
            </div>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {connectors.map(connector => (
              <div key={connector.id} className="bg-white p-4 rounded-lg shadow-sm border">
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <h3 className="text-md font-semibold text-gray-900">{connector.name}</h3>
                    <p className="text-xs text-gray-600">{connector.type}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    {connector.status === 'connected' ? (
                      <CheckCircle className="w-5 h-5 text-green-500" />
                    ) : (
                      <XCircle className="w-5 h-5 text-red-500" />
                    )}
                    <span className={`text-sm font-medium ${
                      connector.status === 'connected' ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {connector.status}
                    </span>
                  </div>
                </div>

                <div className="flex gap-2">
                  {connector.status === 'connected' ? (
                    <>
                      <button
                        onClick={() => setShowConfig(connector.id)}
                        className="flex-1 bg-blue-100 text-blue-600 px-3 py-2 rounded-lg text-sm hover:bg-blue-200"
                      >
                        <Settings className="w-4 h-4 inline mr-1" />
                        Configure
                      </button>
                      <button
                        onClick={() => disconnectConnector(connector.id)}
                        className="bg-red-100 text-red-600 px-3 py-2 rounded-lg text-sm hover:bg-red-200"
                      >
                        Disconnect
                      </button>
                    </>
                  ) : (
                    <button
                      onClick={() => setShowConfig(connector.id)}
                      className="flex-1 bg-green-600 text-white px-3 py-2 rounded-lg text-sm hover:bg-green-700"
                    >
                      <Zap className="w-4 h-4 inline mr-1" />
                      Connect
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>

          {showConfig && (
            <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
              <div className="bg-white p-6 rounded-lg shadow-lg w-full max-w-md">
                <h3 className="text-lg font-semibold mb-4">
                  Configure {connectors.find(c => c.id === showConfig)?.name}
                </h3>
                <div className="space-y-4">
                  {getConfigFields(connectors.find(c => c.id === showConfig)).map(field => (
                    <div key={field.key}>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        {field.label}
                      </label>
                      {field.type === 'select' ? (
                        <select
                          value={configData[field.key] || ''}
                          onChange={(e) => setConfigData({...configData, [field.key]: e.target.value})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                        >
                          <option value="">Select {field.label}</option>
                          {field.options?.map(option => (
                            <option key={option} value={option}>{option}</option>
                          ))}
                        </select>
                      ) : (
                        <input
                          type={field.type}
                          value={configData[field.key] || ''}
                          onChange={(e) => setConfigData({...configData, [field.key]: e.target.value})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                          placeholder={`Enter ${field.label}`}
                        />
                      )}
                    </div>
                  ))}
                </div>
                <div className="flex gap-2 mt-6">
                  <button
                    onClick={() => connectConnector(showConfig)}
                    className="flex-1 bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700"
                  >
                    Save & Connect
                  </button>
                  <button
                    onClick={() => setShowConfig(null)}
                    className="bg-gray-300 text-gray-700 py-2 px-4 rounded-lg hover:bg-gray-400"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
}