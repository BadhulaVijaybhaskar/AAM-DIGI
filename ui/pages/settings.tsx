import { useState } from 'react'
import Layout from '../components/Layout'
import { Save, AlertTriangle, DollarSign, Clock } from 'lucide-react'

export default function Settings() {
  const [settings, setSettings] = useState({
    dailyBudgetCap: 1000,
    approvalTimeout: 24,
    riskThreshold: 0.7,
    autoApproveBelow: 0.3,
    notificationEmail: 'admin@company.com'
  })

  const [saved, setSaved] = useState(false)

  const saveSettings = async () => {
    try {
      await fetch('http://localhost:8001/orchestrator/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
      })
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } catch (error) {
      console.error('Save failed:', error)
    }
  }

  const updateSetting = (key, value) => {
    setSettings({ ...settings, [key]: value })
  }

  return (
    <Layout title="Settings">
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-gray-600">Configure system behavior and policies</p>
        </div>

        <div className="max-w-2xl space-y-6">
          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <h2 className="text-lg font-semibold mb-4 flex items-center">
              <DollarSign className="w-5 h-5 mr-2 text-green-500" />
              Budget Controls
            </h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Daily Budget Cap ($)
                </label>
                <input
                  type="number"
                  value={settings.dailyBudgetCap}
                  onChange={(e) => updateSetting('dailyBudgetCap', parseInt(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Auto-approve proposals below risk score
                </label>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  max="1"
                  value={settings.autoApproveBelow}
                  onChange={(e) => updateSetting('autoApproveBelow', parseFloat(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <h2 className="text-lg font-semibold mb-4 flex items-center">
              <AlertTriangle className="w-5 h-5 mr-2 text-yellow-500" />
              Risk Management
            </h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Risk Threshold (0-1)
                </label>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  max="1"
                  value={settings.riskThreshold}
                  onChange={(e) => updateSetting('riskThreshold', parseFloat(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Proposals above this threshold require manual approval
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <h2 className="text-lg font-semibold mb-4 flex items-center">
              <Clock className="w-5 h-5 mr-2 text-blue-500" />
              Workflow Settings
            </h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Approval Timeout (hours)
                </label>
                <input
                  type="number"
                  value={settings.approvalTimeout}
                  onChange={(e) => updateSetting('approvalTimeout', parseInt(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Notification Email
                </label>
                <input
                  type="email"
                  value={settings.notificationEmail}
                  onChange={(e) => updateSetting('notificationEmail', e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
              </div>
            </div>
          </div>

          <div className="flex gap-4">
            <button
              onClick={saveSettings}
              className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 flex items-center gap-2"
            >
              <Save className="w-4 h-4" />
              Save Settings
            </button>
            {saved && (
              <div className="flex items-center text-green-600">
                <span className="text-sm">Settings saved successfully!</span>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  )
}