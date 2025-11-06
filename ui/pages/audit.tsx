import { useState } from 'react'
import Layout from '../components/Layout'
import { Search, Download, Filter } from 'lucide-react'

export default function Audit() {
  const [logs, setLogs] = useState([
    { id: 1, action: 'Proposal Approved', user: 'admin@company.com', target: 'Google Ads Campaign', timestamp: '2024-01-15 14:30:25' },
    { id: 2, action: 'Campaign Created', user: 'sarah@company.com', target: 'Brand Awareness', timestamp: '2024-01-15 14:25:10' },
    { id: 3, action: 'Budget Updated', user: 'admin@company.com', target: 'Daily Cap: $1000', timestamp: '2024-01-15 14:20:05' },
    { id: 4, action: 'User Added', user: 'admin@company.com', target: 'mike@company.com', timestamp: '2024-01-15 14:15:30' }
  ])

  const [filter, setFilter] = useState('')

  const exportLogs = () => {
    const csv = logs.map(log => `${log.timestamp},${log.action},${log.user},${log.target}`).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'audit-log.csv'
    a.click()
  }

  return (
    <Layout title="Audit Trail">
      <div className="p-6">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">Audit Trail</h1>
          <button onClick={exportLogs} className="bg-blue-600 text-white px-4 py-2 rounded-lg flex items-center gap-2">
            <Download className="w-4 h-4" />
            Export
          </button>
        </div>

        <div className="bg-white rounded-lg border overflow-hidden">
          <div className="p-4 border-b">
            <div className="flex gap-4">
              <div className="flex-1 relative">
                <Search className="w-4 h-4 absolute left-3 top-3 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search actions..."
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                  className="w-full pl-10 pr-3 py-2 border rounded-lg"
                />
              </div>
            </div>
          </div>

          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Timestamp</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">User</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Target</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {logs.filter(log => 
                log.action.toLowerCase().includes(filter.toLowerCase()) ||
                log.user.toLowerCase().includes(filter.toLowerCase())
              ).map(log => (
                <tr key={log.id}>
                  <td className="px-6 py-4 text-sm text-gray-900">{log.timestamp}</td>
                  <td className="px-6 py-4 text-sm font-medium text-gray-900">{log.action}</td>
                  <td className="px-6 py-4 text-sm text-gray-600">{log.user}</td>
                  <td className="px-6 py-4 text-sm text-gray-600">{log.target}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Layout>
  )
}